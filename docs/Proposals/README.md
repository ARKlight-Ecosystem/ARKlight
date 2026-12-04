# Proposals

## Overview

Speculative, not-yet-accepted design proposals -- ideas put forward
for review that no maintainer has committed to yet. A file lands here
when someone has done the legwork of an audit or a design sketch, but
before any decision has been made to build it, stage it, or reject
it.

## Why this is separate from `docs/Foundational/`

`docs/Foundational/` is explicitly the **permanent design record** --
"not deletable," updated in place as the project evolves, describing
decisions that have already been made and are in force today (see
`Foundational/README.md`). Everything in there is *settled*: it
explains why ARKlight already works the way it does.

Proposals are the opposite state: **unsettled**. A proposal describes
something that does *not* exist yet, may never be built as written,
and could be rejected outright once a maintainer looks at it. Filing
these next to `ARCHITECTURE.md`/`DESIGN-NOTES.md` would blur that
line -- a reader landing in `Foundational/` should be able to trust
that everything there reflects the project as it actually is, without
having to first work out which files are aspirational. Keeping
proposals in their own folder means:

- **`Foundational/`'s "permanent, not deletable" guarantee stays
  true.** A rejected proposal can simply be deleted or archived
  without that guarantee having to bend for it.
- **A proposal's status is legible from its location, not just its
  header.** Any file under `Proposals/` is, by construction, not yet
  decided -- no need to re-litigate that in every file.
