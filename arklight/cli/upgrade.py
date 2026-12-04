"""
`arklight --upgrade-alpha` -- set up a standalone, isolated checkout of
the separate `ARKlight-Alpha` repository next to the user's project,
without touching the currently-running `arklight` install at all.

History: alpha used to live as a branch inside this repo, and this
command used to switch a git-checkout install over to that branch in
place (fetch/switch/pull, then reinstall). Alpha is now its own
repository (`ARKlight-Ecosystem/ARKlight-Alpha`), so "upgrading" no
longer means mutating the current install -- it means getting a
separate, working copy of alpha set up for the user to opt into.

Scope, deliberately narrow:
  - Never touches the currently-running `arklight` install or its
    environment. The outer install (whatever version, wherever it came
    from) is left exactly as it was before and after this command runs.
  - Always asks before doing anything: prints exactly what it is about
    to do, then requires an explicit "y" at a `Proceed? [y/N]` prompt.
    Anything else -- "n", a blank line, or stdin being closed/piped
    (EOFError) -- is treated as "no" and exits cleanly with nothing
    created or changed.
  - Clones `ARKlight-Alpha` into `./ARKlight-Alpha` in the user's
    current working directory, and creates an isolated virtualenv at
    `./ARKlight-Alpha-venv` (a sibling of the clone, not nested inside
    it, so it doesn't depend on -- or get hidden by -- the clone's own
    `.gitignore`). The clone is `pip install -e`'d into that venv only;
    nothing is installed into the interpreter running this command.
  - Refuses to overwrite an existing `./ARKlight-Alpha` directory
    rather than guessing the user wants it replaced.
  - If any step after the clone fails, removes whatever this run
    created (the clone and/or the venv) so a retry isn't blocked by
    leftover partial state.
  - If the current working directory is (or is inside) a git
    repository, adds `ARKlight-Alpha/` and `ARKlight-Alpha-venv/` to
    that repo's root `.gitignore` -- creating the file if it doesn't
    exist, appending only the entries that aren't already present, and
    leaving every other line untouched. Outside a git repository, no
    `.gitignore` is created at all.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from arklight.cli.whats_new import read_version

_REPO_URL = "https://github.com/ARKlight-Ecosystem/ARKlight-Alpha.git"
_CLONE_DIRNAME = "ARKlight-Alpha"
_VENV_DIRNAME = "ARKlight-Alpha-venv"
_GITIGNORE_ENTRIES = (f"{_CLONE_DIRNAME}/", f"{_VENV_DIRNAME}/")


class UpgradeError(Exception):
    """Raised for any failure in the upgrade-to-alpha flow; the CLI
    catches this and prints `str(exc)` as a clean, single message
    rather than a raw traceback -- same convention as CompileError/
    PackError/PWAError/ScaffoldError elsewhere in the CLI."""


def _run(args: list[str], *, cwd: Path) -> str:
    """Run a subprocess command, raising UpgradeError with the
    command's own stderr on failure rather than letting a raw
    CalledProcessError/traceback surface."""
    try:
        result = subprocess.run(
            args,
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True,
        )
    except FileNotFoundError as exc:
        raise UpgradeError(f"could not run `{args[0]}` -- is it installed and on PATH?") from exc
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or "").strip()
        raise UpgradeError(
            f"`{' '.join(args)}` failed" + (f":\n  {detail}" if detail else "")
        ) from exc
    return result.stdout.strip()


def _venv_python(venv_dir: Path) -> Path:
    """Path to the interpreter inside a venv created at `venv_dir`,
    cross-platform (`Scripts\\python.exe` on Windows, `bin/python`
    everywhere else)."""
    if sys.platform == "win32":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _clone_alpha(dest: Path) -> None:
    if dest.exists():
        raise UpgradeError(
            f"'{dest}' already exists -- remove it (or run this from a "
            f"different directory) before trying again. Nothing was "
            f"cloned or installed."
        )
    print(f"[ARKlight] cloning {_REPO_URL} into '{dest}'...")
    _run(["git", "clone", _REPO_URL, str(dest)], cwd=dest.parent)


def _create_venv_and_install(clone_dir: Path, venv_dir: Path) -> None:
    print(f"[ARKlight] creating virtual environment at '{venv_dir}'...")
    _run([sys.executable, "-m", "venv", str(venv_dir)], cwd=clone_dir.parent)

    print("[ARKlight] installing ARKlight-Alpha into it (pip install -e .)...")
    python = _venv_python(venv_dir)
    # A source/editable build goes through ARKlight's own PEP 517
    # build-backend license gate (see arklight/_pep517_backend.py),
    # separate from the CLI's own interactive runtime gate (which
    # still runs the first time `arklight` is used inside this venv).
    # This just lets the build proceed -- same flag GETTING-STARTED.md
    # already documents for any editable install from source.
    _run(
        [
            str(python),
            "-m",
            "pip",
            "install",
            "-e",
            str(clone_dir),
            "--quiet",
            "--config-settings=yes-i-agree-to-arklight-license=1",
        ],
        cwd=clone_dir,
    )


def _find_repo_root(start: Path) -> Path | None:
    """Walk upward from `start` looking for a `.git` directory. Returns
    None if `start` isn't inside a git repository at all."""
    current = start.resolve()
    for candidate in (current, *current.parents):
        if (candidate / ".git").exists():
            return candidate
    return None


