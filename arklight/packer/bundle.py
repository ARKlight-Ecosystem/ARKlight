"""
ARK Bundle packer -- v0.037 ("ARK Bundle spec v1" + sealing).

Packs an already-built ARKlight output directory (whatever `arklight
build` wrote to disk) into a single `.ark` file: an HTML/[sealed or
plain ZIP] polyglot. See docs/Foundational/DESIGN-NOTES.md, "v0.036: ARK Bundle
spec v1" and "v0.037: sealed bundles", for the full format writeup and
rationale.

This module only ever reads files a normal build already produced --
it does not import or touch the compiler pipeline (parser/ir/backend).
That keeps packing a step *after* `arklight build`, not a new pipeline
stage fused into it.

    [ inlined entry page ][ sealed OR plain archive of the build files ]

- HTML parsers stop at `</html>` and never reach the bytes after it,
  so opening the `.ark` file in a browser just renders the page,
  regardless of what the archive half contains.
- **Sealed (default):** the archive half is encrypted (see
  `arklight.packer.seal`) -- a generic archive tool, "rename to .zip",
  or hex editor sees only opaque bytes, not a ZIP, so nothing can
  casually inspect or splice its contents. `arklight unpack` reverses
  this.
- **Plain (opt-in via `sealed=False` / `--plain`):** the original v1
  behavior -- a real, generically-openable ZIP tail. ZIP readers seek
  to the End-Of-Central-Directory record near the end of the file
  rather than assuming the archive starts at byte 0, so any archive
  tool opens the same bytes as a normal ZIP. Kept as an explicit choice
  for anyone who *wants* the extracted build to be freely inspectable
  or re-editable without ARKlight installed.

v1 archive scope (applies to both sealed and plain): `.html`/`.css`/
`.js` files are read as text so the entry page can be inlined (see
`_inline_entry_page`). Every other file found in the build directory --
most notably an `assets/` folder with images, audio, video, or other
files -- is carried into the archive too, as raw bytes with no attempt
to read or transform their contents. Only the *inlined front-matter
page* is unaffected: it still references `assets/...` by relative
path, which only resolves once the bundle is unpacked next to those
files, not when the `.ark` is opened directly in a browser as a
polyglot.
"""

from __future__ import annotations

import io
import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from arklight.packer.seal import SealError, SEALED_MAGICS, seal, unseal

STYLESHEET_NAME = "styles.css"
SCRIPT_NAME = "arklight.js"
ENTRY_HTML_NAME = "index.html"
HTML_END_MARKER = b"</html>\n"

# These file types are read as text (needed to inline the entry page --
# see _inline_entry_page). Everything else in the build directory is
# still packed into the ZIP half, just as raw bytes instead of text --
# see PackResult.packed_paths / _PACKED_SUFFIXES is no longer a filter,
# only a hint for which files get text-mode handling.
_TEXT_SUFFIXES = {".html", ".css", ".js"}

# Matches the exact tags the HTML backend emits for the entry page
# (arklight/backend/html/render.py: _render_page). Whitespace between
# attributes is tolerated in case that backend's formatting shifts
# slightly; the attribute values themselves are not.
_LINK_RE = re.compile(
    r'<link\s+rel="stylesheet"\s+href="' + re.escape(STYLESHEET_NAME) + r'"\s*/?>'
)
_SCRIPT_RE = re.compile(
    r'<script\s+src="' + re.escape(SCRIPT_NAME) + r'"\s+defer\s*></script>'
)


#: Maximum uncompressed size, in bytes, that any single entry inside a
#: .ark bundle's archive half may expand to during `unpack()`. Chosen
#: to comfortably fit any real build output -- even a large embedded
#: video or audio asset -- while still catching a crafted entry whose
#: *compressed* size is tiny but whose declared *uncompressed* size is
#: wildly out of proportion, which is the classic decompression-bomb
#: shape: a file that is small to store and share but enormous once
#: expanded. A caller can pass a different `max_entry_size` to
#: `unpack()` for a build with unusual, deliberate needs.
DEFAULT_MAX_UNCOMPRESSED_ENTRY_SIZE = 256 * 1024 * 1024  # 256 MiB