- **Acceptance has a visible move, not just a label change.** When a
  proposal is accepted and built, the natural step is to move its
  content (or a rewritten version of it) into `Foundational/` (if
  it's a permanent design decision) or into `Backends/`/wherever the
  in-progress staging doc for that work lives -- the same "graduate
  out once decided" pattern `docs/README.md` already uses for
  `docs/Far Future Concern/`.
  `Proposals/` is one level earlier than that: `Far Future Concern/`
  holds work that's already been picked up as a direction;
  this folder holds ideas that haven't been picked up as anything
  yet.

In short: **`Foundational/` = what ARKlight is. `Backends/` = work already
underway. `Proposals/` = ideas waiting for either of those to happen to
them, or for rejection.**

## What belongs here

- Audits that end in a recommendation ("here's what's missing, here's
  what it would take to add it").
- New-feature or new-registry-entry proposals not yet scheduled
  against a version-history milestone.
- Anything explicitly framed as "proposal" that isn't already a
  staging doc for approved, in-progress work (those belong in
  `docs/Backends/` alongside `ARKLIGHT_DESKTOP_BACKEND_PROPOSAL.md`,
  which itself started as this kind of document).

## What doesn't

- Decisions already made and in force -- those belong in
  `docs/Foundational/`.
- Work actively being built or staged -- those belong in
  `docs/Backends/` or wherever the relevant in-progress doc lives.
- Version-by-version shipped-feature summaries -- those belong in
  `docs/version history/`.

## Index

| File | Covers |
| --- | --- |
| [`COMPONENT-CHILDREN-AND-PASSTHROUGH-PROPOSAL.md`](COMPONENT-CHILDREN-AND-PASSTHROUGH-PROPOSAL.md) | Proposal for the `Slots / children for user-defined components` capability-matrix gap: a staged `accepts_children=True`/`children` single-implicit-slot rung (named slots deferred to a later rung), plus a separately staged fixed-allow-list prop-passthrough rung (`class_name`/`id`/`data-*`/`aria-*`, with event-prop forwarding deferred pending its own `ACTION_REGISTRY` interaction question) -- both built additively on the existing `expand_components()`/`_render_once`/`_resolve_props` path with no new compiler stage. Filed, not accepted, no version slot requested. |
| [`COMPONENT-OWNED-STYLING-PROPOSAL.md`](COMPONENT-OWNED-STYLING-PROPOSAL.md) | Proposal for component-owned structural styling: let `component(..., default_style={...})` accept the `&`-prefixed nested keys `Site.style_selector` already supports (`&:hover`, `& .child`, `& > img`, `&.variant`), resolved against the component's own `.Name` class through the existing closed selector grammar and emitted in a new cascade tier just before the site's own `selector_rules` -- so a component can style its whole subtree, not only its root. Staged as three rungs: `&`-nested keys; a build-time warning for a `default_style` that can never apply (verified silent today); and component-owned responsive rules, which may become a container-query rung instead. Rooting, not isolation; no hashed class names, no `@scope`. Filed, not accepted, no version slot requested. |
| [`JS-VOCABULARY-EXPANSION-PROPOSAL.md`](JS-VOCABULARY-EXPANSION-PROPOSAL.md) | Proposal to expand the client-side JS vocabulary: the already-designed-but-unshipped trivial gaps, small new runtime primitives, an exhaustive catalog of scalar math/string/list derivations and predicates (both JS's own built-ins and cross-language "batteries included" idioms from Python/Rust/C++ standard libraries), and the larger IR-node-sized gaps (client-side data fetch, reorderable lists, sort/filter, file-upload preview) plus the out-of-scope bucket that conflicts with ARKlight's no-`eval` non-goal. |
| [`ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md`](ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md) | Proposal for an `arklight assistant` subcommand: a read-only, doc-grounded CLI companion ("Raeliana") woken with `--wake-up-raeliana`, an exploratory, tool-using companion ("Miko") woken with `--wake-up-miko`, plus a separate, opt-in, off-by-default `--activate-memory` flag for cross-session recall. **Partially accepted, per its appended sequencing amendment:** Miko's doc-only Stage A is staged as `v0.079`, an experimental CLI feature wrapping the already-shipped `v0.064` doc retrieval, permanence undecided until `v0.080` ships; Raeliana's implementation is not authorized -- `--wake-up-raeliana` currently only logs her proposal stage -- until Miko's dogfooding period trips the amendment's trigger condition. |
| [`PROJECT-KNOWELEDGE-PROPOSAL.md`](PROJECT-KNOWELEDGE-PROPOSAL.md) | Proposal for a compiler-owned `.arklight/` project-local knowledge directory: a providers/facts/observations model, Git as the first knowledge provider, and persistence of derived knowledge across builds. **Accepted -- staged as an eight-rung ladder (`v0.071`-`v0.078`) in [`docs/Implementation/PROJECT-KNOWLEDGE-ADDENDUM.md`](../Implementation/PROJECT-KNOWLEDGE-ADDENDUM.md).** |
| [`APP-SHELL-CAPABILITY-PROPOSAL.md`](APP-SHELL-CAPABILITY-PROPOSAL.md) | Proposal to scope how far the already-shipped `Site(app_shell=True)` (`hx-boost`/`hx-preserve`-based navigation) can be extended toward SPA-shaped UX without reimplementing a client-side router or reintroducing general expression evaluation -- a philosophy-fit checklist plus a candidate list split into plausibly-in-scope (prefetch, view-transitions, wider `shell_persistent` coverage, fine-grained DOM tracking for `app_shell` sites) and permanently-out-of-scope (a general route table, cross-page component state, arbitrary-expression navigation). **Accepted, staged in `docs/Implementation/APP-SHELL-ADDENDUM.md` -- six stages, all planned.** |
| [`ANDROID-BACKEND-HARDENING-PROPOSAL.md`](ANDROID-BACKEND-HARDENING-PROPOSAL.md) | Proposal for native-shell quality work on the Android backend with no JS-to-native bridge: a source-level audit of `arklight/backend/android/runtime.py` and `arklight/cli/android.py` (external-link handling, offline/load-error handling, predictive back, WebView state restore, edge-to-edge, `WebChromeClient`, a WebView-version floor), which config kwargs earn a place, and what is explicitly rejected from the Capacitor comparison. **Partially accepted -- implemented as of `0.06507`:** external-link handling with `android.allow_navigation`, a load-error page, predictive back, WebView state save/restore, debugging tied to build type. `WebChromeClient`, the WebView-version floor, `append_user_agent` and background colour remain unscheduled. |
| [`ANDROID-IDENTITY-SYSTEM-BAR-SYNC.md`](ANDROID-IDENTITY-SYSTEM-BAR-SYNC.md) | Proposal for the Android scaffold to derive what a site already says instead of hard-coding it: the app name (from `arklight pwa`'s manifest or the home page `<title>`), a package id from that name (today every scaffold is `com.arklight.app`, so two ARKlight sites on one phone replace each other), and system-bar colours that follow the page (`android.status_bar_color`, icon lightness from the colour's luminance rather than the phone's day/night setting) -- all Bucket A, decided at scaffold time, no JS-to-native bridge. Later sections cover per-page bar colour at runtime (whether a read-only `evaluateJavascript` query crosses the bridge line is left to the maintainer) and how targeting SDK 35 changes bar colours. **Proposed. Not accepted, no version slot requested; the first slice's implementation patch was written but is not in this tree.** |
| [`RUNTIME-ERROR-HANDLING-PROPOSAL.md`](RUNTIME-ERROR-HANDLING-PROPOSAL.md) | Proposal to close the gap left by `CHANGELOG.md`'s `[0.041] -- JS runtime error-handling hardening` pass: five stateful primitives shipped since then (`Computed`, `Repeat`, `Show`, `bind_value`, watchers) with no equivalent audit, several with zero exception handling. Proposes per-element guards matching v0.041's own discipline, a default page-level `error`/`unhandledrejection` boundary, and a closed `ARKLIGHT_ON_ERROR` override hook a site author can supply. **Implemented as of `0.06505`** (guards, page-level boundary, override hook); the `Site(on_error=...)` spelling and a message registry are not implemented. |
| [`PLATFORM-API-IR-PROPOSAL.md`](PLATFORM-API-IR-PROPOSAL.md) | Proposal for a **platform API interface layer in the compiler IR**: platform-facing capabilities (notifications, clipboard, filesystem, device info, ...) represented as backend-independent, versioned interfaces the compiler owns, with Web as the default implementation and Android/Desktop earning individual interfaces only once their backend is mature enough to support them. Deliberately framed as an IR/interface layer rather than "a backend," borrows Capacitor's Web-first/native-extension shape without adopting its plugin-runtime model, and draws an explicit line against `Provider` (external-service abstraction) and against any generic native-code escape hatch. **Accepted, staged in `docs/Implementation/PLATFORM-API-IR-ADDENDUM.md` -- Stage 1 of 2 (Web reference implementation) shipped as of `v0.065`.** |
| [`USE-PREAMBLE-PROPOSAL.md`](USE-PREAMBLE-PROPOSAL.md) | Discussion document for a `# use` preamble directive: user-defined components (`<x.ARKlight>`), ACC components (`<x.ACC>`, with non-component ACC staying `# include`), and a `UI`/`UX` split of the stdlib. **Not accepted**; records the maintainer's stated thinking, what is already settled (`include`, `define`), and seven open questions. Until accepted, `# use <...>` is reserved and refused. |
| [`USER-DEFINED-ERROR-HANDLING-PROPOSAL.md`](USER-DEFINED-ERROR-HANDLING-PROPOSAL.md) | Proposal for opt-in, user-defined error handling: `# include <errhanlib.ARKlight>` binds `Try`, a base class a site author extends. `catches=` names real Python exception types, matched by inheritance -- Java's `catch` shape, not its semantics. `catch`/`finally_` are plain lists of closed-vocab `Action.*(...)`/`Log.*(...)` refs (`Log.compiler` for the build-time sink, `Log.js`/`Action.*` for the `0.06505` `arkReportError` runtime sink), read once at build time and never executed as code. Applied via an explicit `@SomeFailure.wraps` decorator, innermost below `@site.page`/`@component`. Log-only: a caught build-time error still fails the build, and it never touches Python's own `try`/`except`. Also borrows the `<x>lib.ARKlight` naming for future platform libs. Full replace of an earlier three-bracket-comment draft. **Not accepted; requested slot `v0.079` (already held by Miko Stage A).** |
| [`ERINA-LANGUAGE-PROPOSAL.md`](ERINA-LANGUAGE-PROPOSAL.md) | Proposal for the Erina *language* (`.rin`; filed and accepted as "Rei," renamed 2026-12-05), a native source frontend for ARKlight -- distinct from Rei the compiler narrator ([`DESIGN-NOTES.md`](../Foundational/DESIGN-NOTES.md#design-record-rei-compiler-narrator-v0065), shipped `0.06510`). `.rin` -> Erina AST -> ARK AST, changing nothing below the ARK AST: `.rin` site files, a data-only `arklight.config.rin`, a spec that tracks ISO C99's shape and philosophy (not the C language), a Dart-like tree surface, plus a shared preamble, a fixed entry-point/`site`-method shape, Java-shaped exceptions and Platform APIs as an interface. **Accepted as written -- staged as a four-rung ladder (`v0.081`-`v0.084`) in [`docs/Implementation/ERINA-LANGUAGE-ADDENDUM.md`](../Implementation/ERINA-LANGUAGE-ADDENDUM.md); the Fun tier is retired in favor of an ordinary alpha maturity gate plus ENI, Erina's own gated escape hatch; the Compute stage is unscheduled, blocked on Open question 3.** |
| [`ARKlight-ISSUE-REGISTER.md`](ARKlight-ISSUE-REGISTER.md) | The single most important distinction, repeated: most of these are not evidence that ARKlight's central idea is as per current alpha needs to be addressed. The genuinely dangerous ones are the places where the implementation violates its own existing contract — especially hydration, CSP integration, reproducibility, and dev-build lifecycle. The rest are mostly the price of the chosen architecture: closed vocabulary, compiler-first semantics, WebView native targets, constrained runtime, and deliberate escape-hatch boundaries.|
| [`FETCH-HTTP-AS-PRIMITIVE-PROPOSAL.md`](FETCH-HTTP-AS-PRIMITIVE-PROPOSAL.md) | Proposal for `Action.fetch_json(target, url=..., method="GET")` and `State(..., fetch=...)` -- two narrow, closed-vocabulary additions (same-origin or `Site(trusted_fetch_origins=...)`-listed, JSON-only, GET-by-default) that let a site actually issue the read a `Provider` declaration only describes today, closing a gap `arklight/provider.py`'s own docstring names as still open. Not a reversal of the `Provider`/`PROVIDER-SDK.md` stance that ARKlight itself stays out of the vendor-SDK business. **Proposed. Not accepted, no version slot requested.** |
| [`EFFECT-CORE-IR-REDESIGN-PROPOSAL.md`](EFFECT-CORE-IR-REDESIGN-PROPOSAL.md) | Proposal to replace the growing per-addendum IR vocabulary behind `on_click=`/`Key.on(...)`/`Watch(...)`/the unbuilt `Hotkey(...)` (each its own AST node, validator, IR-extraction branch, compiled attribute, and near-duplicate runtime file) with one small, closed core shape -- `EffectBinding`/`DetectSpec` -- that every authoring function desugars into at a single lowering pass, bundled with a second, separate change (`Expr`, a recursive statically-typed value IR replacing the flat `Derive`/`Predicate` catalogs). Would have changed no site author's code. **Rejected as a bundle:** judged to make ARKlight's own syntax/internals more complicated for reliability the maintainer wasn't confident the redesign would actually deliver, with the costly part being almost entirely `Expr`'s recursion/type-lattice half. `Hotkey(...)` ships against the existing per-feature pattern instead. See [`EFFECT-BINDING-DISPATCH-CONSOLIDATION-PROPOSAL.md`](EFFECT-BINDING-DISPATCH-CONSOLIDATION-PROPOSAL.md) for the lower-risk `EffectBinding`/`DetectSpec` half re-filed on its own, with `Expr` named explicitly as still rejected. |
| [`EFFECT-BINDING-DISPATCH-CONSOLIDATION-PROPOSAL.md`](EFFECT-BINDING-DISPATCH-CONSOLIDATION-PROPOSAL.md) | Re-extracts the `EffectBinding`/`DetectSpec` dispatch-consolidation half of the rejected Effect Core IR redesign on its own -- unifying `on_click=`/`Key.on(...)`/`Watch(...)`/the unbuilt `Hotkey(...)`'s near-duplicate runtime dispatch (shared listener-attachment, modifier bookkeeping, and `ACTION_REGISTRY`/`PlatformAPIRef` dispatch) behind one closed, small core shape, with `Expr`/the recursive value IR named explicitly and repeatedly as still rejected, not reopened. Adds one independent item, a shared `BackendContext` to stop config/capability/experimental-flag checks from being inlined ad hoc at backend call sites (`fetch_json.py`, `csp.py`, `head_meta.py`). Surveys, but deliberately leaves unstaged, the `derivations`/`actions`/`behaviors` registry-boilerplate pattern, naming the auditability-vs-boilerplate trade-off rather than resolving it. **Proposed. Not accepted, no version slot requested.** |

## Contributing

If you add a new proposal, add a row for it in the table above. When
a proposal is accepted, move its content to the appropriate permanent
or staging location and remove it from here (or leave a one-line
pointer if useful history).