def _update_gitignore(cwd: Path) -> None:
    """If `cwd` is inside a git repository, make sure that repo's root
    `.gitignore` lists the clone and venv directories this command
    creates -- creating the file if needed, and appending only
    whichever of `_GITIGNORE_ENTRIES` aren't already present somewhere
    in it. Does nothing outside a git repository, and never removes or
    reorders anything already there."""
    repo_root = _find_repo_root(cwd)
    if repo_root is None:
        return

    gitignore_path = repo_root / ".gitignore"
    existing_lines = []
    if gitignore_path.exists():
        existing_lines = gitignore_path.read_text(encoding="utf-8").splitlines()
    existing_stripped = {line.strip() for line in existing_lines}

    missing = [entry for entry in _GITIGNORE_ENTRIES if entry not in existing_stripped]
    if not missing:
        return

    with gitignore_path.open("a", encoding="utf-8") as handle:
        if existing_lines and existing_lines[-1].strip() != "":
            handle.write("\n")
        handle.write("# Added by `arklight --upgrade-alpha`\n")
        for entry in missing:
            handle.write(f"{entry}\n")

    print(f"[ARKlight] updated '{gitignore_path}' ({', '.join(missing)}).")


def _confirm(prompt: str) -> bool:
    """`[y/N]`-style confirmation. Anything other than an explicit
    'y'/'yes' -- including a closed/piped stdin, which raises
    EOFError -- is treated as 'no', never as a hang or a crash."""
    try:
        answer = input(prompt)
    except EOFError:
        return False
    return answer.strip().lower() in ("y", "yes")


def upgrade_to_alpha() -> int:
    """Set up a standalone, isolated checkout + venv of ARKlight-Alpha
    next to the current project, after explicit user confirmation.

    Returns a process exit code (0 on success, including a declined
    confirmation), and prints its own status/error messages --
    callers (the CLI's main()) just need to forward the return value,
    matching every other `_cmd_*` handler.
    """
    cwd = Path.cwd()
    clone_dir = cwd / _CLONE_DIRNAME
    venv_dir = cwd / _VENV_DIRNAME

    print(
        "[ARKlight] `arklight --upgrade-alpha` will, in the current directory:\n"
        f"  1. clone {_REPO_URL} into '{clone_dir.name}'\n"
        f"  2. create a virtual environment at '{venv_dir.name}'\n"
        f"  3. install ARKlight-Alpha (editable) into that venv\n"
        "This does not touch your current `arklight` install. If this "
        "directory is a git repository, the two new paths above will "
        "also be added to its .gitignore."
    )
    if not _confirm("Proceed? [y/N] "):
        print("[ARKlight] cancelled -- nothing was created.")
        return 0

    try:
        _clone_alpha(clone_dir)
        _create_venv_and_install(clone_dir, venv_dir)
    except UpgradeError as exc:
        print(f"arklight --upgrade-alpha: {exc}", file=sys.stderr)
        # Clean up whatever this run itself created so a retry isn't
        # blocked by leftover partial state -- but never remove a
        # directory that already existed before we started (that case
        # already raised before anything was touched, in _clone_alpha).
        import shutil

        for path in (venv_dir, clone_dir):
            if path.exists():
                shutil.rmtree(path, ignore_errors=True)
        return 1

    _update_gitignore(cwd)

    version = read_version(clone_dir)
    version_note = f" (version {version})" if version else ""
    activate = (
        rf"{venv_dir.name}\Scripts\activate" if sys.platform == "win32" else f"source {venv_dir.name}/bin/activate"
    )
    print(
        f"[ARKlight] done{version_note}. '{clone_dir.name}' and "
        f"'{venv_dir.name}' are ready in the current directory.\n"
        f"  {activate}\n"
        "activates the venv; `arklight` inside it runs ARKlight-Alpha, "
        "completely separate from your current install."
    )
    return 0