#: Maximum *total* uncompressed size, across every entry in the
#: archive combined, that a single .ark bundle may expand to. This
#: catches a bundle built from many individually-small-enough entries
#: that still add up to a disk-exhaustion attack. A caller can pass a
#: different `max_total_size` to `unpack()` for a build with unusual,
#: deliberate needs.
DEFAULT_MAX_UNCOMPRESSED_TOTAL_SIZE = 1024 * 1024 * 1024  # 1 GiB


class PackError(Exception):
    """Raised when a build directory can't be packed into a .ark bundle,
    or a .ark bundle can't be unpacked back out."""


class BundleTooLargeError(PackError):
    """Raised by `unpack()` when a bundle's archive half declares an
    uncompressed size -- for one entry, or in total across every
    entry -- past the `max_entry_size` / `max_total_size` caps (see
    `DEFAULT_MAX_UNCOMPRESSED_ENTRY_SIZE` and
    `DEFAULT_MAX_UNCOMPRESSED_TOTAL_SIZE`).

    A subclass of `PackError`, not a separate diagnostic category, so
    every existing `except PackError` call site (the CLI included)
    already handles this too, with no call-site changes needed.

    This is the fix for a real decompression-bomb denial-of-service: a
    crafted `.ark` file with a tiny compressed archive half but an
    enormous declared uncompressed size used to sail straight through
    `zipfile.extractall()` uninspected -- a 51 KB file could expand to
    51 MB on disk, a 500 KB file to 501 MB, with no cap and no
    slowdown. Checking every entry's declared size up front, *before*
    calling `extractall()`, means the oversized data is never actually
    written to disk in the first place. This mirrors
    `arklight.parser.indentation.TreeNestingTooDeepError`: something
    technically well-formed but clearly abusive becomes a loud, named
    error instead of silently running to completion.
    """


@dataclass
class PackResult:
    output_path: Path
    packed_paths: list[str] = field(default_factory=list)
    skipped_paths: list[str] = field(default_factory=list)
    sealed: bool = True
    passphrase_protected: bool = False


@dataclass
class UnpackResult:
    output_dir: Path
    extracted_paths: list[str] = field(default_factory=list)
    was_sealed: bool = False


def _inline_entry_page(entry_html: str, css: str, js: str) -> str:
    """
    Return `entry_html` with its stylesheet <link> and behavior-runtime
    <script src> swapped for their actual contents, inlined. This is
    the "self-contained entry page" half of the polyglot -- everything
    needed to render the page is now inside this one HTML document.
    """
    if not _LINK_RE.search(entry_html):
        raise PackError(
            f'Could not find the expected <link rel="stylesheet" href="{STYLESHEET_NAME}"> '
            f"tag in {ENTRY_HTML_NAME} -- is this an ARKlight build output directory?"
        )
    if not _SCRIPT_RE.search(entry_html):
        raise PackError(
            f'Could not find the expected <script src="{SCRIPT_NAME}" defer></script> '
            f"tag in {ENTRY_HTML_NAME} -- is this an ARKlight build output directory?"
        )

    # A `</script>` sequence inside the inlined JS would otherwise close
    # the tag early. ARKlight's JS backend only ever emits its own fixed
    # runtime (no arbitrary user JS strings are accepted -- see
    # docs/Foundational/DESIGN-NOTES.md), so this should never trigger in practice;
    # it's a defensive escape, not a workaround for a known case.
    safe_js = js.replace("</script>", "<\\/script>")

    inlined = _LINK_RE.sub(lambda _: f"<style>\n{css}\n</style>", entry_html, count=1)
    inlined = _SCRIPT_RE.sub(lambda _: f"<script>\n{safe_js}\n</script>", inlined, count=1)
    return inlined


