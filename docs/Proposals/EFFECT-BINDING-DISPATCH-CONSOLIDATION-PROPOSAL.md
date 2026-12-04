# Proposal: EffectBinding/DetectSpec Dispatch Consolidation, Plus a Shared Backend Context

_(the lower-risk half re-extracted from the rejected Effect Core IR
redesign, plus one independent cross-cutting cleanup in the same
spirit -- less boilerplate, clearer separation of concerns, nothing
that touches the closed vocabulary's flat, enumerable shape)_

## Status

**Proposed. Not accepted, no version slot requested.**

This document does one narrow thing:
[`EFFECT-CORE-IR-REDESIGN-PROPOSAL.md`](EFFECT-CORE-IR-REDESIGN-PROPOSAL.md)
bundled two structurally different changes -- a trigger/dispatch
consolidation (`EffectBinding`/`DetectSpec`) and a recursive
value-computation IR (`Expr`, with a static type lattice) -- into one
proposal, and a maintainer rejected both together. The rejection's own
stated reasoning names costs that belong almost entirely to `Expr`
("a new recursive expression-IR layer, a static type lattice
`validate.py` has never needed before... a provably-terminating `Expr`
boundary a reviewer would have to actually try to defeat"), not to
`EffectBinding`. This proposal re-files the `EffectBinding`/`DetectSpec`
half on its own, unchanged in shape, with `Expr` named explicitly and
repeatedly as **out of scope and still rejected** -- not quietly
dropped, not reopened for debate here.

A second, independent item is added alongside it: a small shared
**backend context** object to stop configuration/capability/
experimental-feature checks from being inlined ad hoc at individual
backend call sites. It has nothing to do with `EffectBinding` and
could be accepted or rejected on its own; it's filed in the same
document because it answers the same complaint ("too much boilerplate,
not enough separation of concerns") from a different corner of the
tree, verified against the same codebase pass.

A third item -- the one-file-per-function pattern in
`arklight/backend/js/{derivations,actions,behaviors}/` and its
registry boilerplate -- is surveyed and **explicitly left unstaged**,
with the trade-off stated rather than resolved. See "Flagged, not
proposed" below for why.

## Relationship to `EFFECT-CORE-IR-REDESIGN-PROPOSAL.md` -- read that first

That document's Status block, verbatim:

> **Rejected.** No `EffectBinding`/`DetectSpec`/`Expr` code lands on
> `alpha`. A maintainer decided the costs this document itself lists
> -- a new recursive expression-IR layer, a static type lattice
> `validate.py` has never needed before, ten open questions spanning
> compiled-output compatibility and a provably-terminating `Expr`
> boundary a reviewer would have to actually try to defeat -- make
> ARKlight's own authoring and internal surface more complicated than
> the problem (four near-duplicate runtime fragments) justifies, with
> no confidence the result would be more reliable than what it
> replaces.

**That status does not change.** Nothing here reopens it. To be
explicit about what is and isn't carried forward:

**Carried forward, unchanged in shape:**

- The `EffectBinding`/`DetectSpec`/`RunTarget` dataclass sketch
  (reproduced below, identical to the rejected document's "Shape of
  the core" section, minus every line that mentions `Expr`).
- Overlaps 1-3 of "IR Layering: the orthogonality rule" -- the `run`
  vocabulary unification (`on_click="toggle"` string-vocabulary folding
  into `ACTION_REGISTRY`), the `ActionRef`/`PlatformAPIRef` single-union
  dispatch, and `on_reveal=` folding into a normal `DetectSpec`. None
  of these three needs `Expr` to make sense; none of them touch a value
  computation.
- Open Questions 1-7 of the original document (`KeyBinding` flattening,
  the compiled-attribute-format question, the two already-resolved
  scope/kind and `RunTarget`-union questions, sequencing against
  `.rin`, and whether `detect.kind` should be `SCHEMA`-registered).
  These are all dispatch-shape questions; none of them depend on
  `Expr` existing.
- The "Migration posture: strangler fig, not a cutover" plan, in the
  same order: land `EffectBinding` unused, migrate `Hotkey` first
  (never shipped, zero regression risk), `Key.on` second, `Watch`
  last, delete old code only after the full suite passes unchanged
  against each migration.
- The LLVM-intrinsics / Racket-desugaring precedent, which argued for
  "one core node, many authoring-surface macros" -- that argument
  never depended on the core node also being able to compute values.

**Dropped entirely, not summarized, not softened:**

- `Expr` itself -- the recursive, statically-typed value IR.
- "IR Layering" Overlap 4 (the purity boundary between `Expr` and
  `Effect`) -- meaningless once there is no `Expr`.
- Open Questions 8, 9, and 10 -- bounded iteration inside `Expr`,
  whether `Computed(deps=...)` can be inferred once `derive=` is a
  real tree, and where `Expr`'s type checker would live. All three are
  `Expr`-specific; none apply to `EffectBinding` alone.
- The Acceptance Criteria bullet requiring `Expr`'s purity boundary to
  survive adversarial review -- there is no purity boundary to defend
  when there's no `Expr` to defend it from.

If a future reviewer wants to revisit `Expr`, that is a conversation
about `EFFECT-CORE-IR-REDESIGN-PROPOSAL.md`, not this document. Nothing
below should be read as progress toward it.

## What already exists (verified against source)

The duplication `EffectBinding` was written to answer is real and
still in the tree, unchanged since the rejected proposal described it:

- **`arklight/backend/js/runtime/dispatch.py`** (`wireClickInterceptor`)
  -- one delegated `click` listener: reads `data-ark-on-click`, looks
  up the action in the shared `actions[name]` table, applies the five
  timing modifiers (`prevent`/`stop`/`once`/`debounce`/`throttle`) via
  its own `WeakSet`/`WeakMap` bookkeeping, dispatches inside a
  `try/catch` that calls `arkReportError`.
- **`arklight/backend/js/runtime/keys.py`** (`wireKeyInterceptor`) --
  one delegated `keydown` listener: its own ancestor walk to find the
  element with `data-ark-on-key`, its own `parseKeyModifiers` re-reading
  the same five modifier tokens, its own `WeakMap`/`WeakSet`/`WeakSet`
  debounce/throttle/once bookkeeping, dispatching through the same
  `actions[...]` table, the same `try/catch`-with-`arkReportError`
  wrapper -- a near-exact structural copy of `dispatch.py`'s bookkeeping,
  differing only in how the listener attaches.
- **`arklight/backend/js/runtime/watch.py`** (`wireWatchers`) --
  registered once from `initState()`, subscribes to the store, snapshots
  watched names, dispatches through the same `actions[...]` table on
  change, same `try/catch`-with-`arkReportError` pattern. (Its own
  docstring notes modifiers are deliberately not read here, which is
  itself an inconsistency the shared core would remove.)
- **`Hotkey`** -- not built. `arklight/ir/schema.py` only reserves the
  name; no `runtime/hotkey.py` exists. Per the rejected proposal's own
  Status line, it is "fully designed, not yet written," released to
  ship as a fourth hand-copy of the same pattern rather than stay
  blocked on an IR redesign.
- **`arklight/backend/js/render.py`**'s `_collect_usage` -- a function
  returning a 15-element positional tuple of sets/bools, unpacked by
  position at two call sites, with one boolean added per addendum
  since `vdom-5`. This is the concrete symptom: every new trigger
  source means editing the tuple's declared type, both unpacking
  sites, and the return statement, by hand, in lockstep, forever.

Three real runtime files share one dispatch table and duplicate
everything around it. That fact doesn't depend on `Expr`.

## Scope: exactly what this proposal does

### Item 1 -- `EffectBinding`/`DetectSpec` (no `Expr`)

```python
@dataclass(frozen=True)
class EffectBinding:
    detect: DetectSpec            # the one closed, small enum below
    run: tuple[RunTarget, ...]    # RunTarget = ActionRef | PlatformAPIRef
                                    # (one union, one dispatch loop)
    modifiers: tuple[str, ...]    # prevent/stop/once/debounce/throttle,
                                    # MODIFIER_REGISTRY unchanged

@dataclass(frozen=True)
class DetectSpec:
    kind: str       # "click" | "keydown" | "state-change" | "intersect"
    scope: str      # "element" | "page" | "window" -- not every kind
                     # supports every scope; validated per-kind
    params: dict    # e.g. {"key": "S", "key_modifiers": ("Ctrl",)} for
                     # keydown; {"name": "celsius"} for state-change
```

`on_click=Action.increment("count")` desugars to one `EffectBinding`
with `detect=DetectSpec("click", "element", {})`. `Hotkey("Ctrl+S",
then=Action.set(...))` desugars to `detect=DetectSpec("keydown",
"window", {"key": "S", "key_modifiers": ("Ctrl",)})`. `Watch("celsius",
then=...)` desugars to `detect=DetectSpec("state-change", "page",
{"name": "celsius"})`. `ActionRef.value` keeps its current shape
exactly -- "literal, `State` ref, or `Bind(...)`" -- since the only
thing that ever would have changed it (`Expr`) isn't here. The
desugaring happens once, early, in a single `_lower_effects(page) ->
list[EffectBinding]` pass -- the one place in the compiler that still
needs to know `on_click=`/`Key.on`/`Watch`/`Hotkey` are different
things. `validate.py`, IR extraction, `_collect_usage`, and the runtime
only ever see `EffectBinding` and branch, at most, on `detect.kind`.

On the runtime side: one dispatcher file, parameterized by
`detect.kind`, holding the debounce/throttle/once/prevent/stop
bookkeeping exactly once, with four small "how do I attach this
listener" cases (delegated `click`, delegated `keydown` with ancestor
walk, `store.subscribe`, window `keydown` reading a page-level blob)
replacing three-going-on-four near-full copies.

This changes **zero characters** of any site author's code.
`on_click=Action.*(...)`, `Key.on(...)`, `Watch(name, then=...)`, and
`Hotkey(key, then=...)` keep their exact signatures, their exact
validation errors, and -- pending Open Question 2, carried forward
unresolved -- either their exact compiled attributes or a separately
and explicitly signed-off new format. No `Computed(...)` call changes.
No `Derive.*`/`Predicate.*` call changes. The ~90-entry derivation
catalog stays exactly as flat, non-composing, and individually
enumerable as it is today -- the property that makes it possible to
test every kind by listing all of them, rather than by sampling a
grammar (a point worth naming directly, since it's the actual reason
`Expr` was the risky half and this isn't: nothing here turns a
testable set into a testable property).

### Item 2 -- a shared backend context (separation of concerns)

Independent finding, same audit pass: configuration, capability
checks, and experimental-feature gating are not threaded through any
one layer today -- they're read inline, at the point of use, inside
individual backend fragments.

- `arklight/backend/js/actions/fetch_json.py` -- an action *fragment*
  -- reaches into `arklight.experimental.FEATURES` and the site's
  trusted-origin configuration directly, inline, rather than being
  handed an already-resolved "is this allowed, and against what
  origins" answer.
- `arklight/config.py` is referenced from `arklight/backend/android/
  runtime.py` and `arklight/backend/desktop/runtime.py`, but not from
  anywhere in the HTML/CSS/JS backends -- config isn't threaded through
  a shared service for the web target at all.
- Capability/experimental checks are inlined ad hoc at several other
  call sites too (`backend/html/csp.py`, `backend/html/head_meta.py`,
  `backend/js/render.py`), each deciding independently how to ask the
  same kind of question.

By contrast, `arklight/capabilities.py` and `arklight/provider.py`
already show what a real interface layer looks like in this codebase
-- a small, closed, validated vocabulary with one entry point -- just
scoped to third-party capability advertisement and external-service
declarations respectively, not to the compiler's own internal
backend-rendering call sites.

**Proposal:** a single `BackendContext` (or similarly named) value,
built once per build from already-resolved `Config`/experimental-flag/
capability state, and passed down into the backend render functions
that currently read global/module-level state inline. Individual
fragments (`fetch_json.py` and friends) take the pieces they need as
arguments instead of importing and querying global modules themselves.

This is **wiring, not a new mechanism**: no new runtime behavior, no
new compiled output, no new authoring surface, no change to what any
fragment is allowed to do -- only where it gets the answer from. It
fits "Compiler First, Runtime Last" the same way the rest of the
compiler does: this is compile-time plumbing, not a runtime feature,
so none of `SYSTEM-DESIGN-AGREEMENTS.md`'s Section 8 questions ("what
information is unavailable at compile time," "does the target platform
already provide this") even apply -- there's no new thing happening at
runtime to justify.

### Flagged, not proposed -- the derivation/action/behavior registry boilerplate

The third thing a full-codebase pass turns up, named honestly rather
than smuggled into "Scope" above:

`arklight/backend/js/derivations/` (77 files), `.../actions/` (9
files), and `.../behaviors/` (5 files) are one function per file, each
file an identical shape -- a docstring, `from __future__ import
annotations`, a `NAME` constant, a `JS_FRAGMENT` string -- wired
together by a hand-maintained, one-line-per-entry dict in each
directory's `__init__.py` (`DERIVATION_MODULES = {sum.NAME: sum,
multiply.NAME: multiply, ...}`, and so on). Every derivation also
exists a third time, as a Python mirror, in `arklight/ir/build.py`'s
`_evaluate_derivation` -- a ~250-line `if kind == "sum": ... elif kind
== "multiply": ...` chain that recomputes the same logic at build time
so server-rendered `Bind(...)` text never disagrees with what the
client recomputes.

That's real, hand-maintained boilerplate, and it grows by exactly one
line per new primitive, forever, same as `_collect_usage` did before
`EffectBinding`. But it is not the same kind of problem `EffectBinding`
solves, and this proposal deliberately does not reach for the same fix:

- Collapsing the *triple* duplication (schema spec + JS fragment +
  Python mirror) into one source of truth is, in practice, exactly the
  move `Expr` was trying to make on the value side -- "stop writing
  the same computation three times" is "make values composable," which
  is the half already rejected, for reasons (recursion, a new type
  lattice, enumerability-by-testing breaking down) that don't go away
  just because this proposal is narrower in intent.
- The one-file-per-entry pattern is **explicitly, intentionally
  designed this way** -- `behaviors/__init__.py`'s own docstring states
  the extension contract directly: "Adding a new named behavior later
  is: one new module here..., one new `BEHAVIOR_REGISTRY` entry, and a
  line in `BEHAVIOR_MODULES` below." That's not an oversight; it's the
  same trade this project already made everywhere else -- a closed,
  flat, individually-auditable vocabulary, at the cost of per-entry
  hand-wiring.

A narrower, zero-semantic-risk version of this idea does exist and is
worth naming even though it isn't being proposed here: replace only the
hand-written `MODULES`/`FRAGMENTS` dict literals with a directory-scan
auto-discovery helper (import every module in the package, key by its
own `NAME`), leaving the Python-mirror duplication, the flat vocabulary,
and every test untouched. The reason it's left out rather than bundled
in as "obviously fine": the one-line-per-entry dict is also the thing
a reviewer currently reads to see, at a glance, in one diff, that a new
primitive was added -- auto-discovery would make that silent (drop a
file in the folder, it's picked up, no corresponding line in a
reviewed file). That's a real trade-off between less boilerplate and
less visible auditability, not a correctness question, and it deserves
its own explicit maintainer decision rather than riding in on this
document's back. **Left unstaged, open, not recommended either way.**

## Philosophy-fit checklist

- **Does this add a new runtime mechanism?** No. It replaces three
  (going on four) existing runtime files with one, parameterized by a
  closed `kind` field. Net runtime code shrinks; nothing new is
  introduced that the browser didn't already need to do.
- **Does this change what the compiler can decide at build time versus
  the browser at runtime?** No. Every trigger mechanism already
  dispatches at runtime today (user input, a state change, a key press
  -- all genuinely unknowable at compile time, per Section 2 of
  `SYSTEM-DESIGN-AGREEMENTS.md`'s own list). This proposal changes how
  many copies of that runtime code exist, not when the decision gets
  made.
- **Does this touch the closed-vocabulary guarantee?** No. `detect.kind`
  is a closed, small, named set, exactly like `ACTION_REGISTRY`/
  `MODIFIER_REGISTRY` already are. No `eval`, no new expression
  evaluation, nothing a site author writes becomes more expressive than
  it is today.
- **Does this chase framework feature parity for its own sake?**
  No -- `SYSTEM-DESIGN-AGREEMENTS.md` Section 17's "the existence of a
  feature elsewhere is not evidence ARKlight needs it" is explicitly
  not the argument here. The argument is the opposite shape: an
  internal-plumbing duplication that already exists in this tree,
  verified against the actual source, not borrowed from what another
  framework happens to do.
- **Does the Backend Context item introduce a dependency-injection
  framework, a service locator, or any new abstraction layer bigger
  than the problem?** No -- it's a single plain value threaded as a
  function argument through call sites that already exist, matching
  the shape `capabilities.py`/`provider.py` already use elsewhere in
  this codebase. No new package, no new registration mechanism beyond
  what's already there.

## What this proposal is not

- **Not** a reopening of `Expr`, the recursive value IR, or the static
  type lattice. That half stays rejected, under its own document,
  unchanged.
- **Not** a change to any site author's code, any already-shipped
  authoring surface, or (absent a separate, explicit decision on Open
  Question 2, carried forward unresolved) the compiled HTML attribute
  format.
- **Not** a step toward Vue/React-style composable derivations. The
  derivation/predicate catalog stays exactly as flat and individually
  enumerable as it is today.
- **Not** a decision to adopt directory-scan auto-discovery for the
  registry files -- that's named and left explicitly open, not
  accepted scope.
- **Not** a fix for the triple-mirrored derivation logic (schema +
  JS fragment + `build.py` Python mirror). That remains real,
  unaddressed, and out of scope here.

## What "accepted" would look like

If accepted, this splits into two independent tracks, since they don't
depend on each other:

- **`EffectBinding`/`DetectSpec`**: staged as its own addendum (e.g.
  `EFFECT-BINDING-ADDENDUM.md`), reusing the rejected proposal's
  "Migration posture: strangler fig, not a cutover" order unchanged --
  land unused, migrate `Hotkey` first (zero regression risk, nothing
  shipped yet to break), `Key.on` second (one dedicated test file,
  `tests/test_on_key.py`, run unchanged against the new dispatcher),
  `Watch` last (oldest, most depended-on), and only then delete
  `_collect_usage`'s old per-feature booleans. Open Question 2 (the
  compiled-attribute-format question) gets its own explicit sign-off
  before that stage, exactly as the original document required.
- **Backend Context**: a smaller, single-stage change -- introduce the
  value, thread it through `fetch_json.py`/`csp.py`/`head_meta.py`/
  `render.py`'s call sites, verified by the existing test suite passing
  with no behavior change. No addendum document needed unless the
  maintainer wants one for the record.
- **Registry auto-discovery**: stays unstaged pending a separate,
  explicit decision on the auditability trade-off named above. Not
  blocking either track.

## Amendments on acceptance

_(none yet -- filled in here if and when any part of this is accepted,
following the pattern every other accepted proposal in this folder
uses)_
