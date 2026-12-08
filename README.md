<table width="100%">
<tr>
<td width="180" valign="middle" align="center">

<img src="https://raw.githubusercontent.com/ARKlight-Ecosystem/ARKlight/main/ARKlight-logo.png" alt="Rei">

</td>
<td valign="middle">
<div align="center">

# ARKlight Compiler Framework

**A Python-first compiler for building static websites where developers work
with a structured component API, No templating language, while the output remains ordinary, dependency-free `Hyper Text Markup Language` `Cascading Style Sheets` `JavaScript`.**

Motto: **Write Once, Compile Everywhere**



[![PyPI](https://img.shields.io/pypi/v/arklight?style=flat-square&logo=pypi&logoColor=white)](https://pypi.org/project/arklight/)
[![Python](https://img.shields.io/badge/python-%3E%3D3.10-3776AB?style=flat-square&logo=python&logoColor=white)](https://pypi.org/project/arklight/)
[![Website](https://img.shields.io/website?url=https%3A%2F%2Farklight.arklight-compiler.workers.dev%2F&style=flat-square&label=website)](https://arklight.arklight-compiler.workers.dev/)
[![GitHub Stars](https://img.shields.io/github/stars/ARKlight-Ecosystem/ARKlight?style=flat-square&logo=github)](https://github.com/ARKlight-Ecosystem/ARKlight)
[![Website Source](https://img.shields.io/badge/website-source-181717?style=flat-square&logo=github&logoColor=white)](https://github.com/ARKlight-Ecosystem/ARKlight.dev)



</div>
</td>
</tr>
</table>

Write your site in Python. ARKlight compiles it to standard HTML with CSS and
vanilla JavaScript. The browser never executes Python — you get predictable,
inspectable, portable output that works anywhere static files are hosted.

No Python runtime in production. No framework bloat. Just Python ergonomics at
authorship time, and clean web artifacts at deployment time.

## New here?

If you're new to ARKlight or evaluating whether it fits your needs, start with the
documentation in this order:

1. **[The Pitch](https://github.com/ARKlight-Ecosystem/ARKlight/blob/main/docs/Foundational/PITCH.md)** — the problem ARKlight is trying to solve,
   its intended use, and the larger idea behind the project.

2. **[What is ARKlight?](https://github.com/ARKlight-Ecosystem/ARKlight/blob/main/docs/Foundational/WHAT-ARKLIGHT-IS.md)** — a concise
   explanation of what ARKlight is, how it works, and what it currently provides.

3. **[Foundational Documentation](https://github.com/ARKlight-Ecosystem/ARKlight/tree/main/docs/Foundational)** — the deeper technical
   documentation covering ARKlight's architecture, compiler model, capabilities,
   design decisions, limitations, and roadmap.

Start with the pitch if you want to understand the *why*. Read *What is ARKlight?*
for the practical picture. If you're still interested, the foundational
documentation is the place to understand ARKlight in enough depth to decide
whether it fits your project.

> [!WARNING]
> A heads-up from the maintainer: ARKlight is a tool I've been working on for a while, for personal reasons.
>
> It's clearly not ready for anything involving ⚠️ Production/client-work until the compiler reaches a stable stage.
>
> It's only **recommended** for informal, personal, hobby projects right now. If there's an audience waiting for it, showing support (stars, forks, and such) motivates me to keep going.

ARKlight is under active development. Status lives in exactly one
place per kind of record: [`Version History/Readme.md`](https://github.com/ARKlight-Ecosystem/ARKlight/tree/main/docs/version%20history) for version
history, [`PROGRESS.md`](https://github.com/ARKlight-Ecosystem/ARKlight/blob/main/PROGRESS.md) for the current snapshot and
what's next, and [`docs/Foundational/ARCHITECTURE.md`](https://github.com/ARKlight-Ecosystem/ARKlight/blob/main/docs/Foundational/ARCHITECTURE.md)
for the milestone roadmap. This page deliberately states no version
numbers or feature lists of its own, so it cannot fall out of date.

Refer to [`docs/Foundational/EXPERIMENTAL-APIS.md`](https://github.com/ARKlight-Ecosystem/ARKlight/blob/main/docs/Foundational/EXPERIMENTAL-APIS.md) if you wished to use escape hatches.

For AI Assisted Developers or Agents? Refer the [`ARKlight Skills Collections`](https://github.com/ARKlight-Ecosystem/Skills/) As it may help use ARKlight more effectively.

## Install

```bash
pip install arklight
```

The first `arklight` command asks you to accept the license terms once.
From a source checkout, read `LICENSE`, then build with
`pip install -e . --config-settings=yes-i-agree-to-arklight-license=1`
(or set `ARKLIGHT_ACCEPT_LICENSE=1`); a plain `pip install -e .` stops
at that gate.

A runnable example, the Debian/Ubuntu package, upgrading an existing
checkout, and everything else needed to get running:
[`docs/Foundational/GETTING-STARTED.md`](https://github.com/ARKlight-Ecosystem/ARKlight/blob/main/docs/Foundational/GETTING-STARTED.md).

## Documentation

Everything else -- the CLI, the compiler pipeline, the full authoring
API, the repository layout, running the tests, non-goals, and version
history -- is rooted in
[`docs/README.md`](https://github.com/ARKlight-Ecosystem/ARKlight/blob/main/docs/README.md). It is the single index for all of
it, so it's the only place documentation can go stale, and the only
place you need to check.

If you found a bug or have a question, please open an issue.

## Badge

If you built your site with ARKlight, feel free to show it off:

<p>
<img src="https://raw.githubusercontent.com/ARKlight-Ecosystem/ARKlight/main/arklight-badge.svg" alt="Built with ARKlight" height="72">
</p>

<img src="https://img.shields.io/badge/ARKlight-c32d30?style=for-the-badge" alt="ARKlight Badge" height="28">

Markdown:

```md
[![Built with ARKlight](https://raw.githubusercontent.com/ARKlight-Ecosystem/ARKlight/main/arklight-badge.svg)](https://github.com/ARKlight-Ecosystem/ARKlight)

![ARKlight](https://img.shields.io/badge/ARKlight-c32d30?style=for-the-badge)
```

HTML:

```html
<a href="https://github.com/ARKlight-Ecosystem/ARKlight">
  <img src="https://raw.githubusercontent.com/ARKlight-Ecosystem/ARKlight/main/arklight-badge.svg" alt="Built with ARKlight" height="72">

  <img src="https://img.shields.io/badge/ARKlight-c32d30?style=for-the-badge" alt="ARKlight Badge" height="28">
</a>
```

## License

<a href="https://www.gnu.org/licenses/gpl-3.0"><img src="https://www.gnu.org/graphics/gplv3-127x51.png" alt="GNU GPLv3 Image"></a>

ARKlight is  licensed under the
[GNU General Public License v3.0](https://github.com/ARKlight-Ecosystem/ARKlight/blob/main/LICENSE)
or later plus the ARKlight Additional Terms.

**Your sites.** The Python you write and the HTML and CSS that `arklight build` generates from it are not covered by the GPL, and you don't have to show a "Built with ARKlight" notice. The one exception is `arklight.js`, ARKlight's own runtime, which `arklight build` copies into your output. It remains under this license, and you must keep its "Generated by ARKlight" comment.

**Forks of ARKlight.** If you distribute the compiler's source or a work based on it, keep a visible "Based on ARKlight" or "Powered by ARKlight" notice alongside the usual GPL notices.

**Logo and badge.** `ARKlight-logo.png` and `arklight-badge.svg` are not covered by the GPL grant above, and the ARKlight Additional Terms' scope section (`LICENSE`, "Additional Terms" §3) does not extend to them either -- that section only reaches the compiler's own source and the `arklight.js` runtime. You're welcome to display either image verbatim for the attribution use described in the [Badge](#badge) section above. Modifying them and distributing the result as "the ARKlight logo" or "the ARKlight badge," or using them in a way that implies endorsement by this project, is not covered by any license granted here.

**C_ARKlight**, the separate C library, has its own license (GPL-3.0 plus a linking exception). refer to its own [license](https://github.com/ARKlight-Ecosystem/C_ARKlight/blob/main/LICENSE)