def pack(
    build_dir: str | Path,
    output_path: str | Path,
    *,
    sealed: bool = True,
    passphrase: str | None = None,
) -> PackResult:
    """
    Pack the ARKlight build output in `build_dir` into a `.ark` bundle
    at `output_path`.

    `build_dir` must be an existing `arklight build` output directory
    (i.e. it contains index.html, styles.css, and arklight.js at its
    root). Raises PackError with a clear message if it doesn't look
    like one.

    `sealed` (default True) encrypts the archive half so a generic
    archive tool can't open or splice it -- see `arklight.packer.seal`
    for the format and the honest limits of embedded-key mode (no
    `passphrase` given). Pass `sealed=False` to get the original v1
    plain-ZIP-tail bundle instead, fully openable by any archive tool.

    `passphrase`, if given, is only valid with `sealed=True`: it
    switches sealing from embedded-key mode (convenient, not secret)
    to passphrase-derived-key mode (real confidentiality -- the same
    passphrase must be supplied to `unpack()` later).
    """
    if passphrase is not None and not sealed:
        raise PackError(
            "`passphrase` only applies to sealed bundles -- pass sealed=True "
            "(the default), or drop the passphrase for a plain bundle."
        )

    build_dir = Path(build_dir)
    output_path = Path(output_path)

    if not build_dir.is_dir():
        raise PackError(f"Build directory not found: {build_dir}")

    entry_path = build_dir / ENTRY_HTML_NAME
    stylesheet_path = build_dir / STYLESHEET_NAME
    script_path = build_dir / SCRIPT_NAME

    for required_path, label in (
        (entry_path, ENTRY_HTML_NAME),
        (stylesheet_path, STYLESHEET_NAME),
        (script_path, SCRIPT_NAME),
    ):
        if not required_path.is_file():
            raise PackError(
                f"{label} not found in {build_dir} -- run `arklight build` first, "
                f"then pack its output directory."
            )

    entry_html = entry_path.read_text(encoding="utf-8")
    css = stylesheet_path.read_text(encoding="utf-8")
    js = script_path.read_text(encoding="utf-8")

    inlined_html = _inline_entry_page(entry_html, css, js)
    prefix_bytes = inlined_html.encode("utf-8")

    all_files = sorted(p for p in build_dir.rglob("*") if p.is_file())
    packed = all_files
    skipped: list[Path] = []

    # Build the ZIP entirely in memory first -- offsets zipfile writes
    # are always relative to wherever it started writing, so a ZIP
    # built into a fresh buffer at offset 0 is byte-for-byte the same
    # archive as one built by appending after prefix bytes in a real
    # file. That's what makes both the plain (concat-and-done) and
    # sealed (encrypt-then-concat) paths below correct: neither one
    # patches a single ZIP header by hand.
    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in packed:
            arcname = path.relative_to(build_dir).as_posix()
            zf.write(path, arcname)
    zip_bytes = zip_buffer.getvalue()

    if sealed:
        archive_bytes = seal(zip_bytes, passphrase=passphrase)
    else:
        archive_bytes = zip_bytes

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(prefix_bytes + archive_bytes)

    return PackResult(
        output_path=output_path,
        packed_paths=[p.relative_to(build_dir).as_posix() for p in packed],
        skipped_paths=[p.relative_to(build_dir).as_posix() for p in skipped],
        sealed=sealed,
        passphrase_protected=sealed and passphrase is not None,
    )


def _find_archive_start(data: bytes) -> int:
    """
    The archive half (sealed or plain) begins immediately after the
    inlined front-matter page's `</html>\n` -- exactly what the HTML
    backend always emits to close the document (see
    arklight/backend/html/render.py). Locating it this way (rather
    than searching for the seal MAGIC, which plain bundles never have)
    works identically for both bundle kinds.
    """
    idx = data.find(HTML_END_MARKER)
    if idx == -1:
        raise PackError(
            "Could not locate the end of the inlined HTML front matter "
            "(`</html>`) -- is this a valid .ark bundle?"
        )
    return idx + len(HTML_END_MARKER)


