# Design Notes

Working notes on ARKlight's current ceiling and where it honestly sits
relative to other tools. Not a spec -- a record of reasoning, kept so
future milestone decisions don't re-litigate the same questions from
scratch. Fold new discussions in here as they happen.

_Current as of **v0.063** (latest shipped milestone). Each section
below already carries its own status/version tag in its heading
(`(DONE)`, `(PLANNING)`, `(as of vX.XXX)`, etc.) -- that per-section
tag, not this file's own edit date, is the source of truth for
whether a given section's design is still aspirational or has
shipped. Those tags are kept current when a described milestone's
status changes (see `PROGRESS.md`'s Snapshot table for what's landed
right now); if you find one that's drifted, that's a bug in this file
worth fixing on sight, the same as any other stale fact._

## What `style={...}` can and can't reach (as of v0.003)

There's real headroom in the `style={...}` escape hatch that isn't
obvious at a glance: gradient text, `box-shadow` depth on `.card`-style
containers, and decorative inline SVG icons via
`Image(src="data:image/svg+xml...")` all work today, because they're
just CSS values or a data URI -- legal inside a plain `style="..."`
string or an `src="..."` attribute. No engine change needed to use any
of that.

**The real ceiling** is structural, not a matter of trying harder with
props:

- **No `:hover`/`:focus` styling on your own elements.** Inline
  `style=` has no pseudo-classes. You only get the free hover ARKlight's
  own stylesheet already puts on real `<a>`/`<button>` tags -- and even
  that gets clobbered if you also set an inline `color`.
- **No `@media` queries, `@keyframes` animations, or custom
  `@font-face`.** All of these need a `<style>` block or an additional
  `<link>` in `<head>`, and `Page` never renders anything into `<head>`
  except the title and the one fixed stylesheet (see
  `arklight/backend/html/render.py::_render_page`).
- **No JavaScript beyond the fixed `on_click` behavior vocabulary.**
  This isn't a gap to be closed casually -- it's the project's explicit
  non-goal ("the browser never executes Python," and nothing
  user-authored runs either). v0.003 added a *named, closed* set of
  behaviors (`toggle`, `scroll-to`) for exactly this reason: real
  interactivity without reopening that door to arbitrary strings.

None of these are hard blockers on any current milestone, but they're
the honest boundary of what a `style=`/`class_name=` prop can reach.
Custom fonts and responsive breakpoints in particular would need a real
`<head>` extension point on `Page` -- a plausible, scoped addition, not
yet on the roadmap.

## Vocabulary extension addendum: closing the vocabulary gap, not the structural ceiling

This addendum (folded into v0.003, not a new version) added ~46 component types (semantic layout, text-level
semantics, forms, tables, media) and two more closed JS behaviors
(`copy`, `dismiss`). It's worth being precise about what that does and
doesn't change against the ceiling described above, since it would be
easy to overstate:

**What it closes:** the earlier schema (`Page`, `Container`, `Heading`,
`Text`, `Button`, `Link`, `Image`, `List`, `Item`) couldn't express a
form, a table, a `<nav>`/`<header>`/`<footer>` landmark, an accordion,
or a code block without abusing `Container`/`Text`. That's a real gap
for "production grade" static sites -- a landing page with a contact
form or a docs page with a table couldn't be built at all. It's closed
now, and it's closed the way everything in this schema is: data added
to `arklight.ir.schema.SCHEMA`, not new compiler logic. Normalize,
validate, and build didn't change.

**What it doesn't close, confirmed against the v0.003 source, not
guessing:**

- **Still no `@media`/`@container` queries.** The new `.stack`,
  `.cluster`, `.sidebar`, `.switcher`, `.grid`, `.center`, `.reel`
  utility classes in the CSS backend are all *intrinsic* -- built from
  `minmax()`, `auto-fit`, `clamp()`, and `flex-basis` arithmetic that
  reads the container's own available width, never the viewport's.
  That's a genuine, well-established answer to "no breakpoints" (the
  pattern predates ARKlight -- see Every Layout's Stack/Cluster/
  Sidebar/Switcher/Grid primitives), but it is not the same feature as
  an explicit `@media (max-width: 600px) { ... }` rule, and there are
  real layouts (e.g. "hide this entirely on mobile," not just "let it
  reflow") that only an actual media query can express. `Page` still
  renders nothing into `<head>` beyond title + the one fixed
  stylesheet, so there's still no place to put one even if a user
  hand-wrote the CSS.
- **`copy`/`dismiss` are still closed-vocabulary, not "more state."**
  They extend the same fixed dispatch table `toggle`/`scroll-to`
  already used (`arklight.backend.js`'s `behaviors` object) -- no
  `eval`, no `new Function`, nothing user-authored ever executes. This
  is more surface area on the existing non-goal boundary, not a
  loosening of it.
- **`<details>`/`<summary>` sidesteps the JS ceiling rather than
  raising it.** It's a genuine, valuable addition (an accordion needs
  zero `on_click` wiring now), but it works because the *browser*
  ships the interactivity natively, not because ARKlight's runtime
  grew a new capability.

Net effect: v0.003 makes ARKlight capable of authoring the kind of page
a small business site or docs section actually needs (nav, forms,
tables, disclosure widgets, code samples), and gives it an honest,
non-hacky story for "responsive" within the no-breakpoints constraint.
It does not move the needle on the "who needs this" section below, and
it does not touch the reactivity/IR-state gap discussed later in this
document -- those remain the real forks in the road for v0.010/v0.100.

## Who actually needs this

A narrow but real slice of people, worth stating plainly rather than
overselling:

**Good fit:**
- Python developers who need a handful of static pages and don't want
  to touch HTML/CSS/JS directly -- internal tools, docs stubs, a
  landing page for a Python project, pages templated out of a script
  from data already in Python.
- People who value "boring and predictable" over "capable" -- no
  template language, no build toolchain, no npm, just functions
  returning functions.
- Teaching/learning contexts -- the compiler pipeline (AST -> IR ->
  backends) is small and readable enough to be a genuinely good "how
  does a compiler work" example, independent of whether anyone ships a
  real site with it.

**Not a fit today:**
- Anyone who needs interactivity beyond a closed, small behavior
  vocabulary (menus, toggles, scroll-to, copy-to-clipboard, dismiss --
  as of v0.003, `<form>`/`<input>` etc. can be *authored*, but there is
  still no client-side validation or submit handling; a `Form` posts
  like a plain HTML form always has, or goes nowhere without a real
  backend to receive it).
- Anyone who needs more than one page layout shape -- everything is
  still capped at a fixed-width column by default (the v0.003 `.stack`/
  `.cluster`/`.sidebar`/`.grid`/etc. utilities are opt-in per
  `class_name`, not a different default `Page` shape).
- Anyone who needs an explicit `@media` breakpoint rule (e.g. "hide
  entirely on mobile," not "reflow based on width") -- v0.003's
  intrinsic layout utilities cover a lot of the same ground without
  one, but they're not a substitute for every use of a real media
  query (see the v0.003 section above).
- Teams -- there's no component reuse mechanism yet beyond "write a
  Python function" (v0.010 on the roadmap), which is fine solo and gets
  messy with more than one contributor.

The honest positioning: a hobby-project-shaped tool at a
hobby-project-shaped maturity level. Legitimately pleasant for small,
personal, Python-only static sites; not a Jekyll/Hugo/Astro competitor
yet, and not trying to be at this stage.

## Is this "early Svelte"? No -- and being precise about why matters

Structurally, the origin story rhymes: a small, mostly-solo project.
But two things mattered more to Svelte's actual trajectory than "it
started small":

1. It sat mostly unnoticed for roughly two and a half years. What
   changed at v3 wasn't polish, it was a genuinely new technical
   insight -- compiling the framework away entirely (no virtual DOM,
   dramatically less shipped JS than React/Vue for equivalent UI) --
   that solved a pain the entire frontend world was actively feeling.
2. Svelte's author already had an audience and credibility from a
   previous framework and a bundler most of the JS ecosystem already
   used. That's not a repeatable ingredient by force of will.

ARKlight's pitch -- "write Python, get HTML, no template language" --
is a real ergonomic choice, but it isn't new. `htpy` already offers
plain-Python HTML construction with no template language. FastHTML
does the same and *already ships the JS-interactivity story* (via
HTMX) that ARKlight only started sketching in v0.003. Both are mature
in a niche ARKlight is only just entering.

**Where ARKlight might actually differentiate:** styled-by-default
output. None of htpy/FastHTML ship an opinionated default stylesheet
the way ARKlight's CSS backend does -- "beautiful with zero CSS
written" is a real, currently-unclaimed angle worth protecting as the
roadmap continues, more than trying to out-feature FastHTML on JS.

## Does v0.060 (user-defined components) change the comparison?

Only partially, and in a way that sharpens the distinction rather than
closing it. `v0.060` (shipped in full, Stages 0-4 -- see
[`USER-DEFINED-COMPONENTS.md`](./USER-DEFINED-COMPONENTS.md) for the
reference) replaced "write a Python function and call it" (the old
`nav()` pattern in the example site) with real composable, reusable
components -- registered, props-checked, participating in `arklight
search`'s typo suggestions -- closing real ergonomic ground with
htpy/FastHTML, and bundling default per-component styling as a genuine
differentiator neither of those tools has.

What it does **not** touch: the actual reason Svelte broke out, which
is reactive UI with a minimal runtime. ARKlight's explicit non-goal is
no client-side runtime executing user logic at all. These aren't
different maturity points on the same axis -- they're different
categories of tool. Even fully built out per the current roadmap,
ARKlight's ceiling looks like a well-designed **Python-native static
site generator** (a Jekyll/Hugo analog), not a **UI framework**
(a Svelte/React/Vue analog). Reaching that second category would
require reintroducing exactly the kind of client-side state and
reactivity the whole project is currently built around avoiding.

## The "authoring layer that compiles to real frameworks" reframe

A sharper, and legitimate, alternative framing: ARKlight isn't trying
to be the frontend -- it's the Python-authoring layer in front of
*other* frontend frameworks, via Vue/Svelte backends (once slotted at
`v0.100`; see the decision at the end of this section). There's real precedent: **Mitosis** (Builder.io) compiles one
component definition to React, Vue, Angular, Svelte, Solid, Alpine,
Qwik, and more, and is used in production for design-system syncing and
Figma-to-code pipelines. So "single authoring layer, many framework
targets" is a proven category, not a fantasy -- and it's a much better
answer to "who needs this" than competing with static-site generators
on static output alone.

**Why this changes difficulty, not just destination.** Mitosis's own
source components carry state (`useState`), event handlers
(`onChange`), and reactive bindings (`bind:value`) -- because that's
the substance that actually gets translated into each target
framework's own reactivity primitive (React's hooks, Vue's `ref()`,
Svelte's `let` assignments, Angular's `[attr.value]`). That reconciliation
across reactivity models is the hard part of a project like that, not
reformatting tags.

ARKlight's `IRNode` today is `type / props / children` -- full stop.
No state, no event bindings, no notion of "this changes." A
hypothetical `VueBackend` or `SvelteBackend` written against the
*current* IR could only emit `.vue`/`.svelte` files with a static
`<template>` and an empty `<script>` -- static HTML wearing a different
file extension, not "hooking into Vue or Svelte." Zero reactivity in,
zero reactivity out.

**The honest state of the architecture:** the Backend Interface itself
is genuinely ready for this -- `Backend.render(ir) -> {path: contents}`
doesn't care what the target is, and multiple backends already run over
the same IR today (HTML + CSS + JS, as of v0.003). **The IR is not
ready.** Before "v0.100 alternate backends" can mean more than a
novelty, the roadmap needs a milestone it doesn't have yet: adding
state and event semantics to both the Python API and the IR itself
(something like `State(0)`, `on_click=increment` referring to a real
state mutation rather than a fixed behavior name, and
runtime-aware conditional/list rendering instead of Python-side-only
control flow). That's plausibly a bigger lift than everything shipped
through v0.003 combined -- it's the same cross-framework
reactivity-model reconciliation that makes Mitosis's own codebase
non-trivial, and Mitosis starts from JSX, already one hop from any JS
framework. ARKlight would be doing that reconciliation starting from
Python semantics, which is a bigger conceptual jump.

This doesn't make the reframe not worth pursuing -- it means "assuming
this reaches v0.010" doesn't get meaningfully closer to it by itself.
The missing piece for that vision isn't component reuse, it's
reactivity, and that deserves its own named milestone rather than being
assumed inside v0.100.

**Decision (2026-09-20): Vue and Svelte backends will not be built.** This
section is kept as the reasoning that led there, not as a plan. Nothing in
the roadmap schedules them, and `v0.100` is the Desktop backend. ARKlight's
output stays plain HTML/CSS/JS, and its native targets are packaging
backends over an already-built `build-dir`.

## v0.0035 / v0.048 design: stateful JS, CLI scaffolding, responsive + head extension (v0.0035 + v0.004a + v0.048 all DONE)

This section is a design doc, written before any of it is built, so the
shape gets agreed on before code exists (same discipline as the
Alpine/htmx-vs-Reflex research that preceded v0.003). Status has moved
on since it was written -- see PROGRESS.md for what's actually landed
(v0.0035 and the CLI-scaffolding half of what was originally called
"v0.004" are both DONE; the CSS `@media`/`<head>` half, renumbered
v0.048, has since shipped in full too -- both Stage A and Stage B).

Three initiatives, originally staged as two named milestones so this
didn't land as one undifferentiated grab-bag:

- **v0.0035 -- Stateful JS (DONE).** The breadcrumb for this already
  exists in the v0.003 commit history ("Next is adding states in
  V0.0035"). This is the reactivity/IR-state milestone this document
  has been calling the real prerequisite for v0.100 (alternate
  backends) to mean anything.
- **v0.004a -- CLI scaffolding (DONE).** Shipped independently of
  state landing first.
- **v0.048 -- responsive/head extension (DONE).** The other half
  of the original "v0.004" grouping; renumbered once v0.004a shipped
  ahead of it. Both stages (A: `meta`/`links`; B: `responsive_style` +
  `@media` compilation) have since shipped -- see `PROGRESS.md`.

### v0.0035: stateful JS -- capability, not vocabulary

Explicit constraint from the person requesting this: don't add new
*named* behaviors (no `increment`, no `fetch-submit`, etc. yet) --
make the **compiler** capable of arbitrary future client-side behavior,
so new vocabulary later is additive data, not a compiler rewrite. Two
separate refactors accomplish this:

**1. Behaviors become a registry, not a hardcoded dispatch table.**
Today `KNOWN_BEHAVIORS` (`arklight/ir/schema.py`) is a flat
`frozenset`, and `RUNTIME_JS` (`arklight/backend/js/render.py`) is one
hand-written JS string with an if/else-shaped `behaviors` object
inside it. Both become data:

- `KNOWN_BEHAVIORS: frozenset[str]` -> `BEHAVIOR_REGISTRY: dict[str,
  BehaviorSpec]`, where `BehaviorSpec` names optional extra props
  (e.g. `toggle_class`) the same way `NodeSpec` already documents
  required props for HTML components. `KNOWN_BEHAVIORS` stays as a
  derived `frozenset(BEHAVIOR_REGISTRY)` so Validation's existing
  check doesn't need to change shape.
- The JS runtime is assembled from small per-behavior fragments
  (`arklight/backend/js/behaviors/*.py`, one dict entry each: name ->
  JS function body as a string) instead of one monolithic
  hand-maintained string. `JSBackend.render()` concatenates only the
  fragments actually referenced by the site's IR (a real, if small,
  step towards the "future pass emitting only used behaviors" already
  flagged as a follow-up in PROGRESS.md).
- This alone adds zero user-facing vocabulary. It's the refactor that
  makes "add one more behavior later" a one-file, additive change
  instead of touching a hand-maintained JS string and its Python
  dispatch in lockstep.

**2. A real `State` primitive in the IR, with a closed *action*
vocabulary instead of a closed *behavior name* vocabulary.**

- New API: `State("count", 0)` -- declared inside `Page(...)`, becomes
  a `state: dict[str, Any]` field on the IR's `Page` node (not a prop
  on some other node; state belongs to the page, same way `title`
  does today).
- New API: `Bind("count")` -- usable anywhere a literal prop value is
  accepted today (`Text(Bind("count"))`, later `class_name=Bind(...)`
  for conditional classes). Marks "this value tracks state `count`" in
  the IR instead of being a static string. Validation checks every
  `Bind(...)` references a `State(...)` actually declared on that
  page, same "catch it at compile time" guarantee the rest of
  Validation already provides.
- New API: `Action.set(name, value)`, `Action.increment(name,
  delta=1)`, `Action.toggle_bool(name)` -- structured objects, not
  strings, passed to `on_click=` (or a future `on_change=`, etc.)
  alongside or instead of today's behavior names. Still a **closed,
  described vocabulary** -- never an arbitrary JS/Python string, so
  "the browser never executes anything ARKlight didn't ship" stays
  true. What's different from today's `KNOWN_BEHAVIORS` is that
  actions are driven from `ACTION_REGISTRY` (same registry pattern as
  behaviors above), so *this* project can add `Action.append_to_list`,
  `Action.set_from_input`, etc. later as pure data, without whoever
  writes those later needing to touch `JSBackend`'s generation logic.
- `JSBackend` emits, only for pages that declare `state`, one small
  fixed reactive core: a `createState(initial)` closure, a
  `data-ark-bind="count"` -> re-render wiring pass, and an action
  dispatcher that walks `ACTION_REGISTRY` the same way the existing
  behavior dispatcher walks `BEHAVIOR_REGISTRY`. Still one static,
  fully-readable runtime file. Still no `eval`, no `new Function`, no
  string ever executed as code -- the extensibility is in the
  registries being open to new *data*, not in the runtime becoming a
  general-purpose interpreter.
- Net result, matching the actual ask: "any kind of JS API which can
  be built in the future" becomes possible by adding registry entries
  (new `BehaviorSpec` / `ActionSpec` + a JS fragment), not by changing
  `normalize.py`/`validate.py`/`build.py`/the `Backend` interface --
  exactly the same "grow as data" discipline the two vocabulary
  addenda already established for HTML components, applied to JS for
  the first time.

### v0.0035: stateful-JS vocabulary addendum I

Once the registry/capability refactor above landed, growing the
*vocabulary* itself is meant to be additive data -- same discipline as
the two HTML vocabulary addenda already applied to `SCHEMA`. This is
the first time that's been exercised for `ACTION_REGISTRY`: two new
entries, picked for being the gaps real usage hits almost immediately
rather than a speculative full list.

- **`Action.decrement(name, delta=1)`.** `increment` shipped without
  its natural counterpart. Routing a `-1` button through
  `Action.increment(name, delta=-1)` works, but it's a footgun by
  omission (nothing stops the sign from being wrong, and it's not the
  obvious way to decrement) -- a counter demo needs both buttons about
  as often as it needs either one.
- **`Action.reset(name)`.** Puts a state key back to the value it was
  declared with in `State(...)`, without the call site hardcoding that
  value a second time (and needing an edit at every call site if the
  initial value ever changes). Implemented as a `reset(key)` method on
  the reactive core's `createState` closure -- it reads the store's own
  captured `initial` snapshot, not a value threaded through from
  Python -- so the action fragment itself (`arklight/backend/js/actions/reset.py`)
  is a one-line call into the core, same shape as every other action.

Both are additive: new `ACTION_REGISTRY` entries, new
`arklight/backend/js/actions/*.py` fragment modules, new `Action.*`
static methods on `arklight.api.Action`. No change to
`normalize.py`/`validate.py`/`build.py`/`JSBackend`'s generation logic,
confirming the registry refactor's actual point.

**Deliberately left for a future version, not included here** (this
addendum is intentionally the *most commonly needed* two, not an
exhaustive pass):

- List actions (`Action.append`, `Action.remove`) -- addressed in
  addendum II directly below.
- Derived/computed state (a value computed from other state keys,
  re-evaluated on every change) -- changes what `createState` *is*,
  not just what actions exist.
- `Action.set_from_input` / binding a state key directly to a form
  control's value on `input`/`change` (not just `click`) -- needs an
  `on_change=`-shaped prop family, not just a new action name.
- Debounced/throttled actions -- a timing concern orthogonal to what
  an action does, better solved once as a wrapper than duplicated per
  action.

### v0.0035: stateful-JS vocabulary addendum II

Second growth pass on `ACTION_REGISTRY`, same mechanism as addendum I
above. Where addendum I filled the two most obvious gaps in *scalar*
state actions, addendum II is the first to touch **list-valued**
state -- `State("items", ["milk", "eggs"])` -- rather than assume
every state key is a number/bool/string.

- **`Action.append(name, value)`.** Appends one value to a
  list-valued state key. Implemented as `store.set(key,
  list.concat([args.value]))` -- goes through the existing `set`
  mechanism on the store, not a new store method, so the change stays
  inside the action fragment (`arklight/backend/js/actions/append.py`)
  rather than touching `createState` itself.
- **`Action.remove(name, index)`.** Removes the element at `index`
  from a list-valued state key, via `list.filter(...)`. Deliberately
  index-based, not value-based: a value-based `remove` would need an
  equality rule for objects/lists (reference equality? deep equality?)
  that index-based removal sidesteps entirely, and "remove the Nth
  item in a rendered list" is the actual common case (e.g. a rendered
  list where each item already knows its own index).

