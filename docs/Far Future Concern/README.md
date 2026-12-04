# Far Future Concern

## Overview

Speculative/backlog material that isn't a near-term priority: two
backends (KaiOS, Windows Phone), one post-`v1.0` data-service idea
designated `v1.2`, and three proposals deliberately deprioritised out
of `docs/Proposals/` on 2026-12-05 (a second KaiOS approach, a WASM
sandbox for curated JS, and a second Erina class kind) -- moved here
because none is a near-term priority, not because any was rejected on
the merits. Kept around in case the project picks them up later, not
because work on them is active now.

**These are working references only, nothing more.** Each file exists
to hold design thinking for something that may or may not ever be
built. If an item here is picked up, its doc graduates into an
active working reference (and eventually into the permanent record
once shipped); if not, it's cleared out once it no longer reflects a
concern worth tracking. Either way, nothing in this folder is meant to
be kept indefinitely as-is.

## Index

| File | Covers |
| --- | --- |
| [`KAIOS-BACKEND-IMPLEMENTATION.md`](KAIOS-BACKEND-IMPLEMENTATION.md) | Staged implementation plan for a potential KaiOS packaging backend. |
| [`kaios-app-design-doc.md`](kaios-app-design-doc.md) | Systems-level design doc for building real applications on KaiOS. |
| [`WINDOWS-PHONE-BACKEND.md`](WINDOWS-PHONE-BACKEND.md) | Notes on a (very) speculative Windows Phone backend. |
| [`POCKETBASE-REIMPLEMENTATION-PROPOSAL.md`](POCKETBASE-REIMPLEMENTATION-PROPOSAL.md) | Proposal, designated `v1.2` (after `v1.0` ships), for a PocketBase-shaped, standard-library-only data service -- collections, records API, auth, files, realtime, admin -- whose *definition* layer is authorable in Python or Erina with identical meaning. Records the 57,000-line scale of the target, the client-side fetch gap that blocks the beginner story, and which Provider scope lines acceptance would have to amend. **Not accepted, holds no version slot.** |
| [`AVM-WASM-SANDBOX-PROPOSAL.md`](AVM-WASM-SANDBOX-PROPOSAL.md) | Moved from `docs/Proposals/` 2026-12-05 (deprioritised, not rejected). Not accepted, filed for maintainer review: a curated-package WebAssembly sandbox ("AVM") that would let ARKlight consume existing JavaScript libraries, from a maintainer-curated catalog only, in isolated, discardable WASM sandboxes -- without ever exposing JavaScript or npm to the site author. Requests no version slot; its own ladder uses placeholder `A0`-`A6` labels pending acceptance. |
| [`KAIOS-NATIVE-TARGET-PROPOSAL.md`](KAIOS-NATIVE-TARGET-PROPOSAL.md) | Moved from `docs/Proposals/` 2026-12-05 (deprioritised, not rejected). Proposal for KaiOS as a target-specialized backend rather than a packager: KaiOS needs no host shell (Gecko *is* the app runtime, a packaged app is a ZIP with a `manifest.webapp`), but the existing Web build can't simply be zipped and shipped -- the input model (D-pad/softkeys, no pointer), the engine floor (KaiOS 2.5 = Gecko 48), and layout CSS assuming grid/flex `gap`/`min()`/`clamp()` all break it. **Proposed. Not accepted, not staged, not scheduled against a version.** If accepted, supersedes the packaging-only framing in [`KAIOS-BACKEND-IMPLEMENTATION.md`](KAIOS-BACKEND-IMPLEMENTATION.md)'s §§1-3/§7 without touching its manifest design, ZIP-reuse prerequisite, staged CLI ladder, or out-of-scope list -- see that file's own note on the two competing plans. |
| [`ERINA-DYNAMIC-CLASS-WASM-PROPOSAL.md`](ERINA-DYNAMIC-CLASS-WASM-PROPOSAL.md) | Moved from `docs/Proposals/` 2026-12-05 (deprioritised, not rejected; filed and renamed alongside the Erina language itself). Proposal for a second, distinct Erina class kind -- **dynamic classes** -- compiled ahead-of-time to WebAssembly instead of lowered to ARK AST, for application business logic the closed tree-authoring surface was never meant to carry. Adds the Java-adjacent features the accepted language ladder left out (generics, monomorphized at compile time; real fields/constructors; overloading; interfaces with default methods; enums with fields), reuses the tree-authoring side's exceptions and Platform-APIs-as-interface syntax rather than duplicating it, and calls in via a new closed `DynamicClassRef`, never `eval`. Gated as its own alpha-only tier, distinct from ENI and from `AVM-WASM-SANDBOX-PROPOSAL.md` (curated *existing* JS libraries in sandboxes, not compiled *authored* Erina source). **Proposed. Not accepted, no version slot requested.** |