def _check_unpacked_size(
    zf: zipfile.ZipFile,
    *,
    max_entry_size: int,
    max_total_size: int,
) -> None:
    """
    Raise `BundleTooLargeError` if any entry in `zf`, or all of them
    combined, would expand past `max_entry_size` / `max_total_size`
    once extracted.

    Checked against `ZipInfo.file_size` -- the *declared* uncompressed
    size recorded in each entry's header -- without decompressing
    anything. That's deliberate: the whole point is to refuse a
    decompression bomb before any expansion happens, not after. A
    forged `file_size` header that *understates* the real size isn't a
    bypass of this check either, since `zipfile` itself raises on a
    size mismatch as it extracts; this check only needs to catch the
    case `zipfile` lets through -- a header that's honest, just huge.
    """
    total = 0
    for info in zf.infolist():
        if info.file_size > max_entry_size:
            raise BundleTooLargeError(
                f"Refusing to unpack: {info.filename!r} would expand to "
                f"{info.file_size:,} bytes, past the {max_entry_size:,} byte "
                f"per-file limit. This looks like a decompression bomb, not "
                f"a normal ARKlight build output -- pass a larger "
                f"max_entry_size to unpack() if this file is genuinely that "
                f"big and you trust its source."
            )
        total += info.file_size
        if total > max_total_size:
            raise BundleTooLargeError(
                f"Refusing to unpack: the bundle's contents would expand to "
                f"over {max_total_size:,} bytes in total, past the configured "
                f"limit. This looks like a decompression bomb, not a normal "
                f"ARKlight build output -- pass a larger max_total_size to "
                f"unpack() if this bundle is genuinely that big and you "
                f"trust its source."
            )


def unpack(
    bundle_path: str | Path,
    output_dir: str | Path,
    *,
    passphrase: str | None = None,
    max_entry_size: int = DEFAULT_MAX_UNCOMPRESSED_ENTRY_SIZE,
    max_total_size: int = DEFAULT_MAX_UNCOMPRESSED_TOTAL_SIZE,
) -> UnpackResult:
    """
    Reverse of `pack()`: extract a `.ark` bundle's archive half back
    into a normal ARKlight build directory at `output_dir`.

    Auto-detects sealed vs. plain bundles -- `passphrase` is only
    needed (and only used) if the bundle was sealed with one. Raises
    PackError if the bundle can't be read, is missing/wrong
    passphrase, or its archive half fails the integrity check (see
    `arklight.packer.seal.unseal`).

    Before anything is written to disk, every entry's declared
    uncompressed size is checked against `max_entry_size`, and their
    sum against `max_total_size` (defaults:
    `DEFAULT_MAX_UNCOMPRESSED_ENTRY_SIZE`,
    `DEFAULT_MAX_UNCOMPRESSED_TOTAL_SIZE`). Raises
    `BundleTooLargeError` (a `PackError`) if either is exceeded --
    `.ark` bundles are meant to be shared and unpacked from files you
    didn't necessarily build yourself, so a bundle with a tiny
    compressed size but a wildly disproportionate uncompressed size is
    treated as a decompression bomb, not a valid build output, and is
    rejected rather than extracted.
    """
    bundle_path = Path(bundle_path)
    output_dir = Path(output_dir)

    if not bundle_path.is_file():
        raise PackError(f"Bundle file not found: {bundle_path}")

    data = bundle_path.read_bytes()
    archive_bytes = data[_find_archive_start(data):]

    was_sealed = archive_bytes.startswith(SEALED_MAGICS)
    if was_sealed:
        try:
            zip_bytes = unseal(archive_bytes, passphrase=passphrase)
        except SealError as exc:
            raise PackError(str(exc)) from exc
    else:
        zip_bytes = archive_bytes

    try:
        with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
            _check_unpacked_size(
                zf,
                max_entry_size=max_entry_size,
                max_total_size=max_total_size,
            )
            output_dir.mkdir(parents=True, exist_ok=True)
            zf.extractall(output_dir)
            extracted = zf.namelist()
    except zipfile.BadZipFile as exc:
        raise PackError(
            f"Bundle's archive half isn't a valid ZIP once unsealed: {exc}"
        ) from exc

    return UnpackResult(
        output_dir=output_dir,
        extracted_paths=sorted(extracted),
        was_sealed=was_sealed,
    )