**What made this scoped-and-shippable rather than the "needs its own
design pass" addendum I deferred it as:** the *rendering* half turned
out to need zero new work. `renderBindings`'s `el.textContent =
store.get(key)` was written assuming a scalar, but handing it an array
just invokes JS's own `Array.prototype.toString()` (elements joined by
commas) -- not pretty, but a real, working display for something like
a tag list or an item count, with no change to `Bind`, `data-ark-bind`,
or `renderBindings` at all. That's what kept this a same-shape
registry-entry addendum instead of a rendering-pipeline redesign.

**What's still explicitly out of scope, and why it stays that way:**

- **Per-item list rendering/templating** -- one `<li>` per item, each
  with its own wired-up remove button referencing its own index. This
  is the real remaining gap for a production todo-list/tag-editor
  style UI, and it's a materially different feature: it needs the
  compiler to emit a template *per item* and re-render that template
  set on every change, not just re-run `renderBindings` over a single
  bound element. Comma-joined display is a stopgap, not the end state.
- **Derived/computed state, `Action.set_from_input`,
  debounced/throttled actions** -- unchanged from addendum I's
  reasoning above; still bigger-than-a-registry-entry design work.

### v0.004a: CLI scaffolding (`arklight new`) -- DONE

```
arklight new <name> [--template simple|production] [--dir PATH]
```

- **`simple` (default).** Beginner-shaped: a single `site.py` with one
  or two inline pages, mirroring `examples/hello_site/` almost
  exactly. Goal: zero-thinking path from `arklight new my-site` to a
  working `arklight build` with nothing to wire up.
- **`production`.** Mirrors Product-Showcase's proven layout --
  `site.py` + `components/` + `pages/` + `content/` + `assets/` -- and
  bakes in fixes for the real gotchas that project's `architecture.md`
  documented from actually building a six-page site, rather than
  re-documenting them in a README for the next person to hit:
  - `site.py` is generated with every page wrapped in a real
    `@site.page("/route")` decorator (never the equivalent call form),
    since static discovery only recognizes the decorator.
  - Scaffolded `components/__init__.py` / `pages/__init__.py` /
    `content/__init__.py` exist up front so the package-shaped layout
    imports cleanly from line one.
  - The generated README documents the `cp -r assets dist/assets` step
    -- *and*, as a companion fix independent of scaffolding (this is a
    real gap, not a template-only concern): `arklight build` itself
    should auto-copy a top-level `assets/` folder into `dist/assets`
    when one exists, so the 404-images gotcha stops being possible by
    default instead of merely being documented.
  - Fold in the other real bug Product-Showcase's `architecture.md`
    found: `arklight/__init__.py` is missing the second vocabulary
    addendum from its `from arklight import *` surface (`Picture`,
    `OrderedList`, `Dialog`, etc. importable only via
    `arklight.api`). This is a pre-existing correctness bug, not new
    scope -- worth fixing alongside scaffolding since a fresh
    `production`-template project would hit it immediately.
- No templating dependency -- an in-package dict of relative path ->
  file contents (f-strings), consistent with "no runtime dependencies
  beyond the build backend."

**Update -- both now implemented as v0.042, see the "v0.042" section
below for the final design (which differs slightly from what's
sketched here: this is left in place per this file's own convention of
correcting in place rather than deleting):** two CLI helpers oriented
at discoverability once the component vocabulary is ~80+ names deep (a
real problem `arklight new` alone doesn't solve -- scaffolding gets
someone started, it doesn't help them remember `Picture`'s required
props six months later):

- `arklight --help` -- standard CLI usage/help text (subcommands,
  flags, short description of each).
- `arklight --search <name>` -- looks up a component by name in
  `arklight.ir.schema.SCHEMA` (the single source of truth every stage
  already reads from) and prints its schema back: required props,
  whether it allows children, text-only-children rule, and (once
  v0.0035 lands) whether it's a `Bind`-able target. A read-only
  reflection tool over data that already exists -- no new schema
  format, no new source of truth, just a formatter over `SCHEMA`.

Both are additive CLI surface only; neither touches the compiler
pipeline, the IR, or any backend.

### v0.048: CSS media queries + `<head>` extension (Stage A IN PROGRESS)

(Renumbered from the original "v0.004" combined heading once the CLI
scaffolding piece of that heading shipped separately as v0.004a --
see `PROGRESS.md`/`CHANGELOG.md`. Design below is unchanged from when
it was first written.)

Implementation started ahead of v0.044 in the announced roadmap order
(README/ARCHITECTURE previously said v0.044 next) -- same
out-of-sequence precedent as v0.0438 being cross-referenced rather
than strictly ordered; see `PROGRESS.md` ("v0.048 -- Stage A") for the
narrative record of why. Landing as two independent stages, each its
own tagged sub-version, so "structured `<head>` extension" and
"`@media` responsive styling" can each be reviewed/tested/shipped on
their own rather than as one large patch:

- **Stage A -- structured `<head>` extension (`meta`/`links` on
  `Page(...)`).** IN PROGRESS.
- **Stage B -- `@media` responsive styling (`responsive_style` prop +
  `CSSBackend` compilation).** DONE -- see `PROGRESS.md` ("v0.048 --
  Stage B") for the implementation record. Landed independently of
  Stage A as planned; sequenced second in this document only to keep
  each patch reviewable in isolation, not because it depended on
  Stage A landing first.

- `Page(...)` gains optional, *structured* extension points --
  deliberately not a raw HTML-injection escape hatch, to avoid
  reopening the "no arbitrary strings" boundary the rest of the
  project holds: `meta: dict[str, str] | None` (name/content pairs)
  and `links: list[dict] | None` (for `<link rel="preconnect">`,
  webfonts, icons -- each dict is attribute name -> value, rendered as
  a `<link ...>` tag). `head_html`-as-raw-string is explicitly
  rejected for the same reason arbitrary `on_click` JS strings were
  rejected in v0.003.
- Responsive styling extends the existing `style={...}` convention
  instead of a new component type: an optional `responsive_style:
  dict[str, dict[str, str]]` prop, where each key is a raw media
  condition (e.g. `"(max-width: 600px)"`) and each value is a normal
  CSS-property dict. `CSSBackend` compiles each into a real `@media
  (...) { .arkgen-N { ... } }` rule, auto-generating a scoped class
  per node the same way today's inline `style=` handling already
  needs a per-node identity. This finally allows a real breakpoint
  ("hide entirely on mobile"), which `DESIGN-NOTES.md` has
  flagged since v0.003 as something the intrinsic-layout utilities
  cannot substitute for.
- Explicitly deferred, not silently dropped: `@keyframes` animations
  and `@font-face` custom fonts. Both are bigger design questions
  (asset handling for font files, keyframe-name collision rules) with
  no concrete ask yet -- noted here so they don't get assumed-in-scope
  later.

### v0.049: CSS selector algebra + at-rule vocabulary (IMPLEMENTED)

Closes the remaining structural gaps a user audit of the CSS backend
turned up against the ceiling described at the top of this file and in
v0.048's "explicitly deferred" note just above: pseudo-elements,
parameterized pseudo-classes (`:not()`, `:has()`, `:is()`, `:where()`,
`:nth-child()`), attribute selectors, combinators, grouped selectors,
bare tag-selector overrides, `@keyframes`, `@font-face`, `@container`,
`@supports`, and `@page`. `@import` (raised in the same audit as
"reachable indirectly via `Page(links=[...])`, but no direct
mechanism") is included too, for the case that indirection doesn't fit.

Every one of these lands the same way v0.048 Stage A/B and the two
stateful-JS vocabulary addenda above already do: **a closed grammar or
a closed registry, never a raw-CSS-string escape hatch.** That's worth
being explicit about, since "close the remaining CSS gaps" could
easily have meant "add an `Site.raw_css(text: str)` passthrough" --
the fastest way to get 100% parity, and exactly the kind of shortcut
this project has consistently declined elsewhere (`on_click`'s closed
behavior registry instead of `eval`; `meta`/`links` instead of
`head_html`; `ALLOWED_PSEUDO_CLASSES` instead of accepting any pseudo-
class string). Two new closed-vocabulary mechanisms do the actual work:

- **A real (if intentionally small) selector parser**
  (`arklight/backend/css/selectors.py`). `Site.style(name, rules)`
  stays exactly as it was -- one flat `.name { }` block, unchanged --
  because it's still the right tool for "give this class some rules."
  The new **`Site.style_selector(selector: str, rules: dict) -> None`**
  is for everything `style()` structurally can't express: combinators
  (`.a > .b`, `.a + .b`, `.a ~ .b`, `.a .b`), grouped selectors (`h1,
  h2, h3`), a bare tag override (`blockquote { ... }`, no
  `class_name=` needed on every node), attribute selectors
  (`[type="email"]`), pseudo-elements (`::before`, `::after`,
  `::placeholder`, `::selection`, `::marker`, `::first-line`,
  `::first-letter`), and parameterized pseudo-classes (`:not(.a)`,
  `:is(...)`, `:where(...)`, `:has(...)` -- including `:has()`'s
  CSS-spec-sanctioned relative form, `:has(> .icon)` -- and the
  `:nth-child()` family with real An+B micro-syntax validation, not
  just a regex ban-list). `selector` is parsed into a validated AST by
  `parse_selector_list`, which raises `CSSSelectorSyntaxError` (a
  `ValueError` subclass, same posture as `api.CSSSyntaxError`) for
  anything outside the grammar -- a bare tag must be a real tag
  ARKlight's HTML backend can emit (`KNOWN_HTML_TAGS`, kept in sync
  with `arklight.backend.html.render.TAG_MAP`'s values by hand, copied
  rather than imported to avoid a load-order cycle between the two
  backends), an attribute value must be quoted and free of injection
  characters, and a pseudo-class/pseudo-element name must be in one of
  the fixed sets. `render_selector_list` then turns that AST back into
  canonical CSS text, so the stylesheet only ever contains what was
  actually validated -- never the caller's original string verbatim.
  One deliberate, documented simplification: CSS's real `&` nesting
  syntax isn't emitted; instead, a `&`-prefixed key in `rules`
  (`"&:hover"`, `"& .child"`, `"& > .child"`, `"&.active"`,
  `"&[data-open]"`) is desugared at author time into its own
  fully-resolved selector, which keeps the generated CSS working in
  browsers that predate real nesting support, at the cost of only
  supporting one level of "parent" (a grouped base selector like `"h1,
  h2"` can't be nested against -- register each branch separately, the
  same "ambiguity forces a scope line" call `:has()`'s relative-form
  restriction to functional pseudo-classes makes on the parser side).
- **Five new closed-vocabulary `Site` methods for the at-rules
  `style()`/`style_selector()` can't reach**, all in `arklight/api.py`,
  all rendered by new pure functions in the new
  `arklight/backend/css/at_rules.py` (same "structured data in, CSS
  text out, no re-validation of its own" contract
  `custom_styles.py`'s `render_*` functions already keep):
  - **`Site.keyframes(name: str, frames: dict[str, dict[str, str]])`**
    -- a real `@keyframes name { ... }` block. `name` is a CSS
    custom-ident; each `frames` key is `"from"`/`"to"`/a percentage,
    validated against a fixed pattern, and stops are always re-sorted
    (from -> ascending % -> to) regardless of dict insertion order, so
    output is deterministic. `transition`/`animation` themselves
    already worked as plain `style=` values -- this only adds the
    missing "define what to animate *through*" half.
  - **`Site.font_face(family: str, src: str | list[dict], **descriptors)`**
    -- a real `@font-face { ... }` block, for a self-hosted webfont
    (an external one was already reachable indirectly via
    `Page(links=[{"rel": "stylesheet", "href": ...}])`, which still
    stays the better option for that case). `src` is a url string or a
    list of `{"url": ..., "format": ...}` dicts for a fallback chain;
    `format`, when given, must be one of `ALLOWED_FONT_FACE_FORMATS`
    (the real `format(...)` keywords browsers recognize). Extra
    keyword args become other descriptors (`font_weight=`,
    `font_display=`, ...), underscore-to-hyphen same as
    `style={...}`'s existing convention.
  - **`Site.container_query(condition: str, selector: str, rules: dict, *, name: str | None = None)`**
    -- a real `@container name? (condition) { selector { ... } }`
    block. Deliberately **not** flagged EXPERIMENTAL the way
    `site.media_query(...)` is: a container query is keyed to an
    ancestor's size, not the viewport, so it doesn't carry the same
    "assumes a phone-vs-desktop breakpoint intuition instead of
    intrinsic layout" caution that `media_query` does -- it's often
    used *alongside* intrinsic layout, not instead of it. The container
    context itself (`container-type`/`container-name`) needs no new
    mechanism -- it's just a `style={...}` prop on the ancestor, which
    was already unrestricted for property values.
  - **`Site.supports(condition: str, selector: str, rules: dict)`** --
    a real `@supports (condition) { selector { ... } }` feature-query
    block, previously not reachable at all. Like `media_query`'s
    condition, the feature-query text itself isn't parsed beyond
    "non-empty, no injection characters" -- the valid-syntax space is
    large, and a malformed condition just produces broken (not unsafe)
    generated CSS, the same failure mode a hand-written `@supports`
    would have.
  - **`Site.page_rule(rules: dict, *, pseudo: str | None = None)`** --
    a real `@page { ... }` / `@page :pseudo { ... }` print-layout
    rule. `pseudo` is one of `ALLOWED_PAGE_PSEUDOS` (`first`, `left`,
    `right`, `blank`) -- same fixed-set discipline as
    `ALLOWED_PSEUDO_CLASSES`.
  - **`Site.import_style(url: str)`** -- a real `@import url("...");`
    statement. Emitted first in the generated stylesheet, ahead of
    even `BASE_CSS_HEADER`, because the CSS spec requires `@import` to
    precede every other rule (aside from `@charset`, which ARKlight
    doesn't emit) -- see `CSSBackend.render`'s ordering comment.
    EXPERIMENTAL (see `docs/Foundational/EXPERIMENTAL-APIS.md`, `css-import`):
    unlike every other addition in this section, the imported file's
    contents can't be validated by ARKlight -- it's fetched and
    applied by the browser at request time -- so this is gated behind
    the same experimental-feature mechanism `media_query` uses, not a
    plain passthrough.

All seven additions are pure passthrough data on `WebsiteIR`
(`selector_rules`, `keyframes`, `font_faces`, `container_queries`,
`supports_rules`, `page_rules`, `style_imports`), forwarded unchanged
from `Site` through `arklight.compiler.pipeline` into
`build_website_ir` -- no change to `normalize.py`/`validate.py`'s
tree-walking logic, confirming (same as the stateful-JS addenda) that
this really was closed-vocabulary growth, not a structural rework of
the compiler pipeline. Cascade placement in `CSSBackend.render`: the
new selector/at-rule blocks are ordered *after* `custom_styles`/
`media_queries`/`responsive_rules`, on the reasoning that a structural
selector or at-rule is usually the more specific/newer thing targeting
an element another mechanism already touches, and should get the final
say.

**What's still explicitly out of scope, and why:**

- **`@container` queries against an *unnamed* nearest container with
  no `container-type` declared anywhere** aren't validated at the
  `Site.container_query(...)` call site -- like `@supports`'s feature
  condition, a missing `container-type` produces a query that silently
  never matches, not unsafe output; catching it would mean tracking
  which ancestor nodes declared a container context, which is
  tree-shape analysis this addendum's "grow the registry, don't touch
  the compiler" scope deliberately avoids.
- **`:nth-child(An+B of <selector>)`** (the CSS4 form that scopes the
  count to a sub-selector, not just every child) -- the plain An+B form
  covers the overwhelmingly common case; the `of <selector>` extension
  is a real but rare need, deferred rather than guessed at.
- **Multi-level `&` nesting beyond what a single `_resolve_nested_selector`
  pass already covers** (e.g. a `&`-nested key whose own value is
  *another* `&`-nested dict) *is* supported -- `_expand_style_selector_rules`
  recurses -- but each level still only resolves against a single base
  selector, so a nested branch under a grouped selector still isn't
  reachable in one call.

### Staging

Land as two tagged milestones, not one commit: **v0.0035** (state +
behavior/action registries) lands first and independently; **v0.048**
(scaffolding + responsive/head -- scaffolding itself already shipped
as v0.004a) does not depend on it and could technically land first if
that's preferred once implementation starts.

### v0.049: pseudo-class vocabulary addendum III (IMPLEMENTED)

Addendum-shaped, same sense as the two stateful-JS vocabulary addenda
above: no new mechanism, just growing an existing closed set. Every
*parameterless* pseudo-class -- `:focus-within`, `:target`, `:empty`,
`:required`, `:invalid`, `:in-range`, `:only-child`, and so on -- is a
single word with no `(...)` argument, the same shape `hover`/`focus`/
`disabled` already had in `ALLOWED_PSEUDO_CLASSES`. Adding one is a
one-line set extension, not a regex or pipeline change, so this pass
adds the rest of the commonly-used CSS UI/structural/logical
pseudo-classes that fit that shape and weren't already in the set:
`focus-within`, `link`, `target`, `enabled`, `indeterminate`,
`default`, `required`, `optional`, `valid`, `invalid`, `in-range`,
`out-of-range`, `read-only`, `read-write`, `placeholder-shown`,
`root`, `empty`, `only-child`, `first-of-type`, `last-of-type`,
`only-of-type` -- 20 more, alongside the 9 already there.

Both existing call sites read the same set unchanged, so no other code
moved: `site.style(...)`'s `:pseudo:property` shorthand (`arklight/api.py`)
and the general selector parser backing `Site.style_selector(...)`
(`arklight/backend/css/selectors.py`). Functional/parameterized
pseudo-classes (`:not()`, `:nth-child()`, ...) and pseudo-elements
(`::before`, ...) are unaffected -- they're validated by the separate
`SELECTOR_LIST_PSEUDO_CLASSES`/`NTH_PSEUDO_CLASSES`/`PSEUDO_ELEMENTS`
sets the v0.049 selector algebra work above already added, and stay
out of scope for this addendum on purpose: growing *those* means
deciding on a new argument grammar per pseudo-class, not just adding a
name to a flat set, so it's a different-shaped change than this one.

## Reactive-core vdom staging: Stage 1 of 8 (all 8 stages DONE, feeding v0.054)

A separate, narrower initiative from `v0.044` below, tracked with its
own "Stage N" numbering rather than a `v0.0XX` id because it isn't new
page-facing capability -- it's staged work on the *mechanism*
underneath the existing `State`/`Bind`/`Action.*` runtime, done ahead
of (and in support of) `v0.044`'s registries actually needing a real
diff/patch algorithm once list rendering and conditional show/hide
land. Each stage is independent and additive, same discipline as every
other section in this file.

**Stage 1 -- vdom core (IMPLEMENTED).** Vendored
[snabbdom](https://github.com/snabbdom/snabbdom) 3.6.4's bare core
(`init`, `h`, `vnode`, `htmlDomApi` -- none of its optional
`attributes`/`class`/`dataset`/`eventlisteners`/`props`/`style`
modules) into `arklight/backend/js/vdom.py`, MIT-attributed. The
state runtime's `renderBindings` pass, which previously did a raw
`el.textContent = ...` on every `store.subscribe` notification, now
constructs a text vnode via `snabbdom.h` and calls a vendored
`patch()` instead. No page-facing API changed -- `State`/`Bind`
behave identically from a site author's point of view -- and pages
that declare no `State(...)` still ship zero vdom code, same
only-ship-what's-used guarantee `v0.003`'s named-behavior runtime
established. This exists purely to give the stages below (and
`v0.044`'s eventual list-rendering/conditional-rendering registries) a
real diffing engine to build on instead of each hand-rolling one.

**Stage 2 -- reactive class binding (IMPLEMENTED).** The first of
`v0.044`'s seven planned sub-systems, pulled forward because it
directly exercises Stage 1's vdom-adjacent machinery rather than only
text-node patching. New API:

```python
State("active", False)
Container(class_name="card", bind_class=Bind.when("active", "is-active"))
```

`Bind.when(state_key, class_name)` produces a `ClassBindSpec` (mirrors
`ActionRef`'s shape), validated the same way `Bind`/`Action.*` already
are: the referenced state key must exist on that page, and
`class_name` must be non-empty. The HTML backend pre-fills the class
at build time from the state's initial value (same
progressive-enhancement guarantee `Bind`'s text gives), and emits
`data-ark-bind-class="<class>"` + `data-ark-bind-class-state="<key>"`
for the runtime to pick up.

On the JS side this deliberately does *not* go through the vendored
vdom `patch()`: the bare core carries none of snabbdom's optional
modules (no `classModule`), and folding the class into an element's
vdom *selector* would make `patch()` see a different vnode on every
toggle (`sameVnode` compares `sel`) and remount the element, silently
dropping any listener already wired to it (e.g. an `on_click=Action.*`
on that same element). Instead, `renderClassBindings` is a small,
separate, hand-written pass doing a direct `el.classList.toggle(...)`
-- correct, and honest about the vendored core's actual scope rather
than pretending a bare core can do everything a full framework can.

**Stage 3 -- event modifiers (IMPLEMENTED).** New builder methods on
`ActionRef`:

```python
Action.set("saved", True).debounce(300)
Action.remove("items", 0).with_modifiers("prevent", "stop", "once")
```

`.with_modifiers(*names)` attaches bare boolean tokens
(`prevent`/`stop`/`once`); `.debounce(ms)`/`.throttle(ms)` attach a
param-carrying token (`"debounce:300"`/`"throttle:300"`). All tokens
are drawn from a new closed `MODIFIER_REGISTRY`
(`arklight/ir/schema.py`) -- same registry discipline
`ACTION_REGISTRY`/`BEHAVIOR_REGISTRY` already established, so this
stays "grow as data," not a compiler rewrite. Validation
(`arklight/ir/validate.py`) rejects unknown modifier names and
enforces that `debounce`/`throttle` carry a positive integer value
while `prevent`/`stop`/`once` don't take one.

The HTML backend renders the full set as a single
`data-ark-modifiers="prevent,debounce:300"` attribute, omitted
entirely for an `ActionRef` with no modifiers attached (same
only-ship-what's-used discipline as everywhere else in this file).
The JS runtime adds one small wrapper, `arkApplyModifiers`, that
reads that attribute once per element and wraps the action dispatcher
with `stop`/`once` short-circuiting and debounce/throttle timing,
instead of duplicating that logic into every action fragment. `prevent`
is honored by construction -- the existing click listener already
calls `event.preventDefault()` unconditionally -- so
`.with_modifiers("prevent")` mostly documents intent rather than
changing runtime behavior. Named behaviors (`on_click="toggle"`, etc.)
have no modifier-attaching API yet; deliberately out of scope here,
since this stage only touches `ActionRef`-based `on_click`.

Deliberately does *not* route through Stage 1's vendored vdom
`patch()`: modifiers are a dispatch-timing concern on the listener
itself, not a DOM-diffing concern, so there's nothing here for the
vdom core to do. 17 tests (`tests/test_event_modifiers.py`); no
change to `State`/`Bind`/existing `Action.*` behavior.

Computed/derived state, two-way input binding, watch effects,
conditional show/hide, and per-item list rendering remain -- same
designs already written up in `v0.044` below; landing them as Stage 4
through 7 here means they get built directly against Stage 1's vdom
rather than the old textContent pass. **All four have since shipped**
(Stage 4: `Computed`/`Derive.*`; Stage 5: `Watch(...)`; Stage 6:
`bind_value=Bind.model(...)`; Stage 7: `Repeat`/`Show`) -- see
`PROGRESS.md`'s Snapshot table for the per-stage record.

**Stage 8 -- `State` persistence to browser storage (DONE, shipped as
`State(..., persist=True)`).**
Opt-in `localStorage` persistence for individual state keys --
`State("count", 0, persist=True)` -- so a value survives a page
reload. Sketched here as a design, and the shipped implementation
(`arklight/backend/js/runtime/state.py`'s `initState()`) matches the
sketch closely: it reads a
`localStorage["ark:<page-path>:<key>"]` value (if present and
JSON-parseable) as an override on top of the server-rendered initial
value, and `store.subscribe` gains one more fixed subscriber that
writes persisted keys back out on every change, wrapped in its own
`try/catch` (private-browsing/quota errors degrade to "state just
doesn't persist," never a hard failure) -- same defensive discipline
`arkNotify` already applies elsewhere in this runtime.

## v0.0438: Android backend -- androidx.webkit.WebViewAssetLoader packaging (renumbered v0.080, IN PROGRESS -- Stages 0-4 DONE)

Internal design doc only -- deliberately not summarized in `README.md`
until (if) implementation actually lands, same "design complete,
implementation not started" discipline every other PLANNING section
in this file follows when it's written. Status has moved on since
this section was written: the design below is complete and Stages 0-4
of the staged implementation ladder
(`docs/Backends/ANDROID-BACKEND-IMPLEMENTATION.md`) have shipped --
see `PROGRESS.md`'s Snapshot table (`v0.080`) for the current
per-stage record; Stages 5-7 (the local-toolchain counterparts to the
CI-only stages below) remain open. Placed here, right after Stage 8 above rather
than near `v0.044`, because the real dependency this milestone has is
on Stage 8's persistence work, not on anything in `v0.044` proper --
see "Why this sits after Stage 8, not after v0.044" below. Per the
current roadmap table (`docs/Foundational/ARCHITECTURE.md`), this milestone is
`v0.080`; the Desktop backend is `v0.100`. The two swapped order
because of the head start described under "Updated direction" just below.

### Updated direction: promote the existing Viewer repo, don't start from zero

An external, standalone project already exists --
`ARKlight-Viewer-for-Android-Devices` -- and it is much closer to this
milestone's end state than the "generate everything from a template"
plan below originally assumed. It is already an Android `.ark`-bundle
viewer built on AndroidX `WebView`, works offline, handles multi-page
bundles, and already separates the bundle/sealing concerns into their
own files (`ArkBundle.kt`, `ArkSeal.kt`) rather than mixing them into
the activity. It is Apache-2.0 licensed, which gives a clean basis for
folding its code into ARKlight proper (subject to preserving the
required license/notice text) rather than treating it as a separate
product to keep in sync by hand.

The plan this section now describes is **evolve that repo into the
Android backend's runtime**, not write a second Android project from
scratch:

```text
ARKlight Android Runtime
│
├── Viewer mode                    (what the repo already does today)
│   ├── bundle picker
│   ├── navigation UI
│   ├── open arbitrary .ark files
│   └── debugging/exploration
│
└── Application mode               (what this milestone adds)
    ├── one fixed compiled bundle, baked in at build time
    ├── no viewer chrome (no bundle picker, no nav UI)
    ├── WebView fills the window
    └── app-level metadata (icon, splash, name, package ID, ...)
```

Both modes share the same underlying runtime (asset loading, bundle
unpacking, seal verification, `WebView` configuration). "Viewer mode"
stays a genuinely useful standalone app for opening any `.ark` file on
a device -- it's what ships today. "Application mode" is the new,
thin, single-purpose shell that `arklight android build` generates:
same runtime, but the bundle is fixed at build time and every piece of
UI that exists only because "this used to be a viewer" is stripped
out. The rule of thumb carried over from this decision: if a visible
element exists solely because the app used to be a browser for
arbitrary bundles, it doesn't belong in application mode; if Android
itself requires or benefits from it (icons, splash, status-bar
handling), it stays in the runtime both modes share.

This also reframes what the *compiler* needs to hand the Android
backend. Rather than the backend needing to render Android UI itself,
its job narrows to: take an `arklight build` output directory (or a
packed `.ark`), drop it into the runtime's `assets/` folder as either
a `site.ark` or an unpacked `index.html` + `pages/` + `assets/` tree,
and configure the thin native shell (manifest, icon, splash, package
ID) around it. The heavy lifting -- unpacking, seal verification,
serving assets under a real origin -- is exactly what the promoted
Viewer runtime already does.

### App identity metadata this milestone now needs to accept

Once the output is a single-purpose app rather than a generic viewer,
it needs application-level metadata the Viewer never had to ask for.
Rather than inventing a new config file for this, it belongs in the
`CONFIG` dict `arklight.config.py` (`arklight.config`) already loads
from next to the site's entry file -- the same mechanism
`live_streaming` already uses for its `host`/`port`/`poll_interval`
settings, kept out of the Python `Site(...)` call since none of this
is application logic either:

    # arklight.config.py
    CONFIG = {
        "android": {
            "app_name": "ARKfolio",
            "package_id": "com.example.arkfolio",
            "version_name": "1.0.0",
            "version_code": 1,
            "icon": "assets/icon.png",
            "splash": "assets/splash.png",
            "orientation": "portrait",
            "edge_to_edge": False,
            "allow_navigation": [],
        },
    }

This milestone adds `"android"` to `arklight.config._KNOWN_SECTIONS`
and reads it the same way `arklight.cli.live_streaming` reads
`"live_streaming"` -- via `arklight.config.section(config, "android",
defaults)`, so every key above has a built-in default and a project
with no `arklight.config.py` at all (or one that doesn't set an
`"android"` section) still gets a buildable, if generically named and
iconed, app. Concretely, the metadata this section owns:

- App name, package/application ID, version name/code.
- Icon -- adaptive icon (foreground/background layers), not a single
  flat PNG, plus an optional monochrome variant for themed launchers.
- Splash screen (image only -- see "explicitly out of scope" below).
- Orientation and edge-to-edge vs. conventional system-bar handling,
  both configurable per app rather than hard-coded one way, since the
  right choice genuinely differs between something like a portfolio
  site and a utility app.
- `allow_navigation` (added `0.06507`): external `https` hosts a link
  may load *inside* the app. Every other external link opens in the
  device's browser. A bare hostname or `*.`-prefixed subdomain pattern;
  a non-empty list is also what adds the `INTERNET` permission, which an
  app without it never requests.

This also gives the eventual Desktop backend (`v0.100`) a precedent to
follow rather than a second config surface to invent: a `"desktop"`
section in the same `CONFIG` dict, read the same way, for whatever
app-identity metadata that backend turns out to need (window
title/size, icon, ...) -- one config file per project, one section per
backend, not a config file per platform.

### Explicitly out of scope, including one thing ruled out on purpose

Everything the original "explicitly out of scope" list below already
excludes still applies. One more is added by this update: **splash-
screen audio.** A splash *screen* is a reasonable, common ask; a
splash screen that plays sound is not something this backend should
default to, since it ties app startup to audio-permission/lifecycle
concerns most sites have no reason to need. If a specific app wants
startup audio, that's an application-level feature the site author
wires up themselves, not a platform default this backend ships.

Also explicitly deferred, not ruled out -- a generalized, capability-
based JS-to-native bridge (`ark.fs`, `ark.db`, `ark.clipboard`,
`ark.notify`, ...) that would let the *same* ARKlight JS-facing API
be backed differently per platform (IndexedDB/OPFS on web, Android
storage/SQLite here, native OS APIs on desktop), with a site
declaring only the capabilities it actually needs so the shipped
runtime doesn't carry unused native surface. That is a substantially
larger design (security review, a versioned platform ABI, an
implementation per backend) with no concrete forcing use case yet --
worth a future PLANNING section of its own once the Desktop backend
gives a second real data point for what such a bridge would need to
support, not something to speculatively scope into this milestone.

*Update:* the `ark.db` slice of that idea now exists as
`PlatformAPI.db` (IndexedDB on Web, SQLite on Android behind one
origin-restricted `WebMessageListener`; see
`docs/Foundational/PLATFORM-APIS.md`). The rest of the bridge --
`ark.fs`, `ark.clipboard`, `ark.notify` on Android, anything on
Desktop -- stays deferred.

### What this is, in one line

A new `arklight android` CLI backend that packages an existing
`arklight build` output directory into a minimal native Android
project shell (Kotlin + Gradle, evolved from the existing Viewer
runtime described above), so the same static site that already runs
standalone in a browser or as a `.ark` polyglot can also be built into
an installable, Play-Store-shippable APK -- without ARKlight ever
executing JavaScript, running a JVM, or becoming a general-purpose
native-app framework.

### Why this needs to exist at all: the `file://` problem

`arklight build` output is plain static files. The obvious "just wrap
it in a WebView" approach -- point a `WebView` at
`file:///android_asset/index.html` -- works for a trivial single-page
site, but breaks down for exactly the features ARKlight's JS runtime
already has or is building toward:

- `file://` pages get a **null or opaque origin** in most WebView
  implementations. `fetch()`/XHR to relative paths, and some storage
  APIs, behave inconsistently or are blocked outright against opaque
  origins -- this is a real platform restriction, not an ARKlight
  bug.
- Stage 8 above (`State(..., persist=True)` -> `localStorage`) needs
  a **stable, real origin** to be reliable: `localStorage` under a
  null/opaque origin is unreliable to nonexistent depending on
  WebView version, and any origin computed per-load rather than
  per-app defeats the entire point of "survives a reload."

`androidx.webkit`'s `WebViewAssetLoader` (a Jetpack/AndroidX
component, not a solo-maintainer convenience wrapper) exists
specifically to solve this: it intercepts a `WebViewClient`'s resource
requests and serves an app's local `assets/` folder under a real,
stable `https` origin (conventionally
`https://appassets.androidx.domain/...`) instead of `file://` --
without a server, a socket, or network access at runtime. That real
origin is what makes Stage 8's persistence, and any future
`fetch()`-based feature, actually reliable inside a packaged app,
which is why this section is cross-referenced from Stage 8 rather
than from `v0.044`.

### Why `WebViewAssetLoader` specifically, not a random GitHub WebView wrapper

The maintenance-risk axis that matters here is **who maintains the
dependency**, not "Kotlin vs. Java" or "which wrapper has more
stars." `WebViewAssetLoader` ships as part of AndroidX/Jetpack --
Google's own release train, the same one every other `androidx.*`
artifact ARKlight would otherwise have zero relationship to rides on
-- rather than a single maintainer's personal repository. Depending
on it is depending on Google's AndroidX support commitment, not on
one person's continued interest in their own side project. This is
the deciding factor; it would be the wrong choice on solo-maintainer
grounds even if it were the more feature-rich or more popular option,
and it would still be the right choice even if a solo-maintainer
alternative were technically nicer.

### The toolchain is unavoidable -- corrected from an earlier, too-optimistic take

An earlier pass at this design assumed a "templating-only, zero
build-step" version could ship without asking the user to install
anything. That was wrong, and it's worth being explicit about why, so
nobody re-proposes it later: `WebViewAssetLoader` is not a `.js` file
that a WebView can load the way a browser loads a script tag -- it is
a compiled Kotlin/Java class that only exists as bytecode inside a
built APK. There is no "skip Gradle" version of this feature. Getting
`WebViewAssetLoader` into a running app unavoidably requires:

1. A `build.gradle` declaring `implementation
   "androidx.webkit:webkit:1.16.0"`, resolved from Google's Maven
   repository.
2. The Android Gradle Plugin + Android SDK (`compileSdk`/`targetSdk`,
   platform-tools) to compile Kotlin/Java that imports
   `androidx.webkit.WebViewAssetLoader` down to dex bytecode.
3. A JDK, for Gradle/AGP/`kotlinc` themselves to run at all.
4. Network access on first build, since Gradle/AGP/AndroidX artifacts
   are fetched from Maven, not vendored into ARKlight.

**What genuinely stays zero-dependency:** *generating* the Android
project's source files (Kotlin, `build.gradle`, `AndroidManifest.xml`)
from ARKlight's existing IR/build output is pure templating --
identical in kind to how `arklight new`'s scaffold templates or the
HTML/CSS/JS backends already work, no new runtime dependency on
ARKlight's own side. What is **not** zero-dependency, no matter how
minimally this feature is scoped, is turning those generated files
into anything runnable -- that step always needs JDK + Android SDK +
Gradle installed on the user's machine. Templating the source is
genuinely free; building it never can be. This is the corrected
framing this section replaces the earlier one with.

### Why `subprocess`, and why not PyJNIus/JPype/Jython

Given the toolchain above is unavoidable, the tempting-sounding next
question is "does ARKlight need a Python-to-JVM bridge to drive it?"
No -- and it's worth ruling the alternatives out explicitly, because
they solve a different problem than the one ARKlight actually has:

- **PyJNIus** and **JPype** are JNI bridges: they let Python code call
  into Java *classes* and *objects* directly, in-process, via the
  Java Native Interface. That's the right tool if ARKlight needed to,
  say, invoke a JVM API and get a live Java object back. It does not
  need that here.
- **Jython** is a separate, alternative *implementation* of the
  Python language itself, written in and running on the JVM -- not a
  feature or mode of CPython. Depending on it would mean ARKlight's
  own interpreter story forks depending on this one feature, which is
  a far larger commitment than this milestone calls for.

What `arklight android build` actually needs to do is **shell out to
an already-built external tool and check whether it succeeded** --
run `./gradlew assembleDebug` (the wrapper script the generated
project itself carries, per Gradle convention, so no Gradle install
is assumed beyond the JDK), wait for it to exit, and read its
exit code / stdout-stderr. That is precisely what the stdlib
`subprocess` module is for, and it is the *only* tool actually needed
here -- no JNI bridge, no alternate interpreter, no new third-party
dependency of any kind on ARKlight's own side. This keeps the same
"stdlib only, no new dependency" discipline the ARK Bundle sealing
code (`hmac`/`hashlib`/`secrets`) already established for a different
feature.

### Graceful failure when no JDK is present

Running `./gradlew` via `subprocess` on a machine with no JDK
installed does not raise a Java-flavored error -- it raises Python's
own `FileNotFoundError` (or platform-equivalent `OSError`), because
the OS itself cannot locate an executable for the wrapper script's
shebang/launcher to hand off to. Left uncaught, that surfaces as a
raw Python traceback, which is exactly the failure mode `main()`'s
v0.041 catch-all was built to eliminate for every other subcommand.
`arklight android build` should catch this specifically (not just
fall through to the generic catch-all) and print a clear, actionable
message -- "no Java installation found; `arklight android` needs a
JDK to build the generated project -- see
https://adoptium.net/ (or your OS package manager) to install one" --
then exit `1`, the same "clear message over raw traceback" contract
every other command in this CLI already honors.

### A staged CLI ladder, not one all-or-nothing command

Rather than ARKlight deciding how far a user has to go, `arklight
android` is proposed as a small ladder of increasingly toolchain-
dependent subcommands, so someone who only wants the generated
project (to open in Android Studio themselves, or commit to their own
CI) never needs a JDK on *this* machine at all, while someone who
wants a device-ready build in one command can ask for that instead:

1. **`arklight android scaffold <build-dir> -o <project-dir>`** --
   templating only, no toolchain required. Generates the Kotlin/
   Gradle/manifest project shell, wires a `MainActivity` that
   registers a `WebViewAssetLoader` pointed at the build output copied
   into `app/src/main/assets/`, and stops there. This is the
   genuinely zero-dependency stage described above.
2. **CI build verification, no local toolchain at all** -- stage 1's
   scaffold also writes a GitHub Actions workflow
   (`.github/workflows/android-build.yml`) into the generated project,
   which builds a debug APK on GitHub-hosted runners (JDK + Android
   SDK already provisioned there) on every push/PR. This is the
   "someone who only wants the generated project ... to commit to
   their own CI" case named above, just delivered as a ready-made
   workflow file instead of left for that person to write themselves.
   Genuinely zero-dependency on the user's own machine, same as
   stage 1.
3. **Install + launch smoke test, no local toolchain at all** -- the
   same workflow file stage 2 added runs a second job that downloads
   that APK, boots a throwaway emulator on the runner itself, installs
   and launches the app, and fails if the process isn't still alive a
   few seconds later. Depends on stage 2's APK, not a locally-built
   one -- same "runs entirely on GitHub's runner" property stage 2
   has.
4. **Release build, no local toolchain at all** -- the same workflow
   file's third job builds a release APK via `gradle assembleRelease`,
   independently of the other two jobs. Signing is opt-in via GitHub
   Actions secrets (a base64-encoded keystore plus its passwords/
   alias); if they're not configured, the job still succeeds and
   uploads an unsigned release APK. Genuinely zero-dependency on the
   user's own machine, same as stages 2 and 3.
5. **`arklight android build <build-dir> -o <project-dir>`** -- runs
   stage 1, then shells out to the generated project's Gradle
   *locally* via `subprocess`, per the JDK-detection handling above.
   Produces a debug APK. First run needs JDK + Android SDK + network
   (for Gradle/AGP/AndroidX resolution) -- on the *user's own*
   machine this time, unlike stage 2; nothing about ARKlight's own
   install grows to support this -- the toolchain lives entirely in
   the generated project, same way a `node_modules` folder would live
   in a project ARKlight itself has nothing to do with. The local
   counterpart to stage 2.
6. **`arklight android build --install <build-dir>`** -- stage 5,
   then `adb install` onto a connected device/emulator if `adb` is
   found on `PATH` (same graceful-`FileNotFoundError` handling if
   not). The local counterpart to stage 3.
7. **`arklight android build --release`** -- stage 5 targeting
   `assembleRelease` instead of `assembleDebug`; signing
   configuration (keystore path/passwords) is the user's own concern,
   passed through to Gradle rather than ARKlight inventing its own
   credential-handling story -- explicitly out of scope for this
   milestone to manage on the user's behalf. The local counterpart to
   stage 4.

Stages 2-4 (CI-only, no local toolchain) and stages 5-7 (their local-
machine counterparts) were originally proposed as three `a`/`b` pairs
sharing one number each (`2a`/`2b`, `3a`/`3b`, `4a`/`4b`) since each
pair does the equivalent thing on two different machines. That
numbering is retired now that all three CI halves have shipped well
ahead of their local counterparts -- see
`docs/Backends/ANDROID-BACKEND-IMPLEMENTATION.md`'s "Numbering" note
for the full reasoning; this list uses the same plain 0-7 numbering
that doc's table does.

Each rung is additive and independently useful, mirroring the
`.ark` bundle's own "`--plain` vs. sealed" and "`arklight pack` runs
after `build`, never touching the compiler internals" precedents:
`arklight.packer` reads already-built output and never imports the
parser/ir/backend internals; `arklight android` would follow the same
shape, reading an existing `build-dir` and never touching the
HTML/CSS/JS backends it's packaging.

### Why this sits after Stage 8, not after `v0.044`

An earlier pass at this cross-reference guessed the relevant
intersection was `v0.044`'s Stage 3 (event modifiers) or general JS
capability growth. Tracing it through the actual stage list above,
that's not right: none of `v0.044`'s planned sub-systems (computed
state, two-way binding, list rendering, etc.) care what origin a page
is served from -- they operate purely on the in-memory `store` and
the DOM already in front of them. The one and only place origin
*does* matter is Stage 8, because `localStorage` is scoped per-origin
by the browser/WebView itself. That is the actual, narrow reason this
milestone is worth doing *before or alongside* Stage 8 rather than
after `v0.044` generally: shipping Stage 8 against a `file://`-served
page would give persistence that's unreliable in exactly the
environment (a packaged native app) where "survives a reload" matters
most to a user. Everything else in this file's roadmap is indifferent
to which of `file://` / `https://appassets.androidx.domain` /
plain browser HTTP a page is served from.

### Explicitly out of scope for this milestone

- **iOS.** `WKWebView` has its own analogous mechanism
  (`WKURLSchemeHandler`) but a different toolchain (Xcode, Swift,
  Apple's provisioning/signing model) and a different enough set of
  gotchas that it deserves its own PLANNING section rather than being
  folded into this one as "and also iOS."
- **Push/deep-link/native-plugin bridging of any kind.** This
  milestone's `MainActivity` hosts a `WebView` and nothing else -- no
  Capacitor-style native-plugin bridge, no JS-to-native message
  channel beyond what's needed to serve assets. A generalized native-
  bridge layer is a substantially larger surface (security review,
  plugin API design, ongoing maintenance of the bridge itself) with
  no concrete forcing use case identified yet; noted here as a
  candidate for a future, separate design rather than speculatively
  scoped now.
- **Play Store signing/publishing automation.** Stages 4 and 7 above
  pass signing config through to Gradle (as GitHub Actions secrets and
  local env vars respectively); neither manages keystores, Play
  Console API integration, or release-track promotion on the user's
  behalf.
- **Any change to the HTML/CSS/JS backends themselves.** This is a
  packaging backend, not a template/codegen backend -- it consumes an
  existing `build-dir`
  as opaque input, same as `arklight.packer` already does for `.ark`
  bundles.

### Staging

Land as five independently-shippable sub-stages, each individually
useful on its own and gated behind the maintainer choosing to proceed
past design -- consistent with every other PLANNING section in this
file, nothing here is scheduled to a version number yet:

0. **Promote the Viewer repo into `arklight`'s Android runtime.**
   Split the existing `ARKlight-Viewer-for-Android-Devices` code into
   a shared runtime (bundle/seal handling, `WebView` + asset-loader
   configuration) and a thin Viewer-mode shell that keeps today's
   bundle-picker/navigation UI on top of it. This is the prerequisite
   the four CLI stages below build on -- it's what turns "an
   independent Android app that happens to read `.ark` files" into
   "the Android backend's runtime, with a Viewer-mode app as one
   consumer of it."
1. **`arklight android scaffold`** -- templating only, no toolchain
   required, per the CLI ladder above.
2. **`arklight android build`** -- adds the Gradle build step.
3. **`arklight android build --install`** -- adds `adb install`.
4. **`arklight android build --release`** -- adds release signing
   pass-through.

Tracked with status/dependencies per stage in
`docs/Backends/ANDROID-BACKEND-IMPLEMENTATION.md`, the same
routing-table role `REFACTOR-INDEX.md` plays for the HTML/HTMX/JS
refactor track -- that file also gives Stage 0 a file-by-file
breakdown of what in `ARKlight-Viewer-for-Android-Devices` (linked
there) carries over unchanged vs. needs splitting.

## v0.044: JS backend capability expansion -- reactive core parity with Vue 3 (renumbered v0.054, DONE)

Requested directly by the maintainer: "add all kinds [of] cool JS
ability to the pkg... more capable of handling so much more
reactivity... to match Vue 3's breadth." This section is the design
doc for that, written before any of it is built, same discipline as
every other PLANNING section in this file when it was written. Status
has moved on since: design complete, and every capability below has
now shipped, renumbered to `v0.054` (the renumbering is recorded in
`CHANGELOG.md`) -- via the `vdom-1`
through `vdom-8` staging ladder described above. See `PROGRESS.md`'s
Snapshot table for the per-stage implementation record.

This section assumes the reader has `v0.0035`'s section above in
mind: `State`/`Bind`/`Action.*`, the `BEHAVIOR_REGISTRY`/
`ACTION_REGISTRY` pattern, and the closed-vocabulary-over-arbitrary-JS
constraint. v0.044 is a direct continuation, not a new foundation --
it grows the same registries-as-data discipline into the specific
gaps that section's own "deliberately left for a future version"
notes already named (derived/computed state, `set_from_input`,
debounced actions, per-item list rendering).

### The one constraint that shapes everything else

**Anything CSS or HTML can already do doesn't belong here.** Per the
maintainer's own framing: CSS has its dedicated pipeline
(`arklight/backend/css/`), HTML has its dedicated pipeline
(`arklight/backend/html/` + `arklight.ir.schema.SCHEMA`), and JS's job
is reactivity -- *whether* and *what* changes, never *how it looks*.
Concretely:

- Conditional rendering decides *if* an element is shown. It does not
  define a fade/slide/animation for the transition -- that's a
  `Site.style`/CSS-class concern, unaffected by this milestone.
- Reactive class binding toggles an *existing* class the CSS backend
  (or `v0.042`'s `Site.style`) already defines. It does not define
  new classes or rules -- that would be reopening the CSS pipeline
  from the JS side, which is exactly the layering violation the
  maintainer flagged.
- List rendering decides *how many* copies of a template render and
  with *what bound values*. The template's own tags/props are
  ordinary `SCHEMA` components already validated by the existing
  HTML/CSS pipelines -- v0.044 doesn't add new component types.

### Why "Vue 3 parity" needs a different mechanism than Vue 3 uses

Vue 3's breadth comes from a real **expression evaluator**: template
directives (`v-if="user.age > 18 && user.active"`) compile down to
arbitrary JavaScript expressions embedded in generated render
functions. ARKlight's non-negotiable constraint -- no arbitrary
JS/Python string is ever handed to the browser to execute, no `eval`,
no `new Function` -- rules that mechanism out categorically, not as a
matter of degree. This isn't a gap to design around quietly; it's the
one part of "Vue 3 parity" this project cannot and should not chase,
and it needs to be said plainly rather than discovered later as a
disappointing surprise.

**What's achievable instead: breadth of closed, named primitives
covering the common cases**, the same trade Vue *itself* made at a
different layer -- Vue's own `<script setup>` macros
(`defineProps`, `defineEmits`) are themselves a closed, compiler-
recognized vocabulary, not "any JS goes." ARKlight pushes that same
idea one level further down, into the expression position itself:
where Vue writes `v-if="count > 5"`, ARKlight writes
`Show(Predicate.gt("count", 5))` -- a real Python call the Validation
stage can check against a registry at compile time, not a string
parsed at runtime. The result covers the large majority of realistic
template-expression usage (comparisons, membership, simple arithmetic
combinations, string formatting) without ever parsing or executing a
user-supplied expression. What it *cannot* cover -- an arbitrary,
unanticipated expression shape -- stays uncovered on purpose. That's
a real, permanent ceiling, not a temporary one this project intends
to close later by finally adding an evaluator.

### Seven additive sub-systems

Each follows the exact shape `v0.0035`'s `BehaviorSpec`/`ActionSpec`
established: a new `*Spec` dataclass, a new `*_REGISTRY` dict in
`arklight/ir/schema.py`, small per-entry JS fragments in a new
`arklight/backend/js/<kind>/` directory, and new `arklight.api`
surface that produces structured data (never a string of code).
Nothing here changes `normalize.py`/`validate.py`/`build.py`'s
*shape* -- it's the same registries growing as data, applied to six
new kinds of registry instead of just behaviors/actions.

**1. Computed/derived state** (closes the "derived/computed state"
gap named in both `v0.0035` addenda). New API:

```python
State("price", 9.99)
State("qty", 3)
Computed("total", deps=("price", "qty"), derive=Derive.multiply("price", "qty"))
Text(Bind("total"))
```

`DerivationSpec`/`DERIVATION_REGISTRY` (mirrors `ActionSpec`/
`ACTION_REGISTRY`): `Derive.sum(*names)`, `Derive.multiply(*names)`,
`Derive.join(*names, sep=" ")`, `Derive.count(name)` (list length),
`Derive.format(template, **names)` (fixed `{name}`-style substitution
over named state values only -- not a general string-eval, just
`str.format` over a closed mapping), `Derive.compare(a, b, op)` where
`op` is itself a closed choice (`"eq"`/`"gt"`/`"lt"`/...), never a
raw operator string executed as code. `IRPage` gains a `computed:
dict[str, ComputedSpec]` field alongside today's `state`. Validation
checks every `deps` name resolves to a real `State`/other `Computed`
on the same page (catching typos/forward-reference mistakes at build
time, same guarantee `Bind` validation already gives).

**2. Watch effects** (the reactive-effect / `watch()` equivalent).
New API:

```python
State("celsius", 0)
State("fahrenheit", 32)
Watch("celsius", then=Action.set("fahrenheit", Derive.format("...")))  # illustrative
```

More realistically, `Watch` is most useful paired with `Computed`
covering the "derive a value" half and `Watch` covering the "when X
changes, also do Y" side-effect half -- e.g. clamping a value back
into range, or dispatching a `dismiss`/`toggle` *behavior* (not just
an action) in response to a state change rather than only a click.
Declared as a `watch: list[WatchSpec]` on `IRPage`; the runtime's
existing `store.subscribe` mechanism (already used by
`renderBindings`) gains one more kind of subscriber. No new dispatch
mechanism -- watch effects reuse the exact same `ACTION_REGISTRY`
dispatcher `on_click=Action.*` already uses, just invoked from a
state-change subscription instead of a click listener.

**3. Two-way input binding** (the `v-model` equivalent; closes
`set_from_input`, named in the `v0.0035` addendum I "left for a
future version" list). New API:

```python
State("email", "")
Input(type="email", bind_value="email", bind_as="string")
```

Compiles to `data-ark-model="email"` (+ `data-ark-model-as` for the
closed coercion vocabulary: `"string"`/`"number"`/`"bool"`). The
runtime wires one `input`/`change` listener per bound element calling
`store.set(key, coerce(el.value))` -- the *coercion* function is
fixed vocabulary (four cases: string passthrough, `Number(...)`,
checkbox-checked boolean, nothing else), not user-suppliable code.

**4. Per-item list rendering** (the `v-for` equivalent -- the single
biggest lift here, and explicitly flagged as such back in the
`v0.0035` addendum II section: "the real remaining gap for a
production todo-list/tag-editor style UI... a materially different
feature"). New API:

```python
State("items", ["milk", "eggs"])

def row(item, index):
    return Item(
        Bind.item(),
        Button("Remove", on_click=Action.remove("items", Bind.index())),
    )

List(Repeat("items", template=row))
```

- `Repeat(state_name, template)` is a new `ARKNode`/IR concept (not a
  new HTML component -- `Repeat` never renders a tag itself, it
  wraps whatever `template(item, index)` returns, which must already
  be valid, schema-checked children of its parent the same as any
  other list of children today).
- Compiles to a `<template data-ark-repeat="items">...</template>`
  block (the real HTML `<template>` element -- inert, never rendered
  directly, exactly what it's for) wrapping one instance of the
  compiled template markup, with `Bind.item()`/`Bind.index()`
  positions marked as substitution points.
- One new, fixed, general runtime function -- `renderRepeats(store)`
  -- clones the `<template>` content once per array element on every
  relevant `store.set`, substituting the marked positions. This is
  one function shipped once, not per-list generated code: the
  "generality" lives in walking the DOM template + substitution
  markers, the same way `renderBindings` already generalizes over
  every `data-ark-bind` element today rather than having one
  hand-written function per bound key.
- `Action.remove(name, index)` already exists (`v0.0035` addendum
  II); `Bind.index()` inside a `Repeat` template is what makes
  "remove *this* item" wireable without new action vocabulary.

**5. Conditional show/hide** (the `v-show`/`v-if` equivalent). New
API:

```python
State("is_open", False)
Show(Predicate.truthy("is_open"), Container(Text("Details...")))
```

`PredicateSpec`/`PREDICATE_REGISTRY`: `Predicate.truthy(name)`,
`Predicate.equals(name, value)`, `Predicate.gt(name, value)`,
`Predicate.lt(name, value)`, `Predicate.in_list(name, values)`.
Compiles to `data-ark-show-if="<predicate-id>"` on the wrapped
element; the runtime evaluates the fixed predicate function against
current state on every relevant change and toggles the standard HTML
`hidden` attribute -- `v-show` semantics (stays in the DOM, display
toggled) rather than `v-if` (added/removed from the DOM). True
`v-if`-style removal is a plausible later addition on the same
predicate mechanism, deliberately not bundled in here to keep this
sub-system's first version to "toggle visibility," matching how
`v0.0035`'s `toggle` behavior already only toggles a class rather
than removing elements.

**6. Event modifiers** (`.prevent`/`.stop`/`.once`/debounce/throttle
-- named in `v0.0035` addendum I's "left for a future version" list
as "a timing concern orthogonal to what an action does, better solved
once as a wrapper than duplicated per action"). New API:

```python
Button("Save", on_click=Action.set("saved", True).debounce(300))
Link("Delete", href="#", on_click=Action.remove("items", 0).with_modifiers("prevent", "once"))
```

`ModifierSpec`/`MODIFIER_REGISTRY`: `prevent`, `stop`, `once`,
`debounce:<ms>`, `throttle:<ms>`. Implemented as one small wrapper
function in the dispatcher (`arklight/backend/js/render.py`'s
`wireActions`/`wireBehaviors`) that wraps the existing
click-handler-building logic, checked once per element from a new
`data-ark-modifiers="prevent,debounce:300"` attribute -- not
duplicated into every individual action/behavior fragment.

**7. Reactive class binding** (the `:class` equivalent; the "later
`class_name=Bind(...)` for conditional classes" note explicitly left
open in the original `v0.0035` design section above). New API:

```python
State("is_open", False)
Container(..., class_name=Bind.class_if("is_open", "expanded"))
```

`Bind.class_if(state_name, class_name, else_class_name=None)`
compiles to a `data-ark-class-if="is_open:expanded"` attribute (or
`"is_open:expanded:collapsed"` with an else-class); the runtime
adds/removes `class_name` on relevant state changes. The class itself
(`"expanded"`) must already exist in the site's stylesheet -- via the
default utility classes or `v0.042`'s `Site.style(...)` -- this
sub-system only ever toggles membership in an existing class, it does
not define one, keeping it strictly on the reactivity side of the
CSS/JS boundary.

### Generalizing the reactive core

All seven sub-systems above put more consumers on the same underlying
mechanism `v0.0035` introduced with one store and one flat
`listeners` array. That flat structure means every sub-system so far
would re-render *everything* on any `store.set` -- correct, but
wasteful once `Computed`/`Watch`/`Repeat`/`Show`/class-binding are all
independently subscribing. `createState` (`arklight/backend/js/
render.py`) grows a real, if small, **dependency graph**: each state
key tracks which computed keys, watchers, bound elements, repeat
blocks, and show-if/class-if predicates depend on it, so `store.set`
recomputes and re-renders only what actually depends on the changed
key. This is still one static, fully-readable runtime file, still
assembled from only the registry fragments a given site's IR actually
references (the existing "ship only what's used" discipline from
`v0.0035` applies unchanged), and still has zero `eval`/`new
Function` anywhere -- the dependency graph is a plain JS object built
from IR data at page-load time (`data-ark-deps="..."` or equivalent),
not a fundamentally different execution model.

### Compiler pipeline touch points

- `arklight/ir/schema.py` -- four new registries
  (`DERIVATION_REGISTRY`, `PREDICATE_REGISTRY`, `MODIFIER_REGISTRY`)
  plus their `*Spec` dataclasses, same shape as `BehaviorSpec`/
  `ActionSpec` today.
- `arklight/api.py` -- `Computed`, `Watch`, `Show`, `Repeat`,
  `Derive.*`, `Predicate.*`, `Bind.item`/`Bind.index`/`Bind.class_if`,
  `Input(bind_value=...)`, `.debounce(...)`/`.with_modifiers(...)` on
  `ActionRef`.
- `arklight/ir/build.py` / `arklight/ir/normalize.py` /
  `arklight/ir/validate.py` -- `IRPage` gains `computed`/`watch`
  fields alongside today's `state`; validation checks `Computed.deps`,
  `Watch` targets, `Repeat` template shape, and every `Derive.*`/
  `Predicate.*`/modifier's args against its registry spec, same
  discipline `Action.*` validation already applies.
- `arklight/backend/js/render.py` -- the dependency-graph
  generalization above; new fragment directories
  `arklight/backend/js/derivations/`, `.../predicates/`,
  `.../modifiers/`, one file per registry entry, mirroring
  `actions/`/`behaviors/` exactly.
- `arklight/backend/html/render.py` -- renders `Repeat`'s `<template>`
  wrapper, `Show`'s `data-ark-show-if`, `Input`'s `data-ark-model`,
  and the `data-ark-class-if`/`data-ark-modifiers` attributes.

### Explicitly out of scope for v0.044

Named here so none of it gets assumed-in-scope later, same convention
this file already uses for `v0.048`:

- A real JS/template-expression evaluator, `eval`, or `new Function`
  -- permanent non-goal (see "Why 'Vue 3 parity' needs a different
  mechanism" above), not a temporary gap.
- Component props/slots/`provide`/`inject`, or anything assuming
  `v0.010` (user-defined components) has landed -- it hasn't, and
  this milestone's registries are deliberately page-scoped, not
  component-scoped, so they don't need to be redesigned once v0.010
  does land.
- CSS transitions/animations/`@keyframes`/`@font-face` for anything
  `Show`/class-binding toggles -- squarely `v0.048`-and-beyond
  territory; this milestone only flips attributes/classes, never
  defines what a change looks like.
- New HTML component types or semantic vocabulary -- unchanged
  territory of `SCHEMA`/the vocabulary addenda, not touched here.
- Lifecycle hooks (`onMounted`/`onUpdated`) -- no concrete forcing
  use case identified yet; noted as a candidate for a future
  addendum rather than spec'd speculatively now.
- Alternate framework backends (Vue/Svelte codegen) -- dropped; they
  will not be built (see the decision at the end of the "authoring
  layer that compiles to real frameworks" section above).

### Staging

One milestone, landed as registry additions the same way `v0.0035`'s
addenda were -- each of the seven sub-systems above is independently
shippable and additive (a page using none of them renders
byte-for-byte unchanged, same guarantee `v0.043`'s optional props
gave), so they can land as `v0.044a`/`v0.044b`/etc. sub-versions in
any order, rather than requiring one large all-or-nothing patch.
Suggested order, easiest/most-requested first: reactive class binding
(1) -> event modifiers (2) -> computed/derived state (3) -> two-way
input binding (4) -> watch effects (5) -> conditional show/hide (6)
-> per-item list rendering (7, the largest lift, last).

## v0.042: extra CSS features + CLI discoverability (IMPLEMENTED)

Two initiatives that were originally raised alongside the `@media`/
`<head>` request (v0.048 above) but scoped out of it as a distinct,
smaller problem: not reaching new capability ARKlight lacks (that's
v0.048), but cutting boilerplate/repetition in capability that already
sort of exists, plus closing the two CLI-discoverability gaps noted
above. Both are now implemented.

### Custom CSS class authoring

Before this, every class a site could use (`.nav`, `.card`, `.stack`,
...) came from the one fixed `BASE_CSS` constant in
`arklight/backend/css/render.py` -- there was no per-node CSS
generation, so a site author couldn't define a brand-new class with
its own rules, only opt into ones ARKlight already shipped. Of the two
options this file originally weighed -- (a) a way to pass a dict of
custom rules in that get emitted as real classes, or (b) collecting
repeated `style={...}` props into auto-generated classes behind the
scenes -- **(a) shipped; (b) was not pursued** (it addresses output
duplication, not authoring boilerplate, and was judged a smaller win
for the complexity added).

Final shape: **`Site.style(name: str, rules: dict[str, str]) -> None`**
(`arklight/api.py`). `name` must be a valid, single CSS class
identifier (letters/digits/hyphens/underscores, no leading digit) --
validated at call time via a compiled regex, raising `ValueError` with
a specific message otherwise (matching this project's "clear error
over raw traceback" ethos elsewhere in the CLI/pipeline). `rules` must
be a non-empty `{css-property: value}` dict of non-empty strings --
same shape as the existing per-node `style={...}` prop, so nothing new
to learn, and still a plain dict rather than a raw CSS string, keeping
the "no arbitrary CSS/HTML strings" boundary intact (same shape as the
`@media`/`<head>` design in v0.048 above). Calling `site.style()` again
with a name already registered overwrites it (last call wins) rather
than erroring or silently merging -- lets a site redefine a class as
it's built up without a separate "update" method.

Plumbing: `Site.custom_styles: dict[str, dict[str, str]]` is threaded
through `build_website_ir()` (new optional `custom_styles=` keyword,
backward-compatible with every existing call site) onto a new
`WebsiteIR.custom_styles` field, which `CSSBackend.render()` reads and
renders as real `.name { prop: value; }` blocks -- sorted by class
name, and by property name within each class, for deterministic output
across builds -- appended after `BASE_CSS` so custom classes can
override base rules purely by cascade order (last-defined-wins, no
extra specificity tricks needed). `class_name="name"` then just works
for a custom name the same way it already did for `.nav`/`.card`,
since the HTML backend's `class_name` handling was already a generic
prop-to-attribute passthrough with no knowledge of which class names
are "real."

Not pursued in this pass, left as a possible follow-up: `arklight
search` (below) currently only searches component schema, not
`BASE_CSS`'s or a site's registered custom class names.

### `arklight search <name>`

Implemented in a new `arklight/cli/search.py`, wired into
`arklight/cli/main.py` as a `search` subcommand. Matches the original
design almost exactly: read-only reflection over `SCHEMA`, no new data
format. Case-insensitive exact match wins outright and prints required
props, whether children are allowed, and whether the component is a
`Bind(...)`-able target (surfaced as "children: text only (Bind(...)
is also allowed here)" -- the same condition the validator checks:
`spec.text_only_children`).

When there's no exact match, falls back to typo-tolerant "did you
mean" suggestions (up to 5) instead of just failing -- not in the
original design note above, added because a schema-lookup tool that
only works when you already remember the exact name solves less of the
"~80+ names deep, hard to recall" problem than a fuzzy one does.
Implementation is stdlib-only (`difflib.get_close_matches`-style
`SequenceMatcher` ratio scoring, blended with a small camelCase-aware
tokenizer for multi-word matches like `"tbl-row"` -> `TableRow`) -- no
new runtime dependency, consistent with the rest of ARKlight. The
technique was adapted from a similar stdlib-only fuzzy-search utility
in the `ARKlight-Playground` companion repo's dev-tooling backend, not
copied verbatim (different corpus -- component names here, file paths
there -- so the scoring was retuned rather than reused as-is). A
genuinely unrelated query (no close whole-name match and no shared
token) returns a plain "nothing close enough to suggest" message
rather than forcing a guess.

### `arklight --help` / bare `arklight`

`--help` itself needed no new code -- argparse already generates it
from each subcommand's existing `help=` string. The actual gap: running
`arklight` with **no** subcommand used to hit argparse's `required=True`
constraint on the subparsers and print a terser `error: the following
arguments are required: command` instead of the same usage/help text.
Fixed by dropping `required=True` and explicitly checking `args.command
is None` in `main()`, printing `parser.print_help()` and returning `0`
in that case -- a first-time user typing just `arklight` now sees how
to get started instead of a bare error.

### Not part of this pass

`@keyframes`/`@font-face` (still explicitly deferred under v0.048
above), and searching utility/custom class names alongside component
schema in `arklight search` (noted above as a possible follow-up).

## v0.036: ARK Bundle spec v1 (IMPLEMENTED)

This section was originally written up front (same discipline as the
v0.0035/v0.048 design above) before any code existed. v1 is now
implemented as `arklight pack` (`arklight/packer/bundle.py`) -- the
packing algorithm below matches what's shipped, with one
simplification noted inline: stdlib `zipfile` turned out to handle the
offset math itself (see "Packing algorithm" below), so no manual ZIP
header patching was needed after all.

**v1 archive scope, confirmed at implementation time:** only `.html`/
`.css`/`.js` files are read as text (needed to inline the entry page).
Everything else in the build directory -- most notably `assets/` -- is
still carried into the archive, just as raw bytes; see "v0.037: sealed
bundles" below for when that carry-over, plus sealing, shipped.

### Problem this solves

`arklight build` already produces a working static site
(`index.html`, `styles.css`, `arklight.js`, `assets/`), but it's a
*folder* -- sharing it means zipping it by hand, hosting it somewhere,
or walking someone through opening `index.html` from a specific
relative path so its sibling `styles.css`/`arklight.js` resolve
correctly. There's no single artifact someone can be handed, double-
click, and get the exact same page a normal deploy would show, on
either a desktop OS or Android, with nothing installed.

### Format: an HTML/ZIP polyglot, not a new file format

A `.ark` bundle is:

```
[ 1. Self-contained entry page                                    ]
   A single HTML document -- the compiled entry page (index.html),
   but with its <link rel="stylesheet"> and <script src="arklight.js">
   replaced by the actual CSS/JS content inlined directly in <style>/
   <script> tags. Ends in a normal </html>.
[ 2. ZIP payload                                                   ]
   A standard ZIP archive containing the *original, unmodified* build
   output: index.html, styles.css, arklight.js, assets/... -- exactly
   what `arklight build` already writes to disk, byte-for-byte.
```

This works because the two formats each tolerate the other's presence
in a specific, well-documented way:

- **HTML parsers** stop at `</html>` and ignore anything after it (the
  same reason a saved webpage with trailing junk bytes still renders
  correctly).
- **ZIP readers** don't scan from byte 0 -- they seek to the End Of
  Central Directory record near the end of the file and follow offsets
  from there, and the format explicitly permits the first entry to
  start at a nonzero offset (this is exactly how self-extracting
  `.exe` archives already work: arbitrary bytes before the ZIP data,
  ignored by the ZIP reader).

Concatenate part 1 directly before part 2, and the result is
simultaneously a fully valid, renderable HTML document *and* a fully
valid ZIP archive -- not a disguised extension, not a custom container
format ARKlight invents, just two existing, widely-supported formats
occupying the same bytes. This is not a novel trick: the SingleFile
web-archiving tool already ships this exact technique in production as
its `--self-extracting-archive` output format.

### What "raw files inside the zip acting as a single frontend application" means

The ZIP payload is not a separate, alternate copy of the site -- it's
the same `index.html`/`styles.css`/`arklight.js`/`assets/` files
`arklight build` already produces, unmodified. Extracting the bundle
with any archive tool reproduces exactly the folder a normal build
already gives you: open `index.html` from that extracted folder and
it works precisely as it does today, because nothing about how the
HTML/CSS/JS backends generate those files changes for this milestone.
The "single frontend application" framing describes the *bundle's*
behavior (one file, two equally valid ways to consume it), not a new
runtime or a new IR concept -- there is no JSON intermediate
representation shipped inside the bundle, and no code, embedded or
otherwise, that ARKlight didn't already generate for a normal build.

### Why there's no "extraction" step to reason about for normal use

Opening a `.ark` bundle in a browser (double-click, or `Open With ->
Browser`, on desktop or Android) never invokes anything zip-related:
the browser's HTML tokenizer reads from the start of the file and
simply never reaches the ZIP bytes trailing after `</html>`. No temp
directory is created, nothing is written to disk, and there is nothing
to clean up afterwards -- behaviorally identical to how a video player
reads an `.mp4` container directly rather than unpacking frames to
disk first, or how opening a `.png` doesn't "extract" the image.

The ZIP payload only becomes relevant if a person deliberately opens
the same file with an archive tool instead of a browser (`unzip`,
7-Zip, a phone's file-manager "Extract" action). That extraction is
performed by *that* tool, on the user's terms, to a location of their
choosing -- ARKlight isn't running any code at that point and has
nothing to clean up either way.

### Packing algorithm (for the future implementation)

1. Run the existing build pipeline unchanged; obtain the entry page's
   final rendered HTML plus the CSS/JS backend outputs already
   produced.
2. Render a variant of the entry page with `<link
   rel="stylesheet" href="styles.css">` and `<script src="arklight.js"
   defer>` replaced by their inlined contents (`<style>...</style>` /
   `<script>...</script>`). Every other file (other routes, other
   assets) is untouched.
3. Write that inlined HTML document's bytes first.
4. Write ZIP local file headers + data for every file in the build
   output (including the *original*, non-inlined `index.html`), with
   each entry's offset shifted by the length of step 3's HTML bytes.
5. Write the ZIP central directory and End-Of-Central-Directory
   record last, with offsets pointing at the shifted positions from
   step 4.

Python's stdlib `zipfile` module doesn't support "write arbitrary bytes
before the archive" via its high-level API, but it doesn't need to:
opening the *same* already-open file handle with
`zipfile.ZipFile(handle, mode="a")` after writing the prefix bytes to
that handle directly is enough. `zipfile` computes every offset it
writes (local file headers, central directory, End-Of-Central-
Directory record) from the handle's current file position rather than
assuming the archive starts at byte 0, so the entries land correctly
after the prefix with no manual header patching required. Verified
against both Python's own `zipfile` reader and the system `unzip`
binary -- both read the resulting file's ZIP contents correctly,
ignoring the HTML prefix.

### Scope and non-goals for v1

- **Only `.html`/`.css`/`.js` files are read as text.** Even though a
  normal `arklight build` may also produce an `assets/` folder (images,
  audio, video, or anything else copied in from a top-level `assets/`
  next to the entry file), those files are handled as opaque bytes,
  not text -- `arklight pack` never opens, parses, or transforms them.
  (v1's original draft deferred asset carry-over entirely and reported
  those files as skipped; that carry-over shipped in v0.037 -- see
  below -- so this bullet now just documents the byte-vs-text
  distinction, not an exclusion.)
- **Packaging only, over already-built output.** No changes to
  `normalize.py`/`validate.py`/`build.py`/the `Backend` interface/the
  IR. This is not a new backend in the `Backend.render(ir) ->
  {path: contents}` sense -- it runs *after* all backends have already
  produced their files.
- **A separate module, not new logic inside the compiler pipeline** --
  explicit requirement from the person requesting this, matching how
  `arklight build`'s output is the input to this step rather than a
  new pipeline stage fused into it. Implemented as `arklight/packer/`,
  a module that only ever reads already-written build output and never
  imports the parser/ir/backend internals, exposed as a CLI subcommand
  (`arklight pack <build-dir> -o site.ark`) rather than a separate
  binary, to match the existing single-entry-point `arklight build ...`
  CLI style.
- **No native player app, on Android or elsewhere.** The browser
  already installed on the device is the only runtime this format
  needs. No embedded JSON IR, no server-driven-UI renderer, no
  Jetpack Compose bridge, no embedded Python -- all of that would
  reintroduce exactly the "runtime Python execution" and "feature
  creep beyond the milestone roadmap" non-goals this project already
  rejects (see "Non-goals" in `README.md`).
- **Single entry page for v1.** The polyglot/inlining treatment
  applies to one page (the bundle's "front door"); a multi-page site's
  other routes ship inside the ZIP payload as ordinary linked HTML
  files, same as a normal build, reachable once extracted. Whether a
  future version inlines *every* route as its own polyglot, or adds
  some other multi-page bundling scheme, is explicitly deferred --
  not assumed in scope here.
- **File-association / double-click behavior on a given OS is out of
  scope.** Whether `.ark` opens in a browser by default depends on
  that OS's file-type associations, same as any other extension;
  shipping the bundle as `.html` instead sidesteps this entirely with
  zero configuration, at the cost of the branded extension. This
  spec doesn't attempt to register file associations on the user's
  behalf.

### Known caveats

- macOS's built-in Archive Utility has a documented bug decompressing
  these polyglot archives directly (double-click "Extract"); the
  `unzip` CLI (or most third-party archive tools) handles them
  correctly. Worth a one-line note in user-facing docs once this
  ships.
- Some mobile browsers (documented for iOS Safari specifically) open
  locally-provided HTML files in a restricted viewer that disables
  JavaScript -- irrelevant to this project's stated Android target,
  but worth re-checking against whichever Android browsers/versions
  get tested before calling this done.

## v0.037: sealed bundles (IMPLEMENTED)

### Problem this solves

v1's `.ark` bundle carries a real, standard ZIP as its archive half --
by design, for maximum tool compatibility. The flip side: *any*
archive tool, a "rename to `.zip`", or a hex editor can open it,
inspect every page/asset inside, and splice in modified files before
handing the bundle to someone else, with nothing detecting the change.
For a bundle meant to be handed out as a single trusted artifact (a
demo build, a client deliverable, a kiosk build), that's a real gap:
nothing stops casual copying or tampering.

### What changed

`arklight pack` now **seals the archive half by default**: the ZIP
bytes are encrypted (see `arklight/packer/seal.py`) before being
appended after the inlined front-matter page, so the polyglot's second
half is no longer a parseable ZIP to a generic tool at all -- just
opaque bytes. `arklight unpack` (new command) reverses this. The
original v1 plain-ZIP-tail behavior is kept as an explicit opt-out
(`sealed=False` / `--plain`), not removed -- some use cases genuinely
want the extracted build freely re-editable without ARKlight
installed, and that should stay one flag away, not lost.

### Cipher construction (stdlib only, no new dependency)

This project ships zero runtime dependencies (`pyproject.toml` has no
`[project] dependencies` at all) -- pulling in `cryptography` or
`pyzipper` just for this one feature would break that invariant for
every user of the package, not just people who seal bundles. The
construction instead uses only `hmac`/`hashlib`/`secrets`:

- **Keystream:** HMAC-SHA256 counter mode -- block *i* is
  `HMAC-SHA256(key, salt || i)`, blocks concatenated and trimmed to the
  plaintext's length, then XORed against it. This is a standard,
  minimal way to turn a MAC into a stream cipher when a dedicated AEAD
  primitive isn't available in the stdlib.
- **Authentication:** `HMAC-SHA256(key, salt || ciphertext)`, checked
  with `hmac.compare_digest` (constant-time) *before* the decrypted
  bytes are ever handed to `zipfile` -- a wrong passphrase or a
  tampered/corrupted archive is rejected outright, not silently
  half-decrypted into garbage that `zipfile` then chokes on with a
  confusing error.
- **Key derivation, passphrase mode:** PBKDF2-HMAC-SHA256, 200,000
  iterations, random 16-byte salt per bundle.

### Two key modes -- and being honest about what each actually protects

- **Embedded-key mode (default, no `--passphrase`).** A fresh random
  32-byte key is generated per bundle and stored, unencrypted, inside
  the sealed blob, so `arklight unpack` always works with zero extra
  input -- the common case (share a demo, prevent casual poking)
  doesn't require anyone to manage a secret. **This is not
  encryption-grade confidentiality.** The key ships with the file by
  construction; anyone who has (or writes) an ARKlight-compatible
  unsealer can always open it. What it *does* provide: a generic
  archive tool, a "rename to `.zip`", or a hex-editor guess can't read
  or splice the contents, and the random salt/key mean there's no
  fixed byte pattern to fingerprint or strip in bulk. Framed
  accurately in both the README and the CLI's own pack output
  ("SEALED (embedded key) -- opaque to generic archive tools... For
  real secrecy... use --passphrase") rather than oversold as
  "encrypted" without qualification.
- **Passphrase mode (`--passphrase`).** The key is derived from the
  passphrase and never stored anywhere in the file. This *is* real
  confidentiality -- nobody without the passphrase, including someone
  running ARKlight's own `unpack` code, can recover the plaintext. The
  same passphrase must be supplied to `arklight unpack` later; there is
  deliberately no recovery mechanism (a backdoor here would defeat the
  point).

### What sealing does *not* protect, and why that's inherent, not a bug

The inlined front-matter page -- the actual page a browser renders
when the `.ark` file is opened -- is always plain HTML/CSS/JS,
sealed or not. This can't be otherwise: the polyglot only works
*because* an HTML parser can read that half directly, and a browser
has no decryption step in its page-load path to give it a key to. Only
the *archive* half (other routes, `assets/`, and a second, un-inlined
copy of the entry page) is protected. In other words: sealing stops
someone from opening the bundle file and pulling out its other
pages/assets/originals -- it was never going to stop view-source on the
one page currently on screen, and nothing marketed here claims it
does.

### Boundary detection: locating the archive half without a shared offset

`unpack` has to find where the front-matter page ends and the
archive (sealed or plain) begins, given only the bundle's raw bytes --
it doesn't have `pack()`'s in-memory `prefix_bytes` to compare against.
It locates this by searching for the literal `</html>\n` the HTML
backend always emits to close every page (`arklight/backend/html/
render.py`) -- exactly matching `pack()`'s `prefix_bytes` byte-for-byte,
including the trailing newline that's easy to miss (an off-by-one here
silently corrupts every unseal by one byte, since HMAC/keystream output
is position-sensitive; caught by round-trip tests before this shipped,
not after).

### Tests

`tests/test_seal.py` -- the cipher/MAC primitives in isolation: round-
trip (embedded-key and passphrase modes), empty payload, tamper
detection, wrong-passphrase detection, missing-passphrase detection,
and that two seals of the same payload differ (no fixed byte pattern).
`tests/test_pack.py` -- sealed-by-default pack/unpack round-trips
(including with `assets/`), `--plain` opt-out still produces a real
ZIP, CLI wiring for both `pack` and the new `unpack` subcommand,
tampered-bundle rejection end-to-end.



Python's raw proficiency advantage for LLM-assisted coding is well
documented (HumanEval, MBPP, and most standard coding benchmarks are
Python-specific by design, and "unspecified language -> Python" is a
consistent default), but that's a general Python argument, not an
ARKlight-specific one -- HTML is at least as represented in training
data.

**The ARKlight-specific mechanism is different:** it's not that AI
writes good Python, it's that ARKlight gives an AI-in-the-loop workflow
something raw HTML never gives -- a hard compile-time check with a
precise, localized error message. A nesting mistake, a missing required
prop, an unclosed tag written directly in HTML sits there silently
until someone renders the page and looks at it. The equivalent mistake
in ARKlight -- nesting a component inside a text-only component,
omitting `Link`'s required `href`, using an unknown `on_click` behavior
name -- is caught at the Validation stage immediately, with an exact
location and reason, before any file is written. That tighter feedback
loop (validate against a precise error vs. "does this look right in a
browser") is a real, mechanism-level advantage for AI-assisted
iteration, independent of Python's general popularity.

---

## Graduated proposal design records

Design records of proposals that were accepted and fully shipped, moved here
from `docs/Proposals/` when those files were retired (per the graduation rule in
`docs/Proposals/README.md`). Each is kept **as filed** -- only heading levels and
relative link paths were adjusted -- because the reasoning, deliberate limits, and
out-of-scope decisions are the part `CHANGELOG.md` and `docs/version history/` do
not carry. The old filename is named in each entry so `grep -rn OLD-NAME .` still
lands here. Behavior and usage live in `AUTHORING-GUIDE.md` and `CLI-REFERENCE.md`.


### Design record: search retrieve-doc mode (v0.064)

*Graduated from `docs/Proposals/SEARCH-RETRIEVE-DOC-PROPOSAL.md`, retired in commit `1059df1`; recoverable with `git show 1059df1^:docs/Proposals/SEARCH-RETRIEVE-DOC-PROPOSAL.md`.*

#### Status at graduation

**Accepted -- shipped as `v0.064`; see `docs/version history/v0.064.md`.**
Follows the format and conventions of
[`docs/Proposals/ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md`](../Proposals/ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md).
The content below is left as filed -- it's the design record this
proposal was accepted on -- and is not rewritten to reflect
in-progress implementation detail; see the addendum above for the
current landing order and status.

**A version-number note, kept for history:** this proposal originally
disclaimed targeting `v0.064` (the currently installed version at
filing time was `0.062`, and `v0.064` was already reserved for JS
vocabulary addendum stage 4). At acceptance, a maintainer chose to
interleave this proposal into `v0.064` anyway rather than push every
later reserved slot down by one -- the same "two pieces of work, one
milestone" precedent `v0.041` already set. The JS vocabulary addendum
stage 4 work `v0.064` was already reserved for is unaffected; the two
are independent and simply share a slot. See §6.

**Origin:** a request to add a way for `arklight search` to return
project documentation -- starting from the doc tree's own index, and
drilling into a specific folder and then a specific file from there --
without leaving the terminal or knowing `docs/`'s folder layout by
heart.

#### TL;DR

A new `--retrieve-doc` flag on the existing `arklight search`
subcommand (`arklight/cli/search.py`, wired in `arklight/cli/main.py`)
that switches `search` from component-schema lookup into **doc-tree
retrieval** mode. Three flags, stackable, each narrowing the previous:

```bash
arklight search --retrieve-doc                        # docs/README.md (the root index)
arklight search --retrieve-doc index                   # same as above, explicit
arklight search --retrieve-doc --foundational           # docs/Foundational/README.md (that folder's index)
arklight search --retrieve-doc --foundational --file architecture   # + docs/Foundational/ARCHITECTURE.md, appended
```

- No dir flag, no `--file` -> prints the **root** `docs/README.md`,
  plus a short "how to go deeper" footer listing the available `--<dir>`
  flags. This is the "readme plus extra how to get them" behavior.
- A dir flag alone (`--foundational`, `--proposals`, etc.) -> prints
  that folder's own `README.md` index, plus a footer listing the
  `--file` names available inside it.
- A dir flag **and** `--file NAME` -> prints the folder's index *and*
  the named file's full contents, in one scrollable output, separated
  by a rule -- "appended... and prints \[it\] in the terminal as
  \[the\] output," per the request that prompted this.

Nothing here touches the compiler, the IR, or generated output -- like
`arklight search`'s existing component-lookup mode and
`ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md`'s `assistant` subcommand, this is
a dev-time CLI convenience, entirely read-only over files already in
the repo.

#### 1. Why this belongs on `search`, not a new subcommand

`arklight search <name>` is already ARKlight's "look something up
without opening a file" command -- read-only reflection over
`SCHEMA`, typo-tolerant ranking, no side effects unless `--accept` is
passed (`arklight/cli/search.py`'s own module docstring). Doc
retrieval is the same shape of task pointed at a different corpus:
instead of `SCHEMA` (component names -> `NodeSpec`), it reflects over
`docs/` (folder names -> `README.md` index -> individual files). Reusing
`search` means:

- One mental model ("`arklight search` is where I look things up"),
  not two commands that both mean "find me something."
- The existing `--limit`/typo-tolerant machinery
  (`arklight.search.engine.default_engine()`) is *right there* to
  reuse for "did you mean" on a mistyped `--file` value (§4.3) --
  standing up a second, parallel fuzzy-matcher for docs would
  duplicate what `_suggest()` already does for component names.
- It matches the precedent `ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md`
  already set for *not* reflexively reaching for a new subcommand: that
  proposal's `arklight assistant` is a genuinely different
  interaction shape (an open-ended conversational session). Doc
  retrieval isn't -- it's one deterministic lookup per invocation,
  exactly like today's `arklight search Picture`, so it belongs next
  to that, not next to `assistant`.

This proposal is deliberately scoped narrower than
`ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md`: Raeliana (if built) answers
open-ended questions by drawing from the doc tree and synthesizing;
`--retrieve-doc` does no synthesis at all -- it prints exact,
unmodified file contents, nothing invented, nothing summarized. The
two are complementary, not competing: `--retrieve-doc` is a fast,
deterministic "just show me the file" path that would remain useful
even if `arklight assistant` is later built and accepted.

#### 2. Command surface

```bash
arklight search --retrieve-doc
arklight search --retrieve-doc index
arklight search --retrieve-doc --foundational
arklight search --retrieve-doc --proposals
arklight search --retrieve-doc --foundational --file architecture
arklight search --retrieve-doc --proposals --file url-state-as-primitive
```

- `--retrieve-doc` -- the mode switch. Mutually exclusive with the
  existing `name` positional (component lookup) and `--serve`, the
  same way `--serve` is already mutually exclusive with `name`
  (`_cmd_search`'s existing check in `arklight/cli/main.py`). The only
  positional value accepted alongside it is the literal `index` (§3),
  reserved for future full-tree lookups (§7).
- One **directory flag**, optional, choosing which lifecycle folder to
  look in -- mutually exclusive with each other (`argparse`
  `add_mutually_exclusive_group`), mirroring `docs/README.md`'s own
  Folder Guide one-for-one:

  | Flag | Folder |
  | --- | --- |
  | `--foundational` | `docs/Foundational/` |
  | `--backends` | `docs/Backends/` |
  | `--proposals` | `docs/Proposals/` |
  | `--implementation` | `docs/Implementation/` |
  | `--js-backend` | `docs/new js backend proposal/` (removed later, along with its folder) |
  | `--far-future` | `docs/Far Future Concern/` |
  | `--version-history` | `docs/version history/` |

- `--file NAME`, optional, **requires** a directory flag (§4.4) --
  selects one file inside that folder by its filename stem, matched
  case-insensitively with spaces/hyphens/underscores normalized (so
  `--file architecture`, `--file Architecture`, and
  `--file ARCHITECTURE` all resolve to `ARCHITECTURE.md`; see §4.3 for
  why this is a value flag and not one boolean flag per file).

`--limit`, `--near`, and `--accept` are component-lookup-only flags
and have no meaning here; passed alongside `--retrieve-doc` they print
a short stderr notice that they were ignored, the same "explain what
happened, don't silently drop it" posture `_cmd_search` already uses
for `--accept` on a non-exact match.

#### 3. Root retrieval: `--retrieve-doc` alone, or with `index`

```
$ arklight search --retrieve-doc
```

Prints `docs/README.md` verbatim, followed by a footer block:

```
---
Go deeper with a folder flag:
  --foundational      permanent design record (architecture, design notes, ...)
  --backends          per-backend staging docs (desktop, android, neutralino, ...)
  --proposals         unsettled proposals awaiting a decision
  --implementation    staged implementation ladders for accepted proposals
  --js-backend        competing new-JS-backend architecture proposals
  --far-future        speculative/backlog backend material
  --version-history   per-milestone shipped-feature summaries

Then add --file NAME to print one file from that folder in full.
Example: arklight search --retrieve-doc --foundational --file architecture
```

`arklight search --retrieve-doc index` is defined to be **identical**
to the bare form above -- `index` is accepted as an explicit,
self-documenting way to say "the root index," for scripts or muscle
memory that prefer not to rely on an implicit default. Any other
positional value alongside `--retrieve-doc` (without a dir flag) is
rejected for now (§7 covers why this is deliberately left for a
follow-up rather than accepted silently).

#### 4. Folder retrieval: a directory flag, with or without `--file`

##### 4.1 Directory flag alone

```
$ arklight search --retrieve-doc --foundational
```

Prints that folder's own `README.md` (`docs/Foundational/README.md`)
verbatim -- every lifecycle folder in `docs/` already has one, per
`docs/README.md`'s Folder Guide ("Each subfolder now has its own
`README.md` with a fuller overview and index"), so this needs no new
content, only a lookup table from flag to path. Followed by the same
kind of footer as §3, scoped to that folder's own files:

```
---
Files in docs/Foundational/ (use --file NAME):
  architecture              High-level system design: parsing, IR, backend rendering.
  configurability           The "reachability rule" for constant -> kwarg/CLI-flag growth.
  deployment-cli             The arklight CLI: build/deploy workflows and commands.
  design-notes               Rationale and trade-offs behind key design decisions.
  experimental-apis          Unstable/opt-in APIs and their stability guarantees.
  system-design-agreements   The "compiler first, runtime last" design agreement.
  user-defined-components    User-defined components: props, styling, registry modes.
```

The right-hand descriptions are the same "Covers" column text already
in each folder's `README.md` index table -- reused, not
re-authored, so there is exactly one place (the `README.md` itself)
that has to stay accurate, matching the "every fact should live in
exactly one of them" rule `docs/README.md`'s "Adding a new doc"
section already states for the doc tree generally.

##### 4.2 Directory flag + `--file`

```
$ arklight search --retrieve-doc --foundational --file architecture
```

Prints `docs/Foundational/README.md`, then a visual separator, then
the full contents of `docs/Foundational/ARCHITECTURE.md` -- both to
stdout, in one output, in that order:

```
<... docs/Foundational/README.md contents ...>

================================================================================
docs/Foundational/ARCHITECTURE.md
================================================================================

<... docs/Foundational/ARCHITECTURE.md contents ...>
```

No footer after the file body -- once a specific file has been
printed, there's nothing further to "go deeper" into; the person has
what they asked for. (Whether a file that itself links to others, like
`ARCHITECTURE.md`'s cross-references, should surface those links as
suggested next `--file` values is an open question, §7.)

##### 4.3 Why `--file NAME` is one value flag, not one boolean flag per file

The request that prompted this proposal used `--architecture` as the
example spelling. That reads naturally for one file, but doesn't scale
as written: `docs/Foundational/` alone has seven files, and the full
tree (§2's table) has more than thirty non-`README.md` files today,
growing every time a proposal is accepted and graduates into
`Implementation/` or `Foundational/`. A dedicated boolean per file
means every new doc file requires an `argparse` change in
`arklight/cli/main.py` just to become reachable -- the same "grows
without bound" problem `docs/Proposals/JS-VOCABULARY-EXPANSION-PROPOSAL.md`
flags for other unbounded catalogs. `--file NAME` is the one-flag
equivalent of the same idea: the *directory* flags stay as named
booleans because that set is small and stable (it's the lifecycle
folder list, which changes rarely and deliberately, per
`docs/README.md`'s own Folder Guide), while the *file* selector inside
a folder stays a value flag because that set is neither small nor
stable.

##### 4.4 Why `--file` requires a directory flag

Filenames are not guaranteed unique across folders forever (nothing
stops two future docs in different folders from both being named, say,
`DESIGN-NOTES.md`), and resolving `--file` against the whole tree
without a folder to scope it to would mean silently picking one on a
collision -- exactly the kind of implicit, unannounced tie-break this
project's "fail loudly, stay inspectable" posture
(`docs/README.md`'s Philosophy section) argues against. `--file`
without a preceding directory flag is a hard error:

```
$ arklight search --retrieve-doc --file architecture
arklight search: --file requires a folder flag (--foundational, --proposals, ...). ARCHITECTURE.md lives in docs/Foundational/ -- try --foundational --file architecture.
```

The error message names the folder(s) a case-insensitive match for
`NAME` was actually found in (reusing the same lookup table `--file`
itself resolves against), so the fix is one copy-paste away rather
than a guessing game.

#### 5. Relationship to the existing typo-tolerant search pipeline

`arklight search <name>`'s component lookup already falls back to
`SearchEngine.search()` (retrieval -> structural importance ->
ranking) on a miss, rather than a hard error
(`arklight/cli/search.py`'s `_suggest`). This proposal's MVP (§6, stage
1) keeps doc-name matching deliberately simpler -- exact,
case-insensitive, punctuation-normalized stem matching only, per §4 --
but an unmatched `--file` value should still fail the same way
component lookup does: not a bare "not found," but a short
"did you mean" list, computed with plain string-similarity
(`difflib.get_close_matches` against that folder's filename stems) as
a starting point. Whether to eventually route this through the same
`SearchEngine` component-ranking pipeline `_suggest()` already uses
(so a typo in a doc name benefits from the same structural-importance
signal a typo in a component name does) is left as a possible later
refinement, not required for an initial landing -- see §7.

#### 6. Scope

##### In scope (this proposal)

- The `--retrieve-doc` mode switch on `arklight search`, mutually
  exclusive with `name` (except the literal `index`) and `--serve`.
- Root retrieval: bare `--retrieve-doc` / `--retrieve-doc index` ->
  `docs/README.md` + footer (§3).
- The seven directory flags in §2's table, one per existing lifecycle
  folder, each printing that folder's own `README.md` + a
  files-available footer when given alone (§4.1).
- `--file NAME`, scoped to a preceding directory flag, appending one
  file's full contents after the folder index (§4.2), with the
  matching rules and error behavior in §4.3-4.4.
- A basic "did you mean" fallback on an unmatched `--file` value (§5),
  scoped to `difflib`-level matching for this stage.
- Root `README.md`'s CLI section and `docs/Foundational/DEPLOYMENT-CLI.md`
  updated to document the new flags, following the existing
  `arklight search` entry's format.

##### Explicitly out of scope for this proposal

- **Routing `--file` typo suggestions through `SearchEngine`'s full
  ranking pipeline** (structural importance, usage history) rather
  than plain `difflib` -- a possible follow-up once the simpler
  version has shipped and it's clear the extra machinery is worth it
  for a corpus this much smaller than the component schema (§5, §7).
- **Full-tree retrieval by file name alone, without a directory
  flag** -- i.e. `arklight search --retrieve-doc architecture`
  resolving `ARCHITECTURE.md` by searching every folder. Deferred to
  §7 pending a decision on collision handling once/if filenames ever
  do collide across folders.
- **Synthesis, summarization, or Q&A over doc contents.** This
  proposal only ever prints exact, unmodified file bytes -- anything
  resembling "answer my question by drawing from multiple docs" is
  `ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md`'s territory (§1), not this
  proposal's.
- **Any change to `arklight build`'s output, the IR, or anything
  shipped to a visitor's browser.** Same as
  `ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md` §5: exclusively a
  developer-facing CLI convenience, no interaction with "the browser
  never executes Python" / "no eval" (`docs/README.md`'s Philosophy
  section), since nothing here ships to compiled output.
- **A frozen version number at filing time.** As noted in Status
  originally, this proposal did not reserve `v0.064` or any other slot
  when filed -- that was a maintainer decision made at acceptance
  time, which assigned it `v0.064`, interleaved with the JS vocabulary
  addendum stage already reserved there, per the updated Status note
  above.

#### 7. Open questions for a maintainer

- **Full-tree lookup without a directory flag** (§6, out of scope for
  this stage): once filenames are unique enough in practice to make
  this safe, is a bare `arklight search --retrieve-doc <file-stem>`
  (no dir flag) worth adding as a shortcut, with the current
  dir-flag-required form staying available for the explicit/scripted
  case? This proposal leans toward "yes, as a stage-2 follow-up" but
  takes no final position.
- **Should a printed file's own cross-references become suggested
  next `--file` values** (§4.2's parenthetical) -- e.g. after printing
  `ARCHITECTURE.md`, noting "this file also links to `DESIGN-NOTES.md`,
  try `--file design-notes`"? Would need a lightweight
  markdown-link-to-sibling-file scan, not full link resolution.
- **Should `--retrieve-doc` output go through a pager** (like `less`)
  when stdout is a TTY, the way `git log`/`git diff` do, given some of
  these files (e.g. `CHANGELOG.md`-adjacent ones) are long? This
  proposal assumes plain `print()` to stdout for the first landing,
  consistent with every other `arklight search` output today, but
  flags pager support as a nice-to-have rather than deciding it here.
- **Root `README.md` and `CHANGELOG.md`/`PROGRESS.md` retrieval** --
  should a folder-flag-equivalent exist for the three files that live
  at the repo root rather than under `docs/` (e.g. `--changelog`,
  `--progress`, or treating `--retrieve-doc` with no dir flag as
  already covering `README.md` per §3, but leaving `CHANGELOG.md`/
  `PROGRESS.md` unreachable through this flag entirely)? This proposal
  takes no position and leaves it for a maintainer to decide alongside
  acceptance.


### Design record: Rei compiler narrator (v0.065)

*Graduated from `docs/Proposals/REI-COMPILER-NARRATOR-PROPOSAL.md`, retired in commit `1059df1`; recoverable with `git show 1059df1^:docs/Proposals/REI-COMPILER-NARRATOR-PROPOSAL.md`.*

#### Status at graduation

**Accepted -- interleaved into `v0.065`'s milestone slot as a third
piece of work, alongside JS vocabulary addendum stage 5 and
`Provider` stage 1 of 6. Shipped as `0.06510` -- see
[`docs/version history/v0.065.md`](<../version history/v0.065.md>).**

**A version-number note, kept for history:** at filing time, `v0.065`
was already the shared slot for two accepted, staged pieces of work
(JS vocabulary addendum stage 5 and `Provider` stage 1 of 6 -- see
`docs/Foundational/PROVIDER-SDK.md`, the settled design record its
now-retired proposal graduated into). A maintainer chose to
interleave this proposal into `v0.065` as a third piece rather than
push every later reserved slot down by one. This is the same
precedent `v0.041` set (CLI/pipeline hardening + two JS vocabulary
addenda sharing one slot) and `v0.064` repeated (`--retrieve-doc` +
JS vocabulary addendum stage 4) -- see
`docs/Foundational/DESIGN-NOTES.md`'s own version-number
note for that instance. `v0.065`'s other two pieces of work are
unaffected; all three are independent and simply share a milestone
number.

**Origin and scope note:** an earlier draft of this idea (not filed
in this repo) sketched a much larger system -- a structured compiler
event bus, a formal diagnostic redesign, multiple output modes
(`--explain`, `--explain=verbose`, `--trace`, `--log=shadow`), an
`arklight explain <event-id>` subcommand, IDE integration, and a
seven-stage rollout. At acceptance, a maintainer deliberately
narrowed that down to what's described below: **one CLI flag and one
config line, nothing else.** Anything from the earlier draft not
mentioned in this document (the event schema, a diagnostic-object
redesign, `--trace`, `arklight explain <id>`, IDE integration) is
**not** part of this proposal. Revisiting any of that later needs its
own proposal filed on its own merits, not an assumed extension of
this one.

#### TL;DR

A new `--narrate` flag on `arklight build`, sibling to the existing
`--verbose`/`--debug` (`docs/Foundational/CLI-REFERENCE.md`). Instead
of `--verbose`'s `[ARKlight] ...` stage lines, `--narrate` prints the
same pipeline progress as short natural-language sentences, in the
voice of **Rei**, ARKlight's compiler narrator. A new `rei` section in
`arklight.config.py` lets a project pin its own default log mode
(`plain` / `verbose` / `narrate`) so a team doesn't have to type the
flag on every invocation. On a schema violation specifically (an
unknown component type or a prop-shape mismatch), Rei's narration of
the failure appends one fixed line pointing at the real tool that
already resolves it -- `arklight search <name>` -- the same
"terse diagnostic plus a pointer to a real tool" pattern `rustc`
already uses (`try `rustc --explain E0308``), not a hint she invents
on the spot (§5). That's the entire feature.

```bash
arklight build site.py --narrate
```

```python
# arklight.config.py
CONFIG = {
    "rei": {
        "default_mode": "narrate",   # "plain" (default) | "verbose" | "narrate"
    },
}
```

#### 1. CLI surface

- `--narrate` -- opt-in, off by default, exactly like `--verbose`.
  Mutually exclusive with `--verbose`/`--debug`: at most one log mode
  wins per invocation, following the same "last flag on the command
  line wins, no silent stacking" rule `docs/Foundational/CLI-REFERENCE.md`
  already documents for `--open`/`--no-open`.
- Narrates the same stage boundaries `--verbose` already prints
  (discovery, component expansion, normalization, validation, IR
  build, each backend's render/postprocess, `raw_postprocess`
  functions, writing files, copying assets) -- no new stages, no new
  compiler hooks. `--narrate` is a second renderer over the exact
  same stage-completion calls `--verbose` already makes in
  `arklight/cli/main.py`'s build path, not a parallel instrumentation
  pass.
- Experimental-feature warnings and alpha-limitation warnings
  (`CLI-REFERENCE.md`'s "Two more things print unconditionally"
  section) are unaffected -- they print exactly as they do today,
  regardless of log mode.

#### 2. Config surface

A new `rei` section, added to `arklight/config.py`'s `_KNOWN_SECTIONS`
the same way `live_streaming`/`android`/`desktop` already work (one
line in the schema set, plus whatever module reads it -- see that
module's own docstring on why the schema stays this small and flat):

```python
CONFIG = {
    "rei": {
        "default_mode": "narrate",
    },
}
```

- `default_mode` -- one of `"plain"` (the current, unnamed default
  behavior), `"verbose"`, or `"narrate"`. Sets what a bare
  `arklight build` does for this project without a flag.
- A CLI flag (`--verbose` or `--narrate`) always overrides the config
  default for that one invocation -- the config only changes what
  happens when *no* log-mode flag is passed, the same override
  relationship `--max-width`/`--bg`/etc. already have with
  `Site(...)` kwargs.
- No key means `"plain"` -- a project with no `arklight.config.py`,
  or one with no `rei` section, is completely unaffected. This is an
  opt-in feature end to end: absent from the CLI, absent from config,
  nothing changes.

#### 3. First-compile introduction

When `--narrate` is active (via flag or config default) **and** the
build's output directory either doesn't exist yet or exists but is
empty, Rei prints a short introduction and a summary of the active
`rei` config (source: flag or config-file default, and the resolved
`default_mode`) before the first narrated stage line. This is a
one-time-per-fresh-output-directory banner, not a one-time-ever
banner -- deleting or clearing the output directory and rebuilding
shows it again, the same "detect a fresh build from the output
directory's state" signal the rest of the pipeline already has
available (it already knows whether it's writing into an existing
tree). On every build after that first one for a given output
directory, Rei skips the introduction and narrates stages directly.

#### 4. Implementation approach

Rei is a **pure-Python, deterministic pattern renderer** -- no JSON,
no config files of her own, no network access, and no LLM. Given the
same stage-completion call, she produces the same sentence, every
time; this is a design requirement, not an incidental property, since
`--narrate` output should be as reproducible as `--verbose` output
already is.

**ELIZA as a studied reference, not a dependency.** The classic ELIZA
pattern-matching technique (keyword/pattern -> templated response,
no understanding, no model) is the right shape for this problem: Rei
never needs to understand a build, only to describe a small, closed
set of known stage-completion events in varied natural-language
phrasing. A reference ELIZA implementation is vendored into the repo
*for study purposes only* -- read as a design reference for how a
minimal pattern/template engine is structured, then set aside. Rei's
actual renderer is an original, custom implementation purpose-built
for compiler stage events (which are structured data, not free text),
not a reuse or adaptation of ELIZA's script-transformation code
itself. Unlike Raeliana (which reads/serializes structured doc-index
data), Rei has no need for JSON or any other serialized data format
at all -- her stage-to-sentence mapping is plain Python data
(dicts/lists of template strings) living in the module that renders
her, which is sufficient for a closed, small vocabulary of build
stages and keeps her free of any runtime dependency beyond the
standard library.

#### 5. On a schema violation, point to `arklight search <name>`

When a build narrated with `--narrate` fails on a `ValidationError`
that names a specific component type against
`arklight.ir.schema.SCHEMA` -- either an unrecognized type
(`"Unknown component type 'Pciture' at ..."`,
`arklight/ir/validate.py`'s two `SCHEMA.get(node.type) is None`
sites) or a known type with a prop-shape violation (e.g. a missing
required prop) -- Rei's narration of that failure appends one fixed
line naming the exact, already-existing tool that resolves it:

```
[Rei] Compilation halted.

[Rei] Unknown component type 'Pciture' at pages/home.py:12.

Try: arklight search Pciture
```

`arklight search <name>` (`arklight/cli/search.py`) already does
the real work here -- exact lookup against `SCHEMA` on a hit, and
the existing typo-tolerant ranking pipeline
(`arklight.search.engine`) on a miss, which is precisely the "does
`Picture` take `sources=` or `srcs=`" job that module's own
docstring describes. Rei does not re-implement, call into, or wrap
that pipeline herself -- she has no typo-correction logic of her own
and never guesses a corrected name. The line she prints is a fixed
template with the *literal* offending name substituted in, taken
directly from the same `node.type` (or component name) the
`ValidationError` already carries -- the same "explain compiler
facts, never invent them" boundary the rest of this proposal holds
her to (§4's determinism requirement, and the original concept
sketch's "Rei may not invent" rule this proposal inherits). Compare
`rustc`'s own pattern: a terse diagnostic plus a fixed
`For more information about this error, try `rustc --explain E0308`.`
line -- a pointer to a real tool, not an explanation generated on
the spot.

**This is not Rei becoming a conversational assistant.** She prints
exactly one line, once, using the error's own data; she does not run
`arklight search` for the user, does not show its output inline, does
not answer "why is this wrong," and takes no follow-up input. That
boundary is deliberate and matches this document's own §6 scope
limits below.

**Scope of this pointer, deliberately narrow:** only the SCHEMA-backed
errors above. Validation failures against a *different* registry --
unknown `on_click`/`Action.*` name, an undeclared `Bind`/`State`
target, an unknown modifier -- are not schema-lookup problems, and
`arklight search` doesn't cover them (it reflects `SCHEMA` only, not
`ACTION_REGISTRY`/`BEHAVIOR_REGISTRY`/`PREDICATE_REGISTRY`/
`DERIVATION_REGISTRY`). Rei narrates those failures the same way §3-
§4 already describe, with no tool pointer appended, rather than
printing a command that wouldn't actually help. Extending
`arklight search` itself (or adding an equivalent lookup) to cover
those other registries, so a future version of this pointer could
cover them too, is explicitly out of scope for this proposal -- see
§7.

Also out of scope, for a different reason: `DuplicateComponentError`/
`DuplicateStyleNameError` (`arklight.ir.components`/`arklight.api`,
raised by `register_component`/`register_backend_render`/
`Site.style(...)` on a same-name re-registration without
`allow_redefine=True`). These aren't `ValidationError`s at all, and
they aren't raised from `arklight/ir/validate.py` -- they fire while
the site file's own `component(...)`/`site.style(...)` calls run, which
is *inside* the pipeline's first ("Discovering site...") stage, not
before it. `load_site` re-raises any exception from running the site
file as `SiteLoadError`, which the pipeline turns into a
`CompileError`, so this is an ordinary build failure, not a raw Python
traceback. Under `--narrate` it is therefore narrated like any other
build failure: that stage's line, then `[Rei] Compilation halted.` and
the error text, with no `arklight search` pointer (there is no
`component_name` on it). *Correction, made when `v0.065` shipped: this
paragraph originally claimed such a build "never gets far enough for
`--narrate` to say anything" and "is a plain Python traceback"; that
was wrong about where in the pipeline these errors fire.* Giving
import-time errors their own bespoke narrated treatment, or a pointer,
is still not part of this proposal -- that would be its own proposal,
not an implicit extension of §5.

#### 6. Relationship to Raeliana and Miko

Unchanged from the original concept sketch's separation, restated
briefly since both those assistants are discussed in
`docs/Proposals/ARKLIGHT-ASSISTANT-CLI-PROPOSAL.md`:

- **Raeliana** -- read-only, doc-grounded question answering. Not
  authorized for implementation yet (see that proposal's own status).
- **Miko** -- exploratory, tool-mediated conversation. Staged as
  `v0.079`, not yet built.
- **Rei** -- doesn't converse, isn't asked anything, and isn't
  invoked by name at all from the CLI (`--narrate`/`--verbose` are
  the actual flags; "Rei" is the voice behind `--narrate`'s output,
  the same relationship `docs/README.md`'s Philosophy section has to
  the project as a whole). No shared code, no shared trust model, no
  dependency between any of the three.

#### 7. Explicitly out of scope

Everything the earlier, unfiled draft described beyond §1-§5 above:
a structured compiler event bus or event-ID scheme, a diagnostic
object redesign, `--trace` / machine-readable event output, a
`--plain` sub-mode of `--narrate` (there is exactly one narrate
style; a plainer alternative is just `--verbose` or no flag), an
`arklight explain <event-id>` subcommand, IDE integration, and any
notion of multiple narrator personalities. Also out of scope: any
tool pointer beyond §5's single, fixed
`Try: arklight search <name>` line -- no pointers for
action/behavior/predicate/derivation-registry errors (§5's own scope
note), no other suggested commands for any other failure category,
and no extension of `arklight search` itself to cover those other
registries (that would be its own proposal, on its own merits). None
of this is committed. If any of it is wanted later, it needs its own
proposal, filed and accepted on its own terms -- not treated as an
implicit stage 2 of this one.

#### 8. Open questions for a maintainer

- Exact wording/tone for each stage's narrated sentence(s) -- left to
  implementation, not fixed by this proposal.
- Whether `--narrate` should also cover `arklight pack`/`unpack`/
  `pwa`/`android`/`desktop`'s own build-adjacent output, or stay
  scoped to `arklight build` only for this first landing. This
  proposal assumes `arklight build`-only and leaves the rest for a
  future follow-up.


### Design record: Bind as an action argument (0.06503)

*Graduated from `docs/Proposals/ACTION-VALUE-FROM-STATE-PROPOSAL.md`, retired in commit `1059df1`; recoverable with `git show 1059df1^:docs/Proposals/ACTION-VALUE-FROM-STATE-PROPOSAL.md`.*

#### Status at graduation

Implemented, alpha (`0.06503`). Out-of-band, numbered capability fix per
`docs/Foundational/V1-DEFINITION.md`'s "Issue triage during Alpha"
section -- not a broken promise but a missing one, so it doesn't wait for
whichever milestone is already in flight. Traces to
[`ARKlight-ISSUE-REGISTER.md`](../Proposals/ARKlight-ISSUE-REGISTER.md) #7.

#### The missing capability

The vocabulary can bind an input to state (`bind_value=Bind.model(...)`,
`vdom-6`) and can append to a list (`Action.append(name, value)`), but
`value` was a compile-time literal. Nothing said "pass whatever this state
holds *right now* as the argument," so the conventional
`[type a task] [Add]` control wasn't expressible; the Focus Board
application fell back to quick-add buttons.

`Bind`'s own docstring already promises the reading ("reference a
`State(...)` value from wherever a literal value is accepted"). An action
argument is such a place -- and it was the one that failed worst:
`Action.append("tasks", Bind("draft"))` passed Validation and then died in
the HTML backend with a raw `TypeError: Object of type ARKNode is not JSON
serializable`.

#### Design

**Spelling.** `Bind("draft")` in an argument position. No new public name.

```python
State("draft", "")
State("tasks", [])
Input(bind_value=Bind.model("draft"))
Button("Add", on_click=Action.append("tasks", Bind("draft")))
Watch("tasks", then=Action.reset("draft"))     # clear the input after adding
Repeat("tasks", template=lambda: Text(RepeatItem.value()))
```

The clear-after-add step needs no new construct: `Watch(...)` (`vdom-5`)
already reuses the action dispatcher, and `renderModelBindings` already
syncs state back into the input.

**Wire shape.** `Action.*` converts the `Bind` at construction into the
plain JSON object `{"__state__": "<name>"}`. A plain dict, not a
dataclass, because a dataclass nested in `ActionRef.args` is flattened by
`dataclasses.asdict` during `.arklight` encoding and loses its type tag
(the documented `ItemIndexRef` gap in `arklight/ir/binary.py`). A dict
survives that round trip, `json.dumps` in every serialization site (HTML
`data-ark-action-args`, the `data-ark-watch` blob, `Repeat` template
specs) and needs no per-backend translation. `__state__` is a reserved key.

**Resolution.** At dispatch time, in the browser:
`arklight/backend/js/runtime/action_args.py` swaps each marker for
`store.get(name)` and passes the action fragment a plain args object -- so
`set`/`append` are unchanged and no fragment learns markers exist. Dispatch
time means a `.debounce(...)`d click reads the value when the action
*runs*. The resolver returns a new object because a `Watch(...)`'s parsed
args live for the whole page. It is inlined (one shared source string)
into both `wireClickInterceptor` and `wireWatchers` rather than shipped as
a third top-level function, so each fragment stays self-contained.
No eval, no `new Function`: the name is only ever a store key.

**Validation** (`_validate_action_args`), all build-time:

- the argument must be opted in by `ActionSpec.state_args` -- today only
  `set` and `append`, `value`. `increment`/`decrement`'s `delta` and
  `remove`'s `index` are refused: an input-bound *string* would silently
  concatenate (`0 + "5"` -> `"05"`) or, for `remove`'s strict `!==`,
  silently match nothing;
- the marker must be exactly `{"__state__": <non-empty str>}`; a literal
  dict carrying the reserved key is refused rather than misread;
- the name must be a `State(...)` or `Computed(...)` declared on the page.
  Reading a `Computed` is fine; it is still never an action *target*;
- a leftover `Bind` node in args (an `ActionRef` built by hand) gets a
  pointed error instead of the old raw `TypeError`.

**Component-owned state.** `_rewrite_component_state_refs` renames markers
in action args together with the action's target, so a component's local
`draft` and `items` move to their namespaced page keys as a pair.

#### Known limits (deliberate)

- `Bind.model("draft", debounce=300)` delays the write-back into state, so
  a click inside that window reads the *previous* value. Don't debounce
  the input a submit button reads from.
- Values from an `Input` are strings. That is why numeric actions are not
  opted in.
- Only top-level argument values are read; `Bind` nested inside a list or
  dict argument is not resolved.
- No Enter-to-submit. Keyboard events are outside this fix.
- Not `Action.set_from_input` (`DESIGN-NOTES.md`): that was about binding
  state to `input`/`change` events, which `bind_value=` already covers.

#### Tests

`tests/test_action_value_from_state.py`: API conversion, every validation
rule above, HTML/`Watch`/`Repeat` serialization, `.arklight` round trip,
component-state renaming, `arklight search` output, and two Node-driven
tests that run the real `WIRE_WATCHERS_JS` and `CLICK_INTERCEPTOR_JS`
(each fails if resolution is disabled). Also checked once by hand against
jsdom with a full build: add, add again, input cleared, debounced click.


### Design record: CSP origin injection fix (0.06504)

*Graduated from `docs/Proposals/CSP-TRUSTED-ORIGIN-INJECTION-BUGFIX.md`, retired in commit `1059df1`; recoverable with `git show 1059df1^:docs/Proposals/CSP-TRUSTED-ORIGIN-INJECTION-BUGFIX.md`.*

#### Status at graduation

Implemented, alpha. Out-of-band, numbered bug fix per
`docs/Foundational/V1-DEFINITION.md`'s "Issue triage during Alpha"
section -- a broken contract, not a missing feature, so it doesn't
wait for whichever milestone is already in flight.

#### The broken contract

`arklight/backend/html/csp.py` exists to give every ARKlight-built
site a strict `script-src` -- no `'unsafe-eval'`, no `'unsafe-inline'`
-- and says so directly, twice: in the module's own docstring, and
again in `arklight/api.py`'s `Site.__init__`, where the comment above
`trusted_script_origins` states "there's no kwarg that reintroduces
`'unsafe-eval'` or `'unsafe-inline'`."

That promise wasn't kept. `_render_csp_meta_tag` (`csp.py`) splices
every `trusted_script_origins` entry verbatim, space-separated,
straight into the `script-src` directive's value. The only validation
`Site.__init__` did (`api.py`) was "non-empty string" -- nothing
checked *what* the string contained. Two ways that let the promise
break, both confirmed with a direct repro against `_render_csp_meta_tag`
before the fix:

- `Site(trusted_script_origins=["'unsafe-inline'"])` put
  `'unsafe-inline'` straight into `script-src`, silently undoing the
  entire guarantee this module exists to provide.
- `Site(trusted_script_origins=["https://cdn.example.com; frame-ancestors *"])`
  used the `;` to close `script-src` early and open a brand-new
  `frame-ancestors` directive -- a directive this kwarg was never
  supposed to be able to add at all.

#### Stage 1 -- root cause + fix (this patch)

`Site.__init__` (`arklight/api.py`) now rejects, at `Site()`
construction, any `trusted_script_origins` entry that:

- contains whitespace or a `;` (either splits one entry into what
  renders as multiple `script-src` sources, or terminates the
  directive early and injects an unrelated one), or
- is `'unsafe-inline'`/`'unsafe-eval'` (quoted or not), the two
  keywords this kwarg's own documented contract says can never reach
  `script-src`.

This is a build-time `ValueError`, per this project's fails-loudly-at-
build-time-or-not-at-all rule (`docs/README.md`'s Philosophy section)
-- the bad value is caught at `Site()` construction, not discovered
later as a weakened policy in a real browser. `csp.py` itself is
unchanged: the fix is entirely "never let a bad value reach it" rather
than "sanitize it on the way out," so every existing caller that only
ever passed clean origins sees no behavior change.

#### Stage 2 -- regression tests (this patch)

`tests/test_csp.py` gained five tests: the two injection repros above,
a bare-whitespace two-origins-in-one-string case, and a
same-list-of-clean-origins case confirming the fix doesn't reject
anything legitimate. Full suite: 1502 -> 1507 passing, no existing
test's behavior changed.

#### Stage 3 -- changelog / version-history entry

Not included in this patch -- left for whoever cuts the next numbered
release to fold in alongside its own entry, per this project's
one-entry-per-shipped-version convention (`docs/version history/`,
`CHANGELOG.md`).


### Design record: component call diagnostics (0.06506)

*Graduated from `docs/Proposals/COMPONENT-CALL-DIAGNOSTICS-PROPOSAL.md`, retired in commit `1059df1`; recoverable with `git show 1059df1^:docs/Proposals/COMPONENT-CALL-DIAGNOSTICS-PROPOSAL.md`.*

#### Status at graduation

Implemented, alpha (`0.06506`). Out-of-band, numbered capability fix per
`docs/Foundational/V1-DEFINITION.md`'s "Issue triage during Alpha"
section, the same slot-sharing precedent as `0.0650`-`0.06505`; the
roadmap's `v0.065` is untouched. Traces to
[`ARKlight-ISSUE-REGISTER.md`](../Proposals/ARKlight-ISSUE-REGISTER.md) #5 (positional
component errors leak a raw `TypeError`) and #32 (component API
diagnostics aren't consistently compiler-native). Not a broken promise
but a missing one: `@component`'s own docstring already says a misused
component "fails the build with a clear message instead of a raw Python
`TypeError`", and two boundaries didn't keep it.

#### The gap

`@component` checks props against the `props=` contract at *expansion*
time (`_resolve_props`), and that check is compiler-quality:
`ComponentError` naming the component, the unexpected or missing prop and
the declared ones. But Python gets to a call first, in two places:

1. **The call site.** A component's call-site marker was declared
   `marker(**call_props)`, so `Stat("a", "b")` never reached ARKlight's
   own checks. Python refused it with `Stat() takes 0 positional
   arguments but 2 were given`: true about Python, silent about the
   actual rule (props are keyword-only) and about what `Stat` accepts.
2. **The render function.** Expansion calls `render_fn(**resolved_props)`,
   where `resolved_props` holds exactly the keys `props=` declares. If
   `props=` names a prop the function has no parameter for, or the
   function has a required parameter `props=` doesn't declare, the call
   raised a raw `TypeError` from inside the expansion pass, with no
   mention of `props=`.

Reproduced first, on `alpha` at `0.06505`:

```python
@component(props={"label": Prop(), "value": Prop(default=0)})
def Stat(label, value=0): ...

Stat("a", "b")   # TypeError: Stat() takes 0 positional arguments but 2 were given
```

Through `compile_site_file` that surfaced as `Error while building
page(s): Stat() takes 0 positional arguments but 2 were given`, with no
file or line.

#### Design

**Positional calls.** The marker now accepts `*args` only so a positional
call reaches ARKlight's own check, then raises `ComponentError` (already
the type every other component misuse raises, and already wrapped into
`CompileError` by the pipeline). The message names the component, the
argument count, the rule (keyword props only), the declared props, a
by-name example built from them, and a note that positional *children*
have no equivalent on a user-defined component. It also carries the
offending call's `file:line`, read from the caller's frame, so it points
into the user's own site file. A component that declares no props says
so ("takes no arguments at all"); one called with more arguments than it
has props says how many it declares.

```text
Component 'Stat' was called with 2 positional arguments, but user-defined
components accept keyword props only. Declared props: ['label', 'value'].
Pass each value by name instead, e.g. Stat(label=..., value=...).
Positional children are not supported on a user-defined component; pass
content through a declared prop. (called at site.py:12)
```

**Props vs. signature.** Expansion, and a `mode="registry"` backend
override's dispatch, now go through `call_render_fn`, which runs
`inspect.Signature.bind(**resolved_props)` first. A binding failure
becomes a `ComponentError` naming the component, Python's own binding
reason, the declared props and the function's parameters, and stating the
rule (every declared prop is passed by keyword, so each must be a
parameter or the function must take `**kwargs`, and every required
parameter must be declared).

Why bind-checking is safe: `bind` never runs the function, and because
`resolved_props` holds exactly the declared props, every call it rejects
was already certain to raise `TypeError`. It cannot reject a working
component. Errors raised *inside* the render function are never
rewritten. A callable `inspect.signature` can't introspect is called
unchecked, as before.

**Why at call time and not registration.** Checking `props=` against the
signature in `@component(...)` would fail a broken component at import
even if nothing ever uses it, which changes behavior for existing
projects. Checking at use fails exactly the builds that were already
going to fail, only with a better message.

#### Behavior changes

- A positional component call now raises `ComponentError` (a
  `RuntimeError`), not `TypeError`. Nothing in the tree caught the old
  `TypeError`; anything outside it that did should catch `ComponentError`.
- A `props=`/signature mismatch now raises `ComponentError` from the
  expansion pass rather than `TypeError`.
- Valid components, valid calls and every build that succeeded before are
  unchanged.

#### Not done, on purpose

- **Positional children for components.** Deliberately not made to work.
  It would need a declared "children" prop and a spelling for it, which
  is a design question, not a diagnostic. The message says they're
  unsupported.
- **Auto-mapping positional arguments onto props.** The error suggests the
  keyword form instead. Order-based matching would make `props=`'s
  declaration order part of the public contract.
- **Type-checking the values of ARKlight's built-in components' misuse.**
  Only user-defined components are in scope.
- **A registration-time signature audit** (see above).

#### Verification

`tests/test_component_call_diagnostics.py` (19 tests): message contents,
singular/plural, no-props and too-many-args cases, unchanged keyword
calls, the call-site location through `compile_site_file`, mismatch in
both directions, `**kwargs` and defaulted extras still accepted, a
`TypeError` raised in the function body left alone, `mode="registry"`
components, and a backend override whose signature disagrees with its
component's `props=`.


### Design record: Provider SDK (v0.065-v0.070)

*Graduated from `docs/Proposals/PROVIDER-SDK-PROPOSAL.md`, retired
alongside `docs/Implementation/PROVIDER-SDK-ADDENDUM.md` in the commit
that shipped stage 6 of 6; recoverable with
`git show HEAD~1:docs/Proposals/PROVIDER-SDK-PROPOSAL.md` from this
commit's parent.*

#### Status at graduation

**Accepted -- staged as a six-rung ladder, `v0.065`-`v0.070`, one stage
per version. All six stages now SHIPPED**, closing the ladder:
`0.06514` (stage 1, the contract), `0.06516` (stage 2, IR threading +
validation), `0.06518` (stage 3, `window.ARKLIGHT_PROVIDER`),
`0.06613` (stage 4, `Page(scripts=[...])`), `0.06614` (stage 5,
`arklight search` integration), `0.06616` (stage 6, capability
vocabulary finalized + the `custom:` escape hatch). Unlike the shorter
entries elsewhere in this section, `Provider`'s content did not move
into this file directly -- it graduated into its own standalone
settled design record, the same pattern `PLATFORM-APIS.md` and
`ACC-CAPABILITIES.md` already use for a substantial enough surface:

**[`docs/Foundational/PROVIDER-SDK.md`](./PROVIDER-SDK.md)** -- the
full contract, the finalized capability vocabulary and its `custom:`
escape hatch, external script loading, experimental gating, everything
explicitly out of scope, and why a live network call to a third-party
service falls outside "Compiler First" the same way any other runtime
delegation boundary does.

This entry exists so `grep -rn PROVIDER-SDK-PROPOSAL .` and
`grep -rn PROVIDER-SDK-ADDENDUM .` both still land here, and so the
graduation itself -- not just the design -- has a recorded trail, per
this section's own header note above.


### Design record: Markdown as first-class content

*Graduated from `docs/Proposals/MARKDOWN-CONTENT-PROPOSAL.md`, retired
once its ten-stage implementation ladder shipped in full; recoverable
from version control history.*

#### Status at graduation

**Accepted -- shipped in full as a ten-stage ladder (`M1`-`M10`),
unreleased on `alpha`; no version slot assigned yet (one will be
chosen when a release actually bundles this work).** Originally
accepted as a seven-rung ladder (`M1`-`M7`); `M6`/`M8` (style hooks on
Markdown-sourced nodes, and a `markdown-production` visibility file
for them) and `M9` (automatic nav/footer/SEO defaults) were inserted
as the ladder grew, and `M10` (docs/tests rollup) closed it out -- see
`CHANGELOG.md`'s `M1`-`M10` entries for the stage-by-stage technical
record (modules touched, exit tests, decisions made at each rung) and
`docs/Foundational/AUTHORING-GUIDE.md`'s "Markdown-authored content"
section for the current, user-facing behavior. The content below is
left as filed -- it's the design record this proposal was accepted on
-- and is not rewritten to reflect what actually shipped; every open
question it raised was settled during implementation, each at the
stage noted:

- **Q1** (where filesystem discovery lives) -- settled at `M3`: a
  sibling stage in `arklight/compiler/pipeline.py`, run before
  `arklight.parser.discover`'s existing AST-only scan, leaving that
  scan's own invariant untouched.
- **Q2** (what triggers discovery) -- settled at `M3`, then tightened
  at `M10`: a `content/` directory holding `.md` files *and*
  `# include <markdown.ARKlight>` present in the entry file's own
  preamble.
- **Q3** (front matter format) -- settled at `M1`: a restricted,
  standard-library-only `key: value` reader, not full YAML.
- **Q4** (raw-HTML policy) -- settled at `M2`: escaped to visible
  text, not stripped and not allow-listed.
- **Q5** (`dark`'s ground color) -- settled at `M7`: `#16140f`,
  confirmed at implementation time against WCAG AA for body text.
- **Q6** (duplicate-route collisions) -- settled at `M3`: a build
  error naming both sources.
- **Q7** (`markdown-production`'s mixed `pages/`+`content/` layout) --
  settled at `M5`: mixing is the intended steady state, with `M3`'s
  collision check as the guard rail that makes it safe.

`M9`'s own nav/footer/SEO override/opt-out surface is explicitly out
of scope of this ladder and remains an unscheduled future follow-up,
not tracked by a stage number here.

**Origin:** a `site.py` sketch pitching Markdown pages discovered from
a `content/` directory, written to the same `@site.page(...)` mental
model ARKlight already uses, with header/footer/nav/theme "built in"
and no styling configuration required by default.

#### What is already settled (context, not part of this proposal)

- **Discovery is AST-only and entry-file-only.** `arklight.parser.
  discover` parses the entry file's source with `ast.parse`, before
  any user code runs, and looks for `Site()` and literal
  `@<site_var>.page("/route")` decorator shapes (see the
  `arklight-skill-collections` gotchas #2 and #3). Nothing about
  *filesystem* discovery -- scanning `content/` for `.md` files -- exists
  today; every route currently comes from a decorator in the entry
  file itself.
- **The IR already has the vocabulary this needs.** `arklight.api`
  exposes `Heading`, `Text`, `Strong`, `Em`, `Link`, `Image`, `Picture`,
  `List`/`Item`, `OrderedList`, `Pre`, `Code`, `Blockquote`,
  `HorizontalRule`, `Table`/`TableHead`/`TableBody`/`TableRow`/
  `TableHeaderCell`/`TableCell`, `Video`, `Audio`, and the semantic
  shell pieces (`Header`, `Footer`, `Nav`, `Main`, `Article`,
  `Section`) as plain `node("...")` wrappers over `ARKNode` (see
  `arklight.ast.nodes`), validated against `arklight.ir.schema.SCHEMA`.
  Every construct this proposal needs to render already has a
  destination node; none of it requires a new component.
- **A Markdown parser already exists in this tree.**
  `arklight/cli/mdrender.py` is a vendored, dependency-free Markdown
  reader, written because ARKlight ships zero runtime dependencies on
  principle (no `[project.dependencies]` in `pyproject.toml`, per that
  module's own docstring). It already handles ATX headings, bold/
  italic, inline code, fenced code blocks, blockquotes, bullet/
  numbered lists, horizontal rules, links, and pipe tables -- today it
  reflows all of that to ANSI terminal text for `arklight search
  --retrieve-doc`, not to IR nodes. The *parsing* half of this
  proposal is substantially "point that recognizer at
  `arklight.ir.components` instead of at an ANSI string buffer," not
  "write a Markdown parser from nothing."
- **`arklight new` already has a two-template split.** `arklight.cli.
  scaffold` turns one of `arklight.cli.templates.TEMPLATES`
  (`simple`, `production`, defined in `arklight/cli/templates/
  simple.py` and `production.py`) into a written project directory.
  Adding layouts to this proposal is extending an existing registry,
  not inventing scaffolding from scratch.
- **The compiler pipeline has named stages already**, per
  `arklight/compiler/pipeline.py`'s own module docstring:
  `Python Source -> Python AST -> ... -> IR -> backends`. `arklight.
  compiler.asset_check` and `arklight.compiler.link_check` already
  validate local references and report unresolved ones; `arklight.ir.
  validate` is the only place IR-shape errors are raised today.

#### The proposal, as stated

Add Markdown as a first-class authoring format. Markdown content
compiles to static HTML through ARKlight's existing compiler pipeline
-- the same `IR -> backends` stage every `Page(...)`-returning Python
function already goes through -- without requiring the author to write
Python components, HTML, or CSS for an ordinary content page.

##### Project layouts

A new `markdown` family alongside the existing `simple`/`production`
split in `arklight.cli.templates.TEMPLATES`, with two layouts of its
own:

- **`markdown-simple`**: `site.py`, `content/`, `assets/`.
- **`markdown-production`**: `site.py`, `components/`, `pages/`,
  `content/`, `assets/`.

Both share one content frontend and one compiler pipeline -- there is
no second build path. `simple` and `production` are unchanged; a
project that never puts anything under `content/` never touches any of
this.

##### Authoring

Markdown files live under `content/`. `site.py` keeps doing what it
already does: site identity, navigation, footer, and presentation are
still ordinary `Site(...)` configuration, exactly like today.

What's new is a discovery step that walks `content/` for `.md` files
and derives a route and a nav-label default for each one from its path
(`content/guide.md` -> `/guide`, `content/index.md` -> `/`), the same
way `arklight.parser.discover` derives today's routes from decorator
syntax -- except this scan runs against the filesystem, at build time,
not against the entry file's AST. Precedence, high to low:

1. Explicit `site.py` configuration for that route.
2. The document's own front matter.
3. The filename-derived default.

Optional YAML-ish front matter at the top of a file sets `title`,
`description`, `route` (an override for the filename-derived one), and
`draft` (excluded from the build when true):

```markdown
---
title: Getting Started
route: /guide
draft: false
---

# Getting Started
...
```

##### Markdown support

Standard constructs, each mapped onto an existing IR node -- no new
schema entries for any of these:

| Markdown | IR node(s) |
| --- | --- |
| `#` ... `######` | `Heading(level=1..6)` |
| paragraph | `Text` |
| `**bold**`, `*italic*` | `Strong`, `Em` |
| `[text](url)` | `Link` |
| `- item` / `1. item` | `List`/`Item`, `OrderedList`/`Item` |
| `![alt](src)` | `Image` (local `src` resolved against `assets/`) |
| ` ```lang `  fenced block | `Pre(Code(...))` |
| `> quote` | `Blockquote` |
| `\| a \| b \|` tables | `Table`/`TableHead`/`TableBody`/`TableRow`/`TableHeaderCell`/`TableCell` |
| `---` | `HorizontalRule` |

Local references (a relative image `src`, a relative link `href`) are
resolved during the build against `assets/` and the discovered route
table, through the same `asset_check`/`link_check` machinery that
already walks Python-authored pages -- a broken Markdown image
reference should fail the build exactly the way
`Link(href="/typo")` already does, not silently emit a dead link.
Missing assets, invalid front matter, and duplicate routes (two
sources claiming the same path -- a Markdown file and a `@site.page`
decorator, or two Markdown files after front-matter overrides) are
diagnostics, not warnings: actionable, with a file and a line where
that's meaningful, the same register the table in the skill's
"Debugging checklist" is written in.

##### Compilation

```
Markdown (content/*.md)
    -> Parse (recognizer extracted/adapted from arklight.cli.mdrender)
    -> ARKNode tree, built from arklight.api's existing components
    -> arklight.ir (the same schema + validate + normalize + build stages every page already goes through)
    -> arklight.backend (html/css/js, unchanged)
    -> Static output
```

No separate HTML renderer, no duplicate compiler pipeline, no
browser-side Markdown runtime. Parsing happens once, at build time, on
the machine running `arklight build` -- the output is static HTML like
everything else ARKlight produces, and a visitor's browser never sees
Markdown source or a Markdown parser. Where `mdrender.py`'s current
recognizer is reusable as-is (headings, emphasis, fenced code, lists,
links, tables, rules) it is adapted rather than rewritten; the IR
schema is extended only where Markdown needs something the ANSI
renderer never had to represent (front matter, in particular, which
has no terminal-rendering analog).

##### Presentation

Three built-in presets, selected in `site.py`, no custom CSS required
for any of them:

- **`light`**: clean, general-purpose presentation -- ARKlight's
  existing default stylesheet posture (`arklight.backend.css.
  base_stylesheet.BASE_CSS_BODY`), tuned for a content site rather
  than restyled from scratch.
- **`dark`**: modeled directly on the palette `arklight/cli/
  mdrender.py` already ships for ANSI terminal output, not a new color
  story -- the same warm clay/terracotta accent on a neutral dark
  ground: `#cc785c` (the module's heading-1 / bullet / table-header
  clay, `\x1b[38;2;204;120;92m`) as the primary accent and link color,
  `#c4946b` (heading-2 warm tan) and `#a69780` (heading-3 muted taupe,
  also the blockquote color) for secondary text, `#d6a373` for inline
  code, `#828282` for table borders/rules, against a near-black,
  warm-tinted background rather than a pure `#000` -- so a reader who
  knows ARKlight's docs from the terminal sees the same palette on the
  web.
- **`reading`**: warm colors, a restrained interface, and typography
  sized for long-form content (a narrower measure, larger line-height)
  -- its own design, not modeled on anything that exists today.

All three share one semantic structure and ARKlight's existing
intrinsic layout system (`arklight/backend/css`) -- no second layout
engine, no preset-specific breakpoint rules. Navigation, the page
shell, and the footer derive from `site.py` configuration and the
discovered `content/` tree, exactly as `nav()` is hand-written in
today's `simple` template (`arklight/cli/templates/simple.py`) --
except generated rather than hand-written, with the same places open
for a user to override the generated default.

##### Constraints

- Existing Python authoring and compiler behavior is unchanged. A
  `simple`/`production` project with no `content/` directory never
  invokes any of this.
- No Node.js or npm -- consistent with `mdrender.py`'s own
  zero-runtime-dependency rule.
- Markdown is content, never executable source -- no inline script
  execution, no arbitrary HTML passthrough by default.
- A raw-HTML security policy is defined and enforced: raw HTML blocks
  embedded in a Markdown file (an explicit non-goal to render as
  arbitrary trusted HTML) are either stripped, escaped, or routed
  through a narrow allow-listed subset -- which of the three is an open
  question below, not settled by this proposal.
- Builds stay deterministic; routes and local references are
  validated the same way Python-authored pages already are.
- Advanced customization stays inside existing ARKlight APIs
  (`Site(...)` kwargs, `site.style(...)`/`site.style_selector(...)`,
  the registered experimental features in `arklight/experimental.py`)
  -- no new escape hatch invented just for Markdown.
- **User-defined styling is out of scope for this version.** The three
  presets are the whole surface this proposal promises: no per-site
  custom CSS injection point for Markdown content, no preset
  extension API, no fourth preset. That is a later proposal's problem,
  not this one's -- scope creep here is the thing most likely to sink
  it.

#### Acceptance criteria

1. Both layouts (`markdown-simple`, `markdown-production`) build
   successfully from a fresh `arklight new` scaffold.
2. Markdown pages compile through the existing `IR -> backend`
   pipeline -- no second renderer runs in production output.
3. Every construct in the Markdown-support table above renders
   correctly.
4. Navigation, footer, and preset are configurable through `site.py`.
5. All three presets (`light`, `dark`, `reading`) work with zero
   custom CSS.
6. Local assets (images, fenced-block-adjacent files) resolve
   correctly in generated output, and a missing one fails the build
   with an actionable diagnostic.
7. Invalid content -- bad front matter, a duplicate route, a missing
   asset -- produces a diagnostic, not a silent gap or a crash with a
   bare traceback.
8. Existing Python-authored `simple`/`production` projects are
   unaffected: no behavior change with no `content/` directory
   present.

#### Open questions

**Q1. Where does filesystem discovery live relative to
`arklight.parser.discover`?** Today's discovery is AST-only, against
the entry file, before user code runs (gotcha #3 territory). Scanning
`content/` is a different kind of discovery -- against the filesystem,
and it has to happen *before* IR build but doesn't need `ast.parse` at
all. Does it become a sibling stage in `arklight/compiler/pipeline.py`,
or a preprocessing step that runs before `load_site` and hands
`discover` a synthesized set of pages?

**Q2. What exactly triggers Markdown discovery?** Presence of a
`content/` directory next to `site.py`, an explicit
`site.markdown_dir(...)`-style call, or something declared in
`arklight.config.py`? The sketch that prompted this proposal used
bare `@site.markdown("/route")` decorators mapping routes to specific
files -- that's a third option (explicit per-file registration, no
directory scan at all) worth weighing against directory discovery:
explicit registration keeps `discover`'s "AST-only, entry-file-only"
invariant perfectly intact at the cost of writing one line per page,
exactly the manual step this proposal is otherwise trying to remove.

**Q3. Front matter format.** "YAML-ish" is a placeholder, not a
decision -- full YAML pulls in a parser this project has deliberately
avoided everywhere else (`mdrender.py`'s own stated reason for not
taking a Markdown dependency applies here too). A restricted
`key: value` subset, parsed with the standard library, is the more
consistent choice; whether it is permissive enough for real use needs
checking against whatever front matter actual users write.

**Q4. The raw-HTML security policy's actual shape.** "Define and
enforce" is a constraint, not a design. Three real options: strip raw
HTML entirely, escape it to visible text, or allow a narrow tag
allow-list (closer to what GitHub-flavored Markdown does). This
interacts with ARKlight's no-`eval`/no-arbitrary-JS stance
(`docs/Foundational/`, the experimental-features table in the
`arklight-skill-collections` skill) closely enough that it probably
needs its own short decision record rather than a paragraph buried
here.

**Q5. `dark`'s exact ground color.** The accent and text colors above
come directly off `mdrender.py`'s `_HEADING_COLORS`/`_CODE_COLOR`/
etc. The background itself has no terminal analog (a terminal's
background is whatever the user's terminal theme already is) --
"near-black, warm-tinted" is a placeholder description, not a chosen
hex value, and should be picked to keep the clay/tan/taupe accents at
a comfortable contrast ratio rather than copied from the terminal
palette by accident.

**Q6. Duplicate-route collision between a Markdown page and a
`@site.page(...)` route.** Build error, or does one take precedence?
Given `discover`'s existing "no pages registered" / collision-shaped
errors, an error is the more consistent answer, but this proposal
doesn't settle it.

**Q7. `production`'s `pages/` vs. `content/`.** `markdown-production`
lists both `pages/` (presumably Python-authored pages, per today's
`production` template) and `content/` (Markdown). Is mixing the two
in one project the intended steady state, or is `markdown-production`
meant for Markdown-only projects that happen to want the
`components/`-split layout? If mixed, Q6's collision rule is load-
bearing, not an edge case.

#### If accepted -- a sketch, not a commitment

- A Markdown-to-IR module, built by extracting and adapting
  `arklight/cli/mdrender.py`'s recognizers to target
  `arklight.ir.components`/`arklight.api` node construction instead of
  ANSI strings -- `mdrender.py` itself stays as-is for
  `arklight search --retrieve-doc`, which still wants terminal output,
  not IR.
- Front-matter parsing, kept inside the Python standard library per
  Q3.
- A discovery step per Q1/Q2's answer, feeding synthesized pages into
  the same `IR -> backend` stages every page already goes through.
- `markdown-simple`/`markdown-production` entries in
  `arklight.cli.templates.TEMPLATES`, following `simple.py`/
  `production.py`'s existing `build(name) -> dict[str, str]` shape.
- `light`/`dark`/`reading` as preset stylesheets layered on
  `arklight.backend.css`'s existing intrinsic layout system -- no new
  layout engine, no breakpoint rules beyond what already exists.
- The raw-HTML policy from Q4, enforced in whichever IR-build stage
  ends up owning it, with a short decision record of its own.
- `AUTHORING-GUIDE.md` and tests, following the pattern the Markdown-
  support proposal pointed at for the preamble work. Nothing staged;
  this would graduate to `docs/Foundational/`/`docs/Implementation/`
  only once accepted, per `docs/Proposals/README.md`'s own graduation
  path.

#### Not in scope

- User-defined/custom styling for Markdown content, or a fourth preset
  -- explicitly deferred, not promised by this version (see
  Constraints).
- MDX, embedded component invocation inside Markdown, or any authoring
  mode that makes Markdown executable -- Markdown stays content, never
  source, per the Constraints above.
- Changes to `simple`/`production` (the existing, non-Markdown
  templates) beyond the registry gaining two new siblings.
- A general raw-HTML-passthrough escape hatch beyond whatever Q4
  settles on.

### Design record: JS vocabulary ladder (v0.061-v0.070)

*Graduated from `docs/Implementation/JS-VOCABULARY-ADDENDUM-v0.070.md`,
retired once all ten stages shipped; recoverable with
`git show HEAD~1:docs/Implementation/JS-VOCABULARY-ADDENDUM-v0.070.md`
from this commit's parent.*

#### Status at graduation

**DONE -- all ten stages (`v0.061`-`v0.070`) shipped**, closing with the
capstone (`pluralize` + `random_int`) as `v0.070`. The source proposal is
still [`docs/Proposals/JS-VOCABULARY-EXPANSION-PROPOSAL.md`](../Proposals/JS-VOCABULARY-EXPANSION-PROPOSAL.md);
Tier 3 was later accepted separately and is staged in
[`docs/Implementation/JS-VOCABULARY-ADDENDUM-v0.072.md`](../Implementation/JS-VOCABULARY-ADDENDUM-v0.072.md).

This entry keeps the part of the ladder that
`docs/version history/v0.061.md` through `v0.070.md` and `CHANGELOG.md`
do not carry -- the scope filter, why the ladder was ordered the way it
was, and the two design exceptions. The per-rung entry lists (which
derivations/predicates each version added) are not repeated: they live
in those version-history files, which were updated to the shipped
behavior as each stage landed.

#### Slot sharing

Two other, independently accepted pieces of work shared slots in this
range rather than getting their own: `v0.064` also carried
`arklight search --retrieve-doc` (see
[the design record above](#design-record-search-retrieve-doc-mode-v0064)),
and `v0.065`-`v0.070` also carried `Provider`'s six-rung ladder (see
[`PROVIDER-SDK.md`](./PROVIDER-SDK.md)). Neither changed this ladder's
scope or ordering -- unrelated work that happened to land in the same
milestone slots, the same precedent `v0.041` already set.

#### Scope filter: what was in the ladder, and what wasn't

Every rung was a pure registry-fragment addition: one new file (`NAME` +
`JS_FRAGMENT`, mirroring `sum.py`/`compare.py`'s existing shape) plus one
registry line in `DERIVATION_REGISTRY`, `PREDICATE_REGISTRY`,
`BEHAVIOR_REGISTRY`, or `MODIFIER_REGISTRY` -- never a new IR node, never
a parser, never anything that touches `eval`/`new Function`. That was the
acceptance test the ladder applied to the source proposal:

- **In scope:** the proposal's Tier 1 (trivial gaps), Tier 2 (small new
  runtime primitives), and all of §6 (the exhaustive scalar
  derivation/predicate catalog, including §6.5's cross-language
  additions) -- everything that's genuinely *vocabulary*, addressable by
  adding registry entries to the existing four registries.
- **Out of scope, on purpose:** the proposal's Tier 3 (client-side data
  fetch, reorderable lists, sort/filter, file-upload preview -- each
  needs a new IR node type, schema, and validation, the size of
  `Repeat`/`Show` when those landed) and Tier 4 (general expressions,
  WebSocket/SSE as an authored primitive, IndexedDB, client-side secrets
  -- each either reopens the `eval`-shaped non-goal or is a new
  subsystem, not a fragment). Nothing in this ladder authorized work on
  either; Tier 3 was later accepted on its own (see above), Tier 4 stays
  unaccepted.

#### Why ten versions, not one -- and why in this order

ARKlight already had direct precedent for landing one capability as many
small, independently shippable stages rather than one release: `v0.054`
(JS backend reactive core) landed as 8 `vdom-N` stages, and `v0.060`
(user-defined components) landed as 5 `stage0`-`stage4` stages, each
rolled up into a single milestone summary only after every stage in it
had actually shipped. The ladder followed the same shape, ordered
**easiest to not-so-easy**:

1. Genuinely one-hour, one-file additions first (`v0.061`-`v0.062`).
2. Small new runtime modules next (`v0.063`).
3. The large-but-uniform scalar-derivation catalog, split by category so
   each stage stayed reviewable (`v0.064`-`v0.067`).
4. Cross-language additions JS has no built-in equivalent for at all,
   which needed a little more judgment about naming/edge cases
   (`v0.068`-`v0.069`).
5. The two entries that needed an explicit design exception, last, so
   review attention was concentrated where it was actually needed
   (`v0.070`).

| Stage | Covers | Shipped as |
| --- | --- | --- |
| `v0.061` | Math siblings (`subtract`/`divide`/`min`/`max`) | `v0.061` |
| `v0.062` | String-casing sibling + comparison predicates | `v0.062` |
| `v0.063` | Small new runtime primitives | `v0.063` |
| `v0.064` | Math derivations catalog | `0.06509` |
| `v0.065` | String derivations catalog | `0.06513` |
| `v0.066` | Predicates catalog | `0.06517` |
| `v0.067` | List-scalar derivations catalog | `0.06612` |
| `v0.068` | Cross-language numeric batteries | `0.068` |
| `v0.069` | Cross-language formatting/case batteries | `0.06615` |
| `v0.070` | Capstone: `pluralize` + `random_int` | `v0.070` |

#### The two design-exception entries

Two entries in scope by the filter above still needed an explicit design
exception before they could ship as written, and were placed last for
exactly that reason, not because they were large.

- **`random_int`** isn't a pure function of its inputs, which breaks the
  "server-rendered `Bind` text agrees with the client recompute"
  invariant `sum.py`'s docstring calls out. It shipped with an explicit
  written exception: excluded from build-time pre-rendering entirely,
  always resolved client-side only, documented in the fragment's own
  docstring so a future contributor doesn't assume it follows `sum.py`'s
  usual dual-implementation shape. It is also the one `kind` in the whole
  catalog that reads zero state names -- the owning `Computed(...)`'s
  `deps=(...)` (still required non-empty) names whatever should trigger a
  re-roll, entirely independent of what the derivation itself reads.
  Build time pre-fills `min` as a placeholder; `recomputeAll()`
  overwrites it with a real roll at construction, before the first paint.
  `arklight/backend/js/derivations/random_int.py`.
- **`pluralize`** needs an irregular-word table, not a suffix rule, so
  its first cut shipped as "regular plurals only, documented as such"
  rather than pretending to be exhaustive: a small irregular-noun table
  plus a documented regular-plural-only fallback (`+s`/`+es`). Reads an
  ordered pair (word, count); `count == 1` returns the word unchanged,
  everything else pluralizes it.
  `arklight/backend/js/derivations/pluralize.py`, mirrored at build time
  by `arklight/ir/js_string.py`'s `js_pluralize`.

Both shipped together as `v0.070`, closing the ladder.


### Design record: `ScriptExtension` syntax check (unreleased, `alpha`)

*Graduated from `docs/Implementation/SCRIPT-EXTENSION-SYNTAX-CHECK-BUGFIX.md`,
retired once the fix was implemented and verified; recoverable with
`git show HEAD~1:docs/Implementation/SCRIPT-EXTENSION-SYNTAX-CHECK-BUGFIX.md`
from this commit's parent.*

#### Status at graduation

**Implemented -- shipped, unreleased on `alpha`; no version slot assigned
yet.** The files-changed table, test inventory and verification record
that closed the original document moved to `CHANGELOG.md`'s
`ScriptExtension` syntax-check entry; the user-facing behavior is in
`docs/Foundational/EXPERIMENTAL-APIS.md`. What follows is the reasoning
the changelog does not carry, kept as filed -- in particular why plain
`node --check` is the wrong gate.

#### 1. The bug

`ScriptExtension.lower()` strips the `<script>` wrapper and `register()`
appends the resulting text to `arklight.js`. Nothing parses it. A typo --
an unclosed brace, a stray `}` -- compiles cleanly and ships.

The failure is not local. `arklight.js` is the single runtime every page
loads (`<script src="arklight.js" defer>`), so one syntax error in an
extension makes the browser reject the *whole file*: nav highlighting,
actions, state, every behavior -- not just the extension -- stops
working, with the only symptom a console error in production. The
experimental banner said as much ("no guarantee it's even syntactically
valid"), but a documented hazard that a one-line check can catch is a
bug, not a feature.

Reproduction (before the fix):

```python
class Analytics(ScriptExtension):
    script = "<script>document.addEventListener('click', (e) => {</script>"

site.register_script_extension(Analytics)   # no error
build("site.py", "out/")                    # no error; out/arklight.js is dead
```

#### 2. Why the obvious fix (`node --check`) is itself wrong

The first instinct -- shell out to `node --check` on the lowered JS --
passes the bug's own reproduction but is the wrong gate. The reason is in
how Node implements it. All references below are to `nodejs/node` at
`1c90519c` (shallow clone, `main`).

##### 2.1 What `node --check` actually does

- `--check` / `-c` sets `syntax_check_only` (`src/node_options.cc`);
  `src/node.cc:387-388` then dispatches to
  `internal/main/check_syntax` instead of running the file.
- `lib/internal/main/check_syntax.js` does **not** parse the file as a
  classic script. `checkSyntax()` (line 59) first decides a *format*:
  - For a file, `defaultGetFormat()` (lines 64-67) looks at the extension
    and the **nearest `package.json` `"type"`**.
  - If that yields no format -- a `.js` file with no `"type"` -- it falls
    back to `containsModuleSyntax(source, filename)` (lines 75-80), a
    sniff for `import`/`export`/top-level `await`; if found, the file is
    parsed as an **ES module** (`new ModuleWrap(...)`, line 84).
  - Otherwise it calls `wrapSafe(...)` (line 88), which reaches
    `compileFunctionForCJSLoader` (`lib/internal/modules/cjs/loader.js`
    line 1900; C++ at `src/node_contextify.cc:1649`). That compiles the
    source as the **body of a function** -- the CommonJS module wrapper.

So `node --check file.js` parses as *CommonJS-function-body or ESM*,
chosen by environment. A browser loading `<script src=... defer>` (no
`type="module"`) parses as a **classic script**. Those are three
different grammars.

##### 2.2 The mismatch, measured

Same Node (v22), same V8, run against the cases that differ. `OK` = parse
accepted. The last column is the grammar a browser actually applies.

| Source                         | `node --check` | `--check` + nearby `package.json` `"type":"module"` | classic script (browser) |
|--------------------------------|:--------------:|:---------------------------------------------------:|:------------------------:|
| valid classic JS               | OK  | OK  | OK  |
| unbalanced brace               | ERR | ERR | ERR |
| `export const a = 1;`          | **OK** | **OK** | ERR |
| `import x from 'y';`           | **OK** | **OK** | ERR |
| top-level `await fetch(...)`   | **OK** | **OK** | ERR |
| top-level `return;`            | **OK** | ERR | ERR |
| `new.target` at top level      | **OK** | ERR | ERR |
| `with (Math) { ... }`          | OK  | **ERR** | OK  |
| `var await = 1;`               | OK  | **ERR** | OK  |

Two distinct failure modes:

1. **False negatives (the dangerous one).** `export`, `import`,
   top-level `await`, top-level `return` and `new.target` all pass
   `node --check` and are all fatal in the browser. A developer pasting
   a snippet from a module or a Node script -- the most likely source of
   a hand-written extension -- gets a green build and a dead site, which
   is exactly the bug we set out to fix.
2. **False positives, environment-dependent.** Whether a valid sloppy
   classic script is rejected depends on a `package.json` near the
   checked file. `with` and `var await` are valid in a classic script
   and invalid in a module, so the gate can fail a correct extension
   based on directory layout the user never chose.

A gate that disagrees with the real consumer in both directions is
worse than no gate on the false-negative side, because it manufactures
confidence.

#### 3. The fix

##### 3.1 Parse with the right goal

Use the same V8 parser Node exposes, but request the classic-script
goal directly via `vm.Script`, which compiles without executing and
never consults `package.json`:

```js
const vm = require('vm'), fs = require('fs');
new vm.Script(fs.readFileSync(process.argv[1], 'utf8'),
              { filename: process.argv[1] });
```

invoked as `node -e <program> -- <tempfile>`. (`--eval` and `--check`
are mutually exclusive in Node -- `src/node_options.cc:315` -- which is a
second, minor reason the literal flag could not simply be combined with
anything else.) The table's last column is this check's behavior: it
agrees with the browser on every row.

##### 3.2 Check at two points

`check_js_syntax(js, *, label)` is called:

1. **At `register()`**, on the lowered fragment alone. Fails fast, and
   the error names the extension and uses the line numbers of the JS the
   author actually wrote. Nothing is half-registered: a failure leaves
   `site.raw_postprocessors` and `site.experimental_usages` untouched.
2. **At compile time**, inside the registered postprocessor, on the
   fully combined `arklight.js`. This catches a fragment that parses
   fine alone but breaks the file once appended -- e.g. a top-level
   `const` that collides with one already in the runtime is a
   redeclaration `SyntaxError` only in the combined text. It surfaces
   through the existing `raw postprocess function #N raised an error`
   `CompileError` path in `arklight/compiler/pipeline.py`, before any
   file is written.

##### 3.3 Never block on tooling, always block on real errors

`check_js_syntax` returns `True` (parsed), `False` (could not check) or
raises `ScriptExtensionError` (genuine `SyntaxError`).

- **No `node` on PATH, process fails to start, timeout (15 s), or a
  non-`SyntaxError` failure** -> returns `False`; `register()` emits one
  warning ("JS syntax was NOT checked") and the build continues. This
  mirrors the module's existing posture for the `#include` marker: a
  missing prerequisite is a louder warning, never a hard stop, so ARKlight
  does not gain a Node dependency.
- **A real `SyntaxError`** -> `ScriptExtensionError` with Node's
  diagnostic (file:line, source line, caret, message). The temp-file path
  is replaced with `<ExtensionName>.script`, and Node's internal stack
  frames (`at wrapSafe (node:internal/...)`) and version footer are
  stripped -- noise to someone fixing a typo.
- **Opt-out:** `check_syntax = False` on the subclass skips both checks.

Resulting message (broken extension):

```
CompileError: Error while running site.py: Analytics.script failed Node's
classic-script syntax check -- the JS is not valid in a browser, so it was
not appended to arklight.js:
Analytics.script:4
...
SyntaxError: Unexpected end of input
```

#### 4. Scope and non-goals

- **Syntax only.** This proves the JS parses. It says nothing about what
  it does. The `script-extension` experimental banner still applies and
  still warns on every build; its wording is updated to say syntax is
  checked when Node is available and behavior is not.
- **Not a security boundary.** Parsing is not sandboxing; the CSP-related
  limits on `arklight.js` are unchanged.
- **No new hard dependency.** Node stays optional.
- **Known residual gap.** Parsing a fragment as a classic script cannot
  tell that it was *meant* to run later than `DOMContentLoaded`, or
  against a different global. Out of scope.


### Design record: search knowledge base -- state keywords and closed registries (unreleased, `alpha`)

*Graduated from `docs/Implementation/SEARCH-KNOWLEDGE-STATE-AND-KEYWORDS-ADDENDUM.md`,
retired once its single stage shipped; recoverable with
`git show HEAD~1:docs/Implementation/SEARCH-KNOWLEDGE-STATE-AND-KEYWORDS-ADDENDUM.md`
from this commit's parent.*

#### Status at graduation

**Shipped, unreleased on `alpha`; no version slot assigned yet.** A
capability fix to `arklight.search.knowledge.build_knowledge_base()` and
`arklight.cli.search`, in the same spirit `ActionSpec.state_args`
(`arklight/ir/schema.py`) already calls a "capability fix" elsewhere in
this codebase: a small, additive closing of a gap in an existing
mechanism, not a new subsystem. Stage 0 (the plan) and Stage 1 (the
implementation) were a single rung; what shipped, and the test results,
moved to `CHANGELOG.md`'s search-knowledge entry. The plan below is kept
as filed -- it is the design record, including the deliberate limits.

#### The gap

`arklight search NAME` is backed by two independent paths:

1. **Exact match** (`arklight.cli.search.resolve_exact` /
   `_resolve_js_vocab`) -- a direct, case-insensitive lookup.
2. **Typo-tolerant "did you mean"** (`arklight.search.engine.
   SearchEngine.search`, the Stage 1-6 retrieval/ranking pipeline) --
   driven entirely by `arklight.search.knowledge.
   build_knowledge_base()`'s output.

`build_knowledge_base()` has only ever scanned two sources: the
built-in `SCHEMA` (`arklight.ir.schema`, every real `NodeSpec`) and,
optionally, a project's own `COMPONENT_REGISTRY`. Two real,
closed vocabularies were never part of it, and so were invisible to
path 2 (and, for the first, to path 1 too):

- **`State`/`Bind`/`Computed`/`Watch`** (`arklight.api`) -- the
  reactive-state declarations. These were *never* given `NodeSpec`
  entries in `SCHEMA` on purpose (`SCHEMA`'s own comment above
  `Repeat`/`Show`: unlike renderable content, they're page-scoped
  declarations Validation/IR-build pull out of the tree entirely), but
  that also meant `arklight search State` -- let alone a typo like
  `Statee` -- fell straight through to "No component named", with
  zero suggestion. Not a corner case: these four are as core to the
  language as any HTML component.
- **The six other closed, compiler-validated registries** in
  `arklight.ir.schema` (`BEHAVIOR_REGISTRY`, `REVEAL_REGISTRY`,
  `ACTION_REGISTRY`, `MODIFIER_REGISTRY`, `DERIVATION_REGISTRY`,
  `PREDICATE_REGISTRY`) plus `PLATFORM_API_REGISTRY`
  (`arklight.ir.platform_api`). `arklight.cli.search._resolve_js_vocab`
  already answers an *exact* (or dotted-prefix, e.g.
  `Action.increment`) lookup against all seven -- but that path is a
  separate function that never touched `knowledge.py`, so none of
  them were ever candidates the ranking pipeline could rank. A typo of
  `increment`, `debounce`, `toggle`, `Derive.sum`, `Predicate.truthy`,
  or `PlatformAPI.notify` got no "did you mean" of its own --
  `search_component`'s own docstring names this exact gap: "the
  suggestion fallback below is still component-only."

#### The fix

1. `arklight.search.knowledge`: add `STATE_KEYWORDS` (the four
   reactive-state declarations, mapped to their required argument
   names, read off `arklight.api`'s own signatures) and fold every
   entry of both `STATE_KEYWORDS` and the seven closed registries into
   `build_knowledge_base()`'s output as `SymbolFact`s, unconditionally
   (built-in, closed vocabulary -- not opt-in the way `components=`
   is). Same "built-ins always win a name collision" rule the module
   already documents for `SCHEMA` vs. a user component: `SCHEMA` first,
   then state keywords, then each registry in
   `arklight.cli.search._JS_VOCAB_SOURCES`'s existing order, each
   skipped if the name is already claimed, then (as before) a project's
   own `components=`.
2. `arklight.cli.search`: add a small `_resolve_state_keyword` exact-
   match path (mirrors `_resolve_js_vocab`'s shape, checked in the
   same slot) plus a `_format_state_spec` formatter, so `arklight
   search State` resolves directly instead of round-tripping through
   the ranking pipeline just to find its own exact name. Update the
   module's own docstring/comments that called the fuzzy fallback
   "component-only" -- it no longer is.
3. Tests: extend `tests/test_search_knowledge.py` (the kb is now a
   strict superset of `SCHEMA`, not equal to it), add exact-match
   coverage for the four state keywords in `tests/test_search.py`, and
   add "did you mean" coverage proving a typo of a state keyword or a
   closed-registry entry now surfaces a suggestion end to end.
4. No change to `arklight.ir.schema`, `arklight.ir.platform_api`,
   `arklight.search.retrieval`, or `arklight.search.ranking` -- both
   of the latter only ever read a fact's `.tokens`, so every existing
   `SymbolFact`-shaped consumer keeps working unmodified.

#### Explicitly out of scope

- `resolve_exact` (and therefore the CLI's `--accept` usage-stats
  flag) stays component-only, unchanged. The seven closed registries
  keep their own separate `_resolve_js_vocab` exact-match path for the
  same reason that module's docstring already gives: there's no
  `--accept` use case for JS vocabulary the way there is for
  components. This fix only adds them to the *ranking* pipeline's
  candidate pool, not to acceptance tracking.
- No new `SymbolFact`-like dataclass. Closed-registry entries reuse
  `SymbolFact` itself (`required_props=()`, `allow_children=False`,
  `text_only_children=False`) the same way `component_symbol_fact`
  already stretches it for user components -- `retrieval`/`ranking`
  only ever read `.tokens`, so a dedicated shape would add a type with
  no consumer that needs it.

### Design record: URL state as a primitive -- query parameters for `State` (v0.0641)

*Graduated from `docs/Proposals/URL-STATE-AS-PRIMITIVE-PROPOSAL.md`, retired in commit `e8f84e7`; recoverable with `git show e8f84e7^:docs/Proposals/URL-STATE-AS-PRIMITIVE-PROPOSAL.md`.*

#### Status at graduation

**Accepted -- shipped as `v0.0641`, an emergency patch between `v0.064`
and `v0.065`; see `docs/version history/v0.0641.md`, `CHANGELOG.md`
(around the `v0.0641` entry) and `PROGRESS.md`'s `v0.0641` row.**
Follows the format and conventions of
[`docs/Proposals/JS-VOCABULARY-EXPANSION-PROPOSAL.md`](../Proposals/JS-VOCABULARY-EXPANSION-PROPOSAL.md).
The content below is left as filed -- the proposal document itself --
and is not rewritten to reflect implementation detail; `AUTHORING-GUIDE.md`
and `CLI-REFERENCE.md` carry the current, user-facing behavior and usage.

**Origin:** an exhaustive grep of `arklight/` for `location.search`,
`URLSearchParams`, and any query-string handling, done while auditing
the client-side vocabulary for gaps the static-compilation model
doesn't already dissolve (see §1 below).

#### TL;DR

ARKlight has no authored primitive for reading, writing, or reacting
to URL query parameters (`?page=2`, `?sort=price&category=cpu`).
Confirmed by exhaustive grep of `arklight/` for `location.search`,
`URLSearchParams`, and any query-string handling: the only hits are
inside the vendored `htmx.py` (used internally for htmx's own request
plumbing, never exposed as an authored feature) and the dev-only
`channel.py`. This is a genuine, unaddressed gap -- not a case where the
static-compilation model dissolves the problem the way it does for
routing, layouts, or metadata.

This proposal defines a minimal `State(..., query=...)` primitive that
extends the existing `persist=True` mechanism rather than inventing a
parallel one, and settles the one open design question (which of three
possible navigation architectures a query-param change should trigger)
in favor of the option that already matches how every other reactive
primitive in ARKlight behaves.

#### 1. Why the static model doesn't dissolve this one

Every other routing-adjacent gap in ARKlight's feature surface
(dynamic routes, nested layouts, metadata) turns out not to be a gap
at all once you look at the actual compiler: `_output_path_for_route`
maps a **finite, fully known** set of declared routes to files at
build time, and Python's own control flow (a `for` loop calling
`site.page(...)` per item) already covers what other frameworks need
a dedicated "dynamic routes" feature for.

Query parameters break this. `/products?page=2` and `/products?page=3`
resolve, at the static-file-server level, to the exact same file --
`products.html`. The compiler never sees the query string, because
static file resolution ignores it entirely before ARKlight's output
is even in the picture. The space of possible query values is
unbounded (a search box alone rules out "generate one file per
value"), so this is the first item on the wider feature-parity audit
where build-time compilation structurally cannot absorb the problem.
It has to be a client-runtime concern, in a runtime that currently has
no concept of the URL beyond the route it was loaded from.

#### 2. The existing primitive this should extend, not duplicate

ARKlight already ships `State(name, initial=None, persist=False)`
(`vdom-8`, DONE), which:

- bakes `initial` into `data-ark-state` at build time (the only value
  the compiler can know),
- reads a client-side override (from `localStorage`) at page-init,
  before the page is meaningfully interactive,
- fails open to the baked default on any read/parse error, with a
  `console.warn` rather than a thrown exception, isolated per key.

This is structurally identical to what URL-state needs: a value the
compiler can't know at build time, corrected from an external source
at runtime, with the same fail-open safety property. The proposed API
reuses this shape directly:

```python
State("page", initial=1, query="page")
```

#### 3. Design, broken into eight sub-questions

Each of these was raised as a separate concern worth resolving on its
own rather than bundling into one vague "query param support" ask.
Most fall out directly from the `persist=True` precedent; one is
genuinely new surface.

##### 3.1 Reading (falls out of the existing pattern)

At page-init, alongside the existing `data-ark-persist` check, also
check a new `data-ark-query` attribute. If present, read
`new URLSearchParams(location.search)` and override the baked-in
default for any key found -- same code shape as the `localStorage`
check, different source.

##### 3.2 Serialization / type coercion (falls out of the existing pattern)

`initial`'s Python type is already inspected by the compiler today --
it's what lets `Computed` values be evaluated at build time and what
lets `persist` be validated as a bool. The same type-carrying
mechanism supplies the coercion function for free: `initial=1` (int)
-> `parseInt`; `initial=False` (bool) -> a `"true"`/`"false"` string
mapping; `initial=""` (str) -> passthrough. No new concept required,
just a second consumer of information the IR already carries.

##### 3.3 Fail-open behavior (falls out of the existing pattern -- now a
confirmed, repeated convention, not a one-off)

A missing or malformed query value should silently fall back to the
baked default, exactly as a corrupt/unavailable `localStorage` value
already does in the shipped `persist` runtime. This proposal treats
"every external-input read in this runtime fails open to its safe
default" as an established design invariant worth stating explicitly,
since it now applies identically across two independent features.

##### 3.4 Writing (mostly falls out -- one real decision embedded here)

Whenever an `Action` mutates a `query=`-tagged `State`, after the
normal in-memory update and re-render, also call
`history.replaceState(...)` with the updated search string. See §3.6
for why `replaceState` (not `pushState`) is the correct **default**.

##### 3.5 Back/forward -- the one genuinely new runtime surface

Nothing in ARKlight's shipped runtime listens for `popstate` today --
there is no SPA router, so there has never been a reason to. This
proposal is honest that this is not a free extension of an existing
mechanism: it requires one new listener, registered once per page that
declares a `query=` state, which re-runs the same read-and-override
logic from §3.1 and feeds the result through the same `setState` path
every `Action` already uses. Small in scope, but new, and should be
scoped and reviewed as such rather than folded silently into the
`persist`-adjacent work above.

##### 3.6 Which of three navigation architectures -- resolved, not left open

Three architectures could plausibly answer "what happens when
`?page=1` becomes `?page=2`":

1. A full browser navigation to the new URL.
2. An `hx-boost`-style XHR fetch-and-swap.
3. A local, in-place `State` update with `history.replaceState` and no
   network request at all.

(1) and (2) both re-fetch a document that is, by construction,
byte-identical to the one already on screen -- the compiler-rendered
page is invariant to the query string, since it never sees it. Both
options only look tempting if this feature is framed as routing. It
isn't: `State`, `Computed`, `Derive`, and every `Action` in ARKlight's
vocabulary are synchronous, in-memory, closed-vocabulary primitives
with no navigation or network step anywhere in them. Option (3) is the
only one consistent with that grain, and this proposal treats it as
**settled by the existing model**, not as an open fork requiring a
separate maintainer decision.

##### 3.7 History granularity (extends an existing registry, doesn't invent one)

Not every `query=`-tagged state should create a back-button-worthy
history entry on every change -- a live-updating search box firing
`replaceState` on every keystroke is correct; a paginated list
advancing a page number is arguably worth a real history entry per
page. `MODIFIER_REGISTRY` already carries debounce/throttle tokens for
two-way input binding (`v0.063`). This proposal suggests a `history`
mode reusing that same registry --
`State("page", initial=1, query="page", history="push")` for the
opt-in case, `replaceState` remaining the unmarked default -- rather
than inventing a second, parallel modifier system.

##### 3.8 Reactivity (falls out directly)

Yes -- `query=`-tagged state is ordinary `State` once initialized. It
participates in `Bind`, `Show`, `Computed`, and every derivation the
same as any other named state. No special-casing needed once §3.1-3.5
are in place; this is the payoff for building the feature as an
extension of `State` rather than as a separate concept.

#### 4. Scope

##### In scope (this proposal)

- `State(..., query=<param name>)`.
- Build-time: bake `initial` as today; validate `query` is a string
  naming a legal query-parameter key.
- Runtime: init-time read/override (§3.1), coercion by `initial`'s
  type (§3.2), fail-open on bad/missing values (§3.3), write-back via
  `history.replaceState` on `Action`-driven change (§3.4), a new
  `popstate` listener (§3.5), an opt-in `history="push"` modifier
  reusing `MODIFIER_REGISTRY` (§3.7).

##### Explicitly out of scope for this proposal

- **Query-driven full navigation or `hx-boost` swapping** -- ruled out
  in §3.6 as inconsistent with the existing reactive-core model, not
  merely deferred.
- **Arbitrary/unstructured query-string parsing** (e.g., nested
  objects, nonstandard array encodings) -- `query=` names exactly one
  flat key; anything more structured is a separate, larger proposal.
- **Generating static output per query combination** -- ruled out in
  §1 on the same "unbounded value space" grounds that make this a
  client-runtime feature in the first place.

#### 5. Suggested order

1. §3.1-3.3 (read + coerce + fail-open) as the smallest useful slice --
   comparable in size to the original `persist=True` stage, since it's
   almost entirely a second consumer of that stage's existing code
   paths.
2. §3.4 (write-back via `replaceState`) -- the point at which this
   becomes bidirectional rather than read-only.
3. §3.5 (`popstate` listener) -- flagged separately because, unlike
   every other stage here, it is genuinely new runtime surface with no
   existing analog to extend, and should get its own review attention
   for that reason.
4. §3.7 (`history="push"` modifier) -- smallest, most deferrable slice;
   pure sugar over what §3.4 already provides.

#### 6. Open question for a maintainer

Whether `query=` should be restricted to top-level pages only, or
whether it composes with the user-defined component system (`v0.060`
Stages 0-4) -- e.g., a component that declares its own `query=`-bound
prop. This proposal takes no position on that interaction and flags it
as unresolved rather than guessing at an answer the component system's
own design docs don't already imply.

**Resolution, recorded at graduation:** not resolved by this proposal;
left for whoever designs `query=` support for the user-defined
component system, the same as filed.
