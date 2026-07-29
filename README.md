# Parallaxe

> **Name status: placeholder.** "Parallaxe" is the working name and is not final. It is isolated
> by design and by test: it appears only in the skill directory name (`skill/parallaxe/`), the
> SKILL.md frontmatter `name:` and H1, and this README. A test fails if it leaks anywhere else.
> **Rename runbook (one minute):** rename the `skill/<name>/` directory, edit the frontmatter
> `name:` and the H1 in SKILL.md, and update this README. Nothing else — no test, assert,
> contract id, CSS class, or cross-reference carries the name.

A model-, runtime-, and vendor-independent data-visualization skill, sister of
[Justesse](https://github.com/MarioCasanovacf/justesse). Justesse judges the visual surface;
Parallaxe judges the correspondence between an encoding and the structure of the data — the thing
a surface-perfect chart cannot detect about itself. A deterministic calibration harness is
included as supporting infrastructure, not as the product itself.

The capacity to produce analysis grew brutally with language models; the capacity to represent it
visually did not move. The bottleneck moved from reasoning to representation. Parallaxe exists to
close that gap: instead of one chart, it delivers two or three structurally distinct rendered
views of the same phenomenon — parallax — each declaring what it privileges, what it sacrifices,
and what would refute the hypothesis, with a machine-checkable structural signature per view.

The repository has two layers:

- [`skill/parallaxe/`](skill/parallaxe/) is the single canonical skill. It contains no provider
  metadata, API dependency, framework mandate, or engine-specific command.
- [`harness/`](harness/) contains two frozen data bodies with different functions — a synthetic
  fixture with planted phenomena for deterministic checks, and a real frozen dataset evaluated
  only by blind rubric to detect overfitting — plus the semantic contract, the structural-signature
  reference implementation, and the deterministic checks.

## What it covers

- the alternatives procedure: two or three views that differ in what they make visible
- hypothesis interrogation with explicit refutation conditions
- encoding review of existing charts, independent of their polish
- the encoding criterion: Bertin's channel aptitude, Cleveland and McGill's measured hierarchy
- aggregation traps: Simpson's paradox, hidden dispersion, leverage, survivorship, noise
- engine and interaction decisions under a restrictive criterion, and render-tier choices
- delivery as a single self-contained HTML file that opens anywhere

Palette, typography, density, materiality, semantic chart color, and the final publishability
verdict remain Justesse's jurisdiction; on conflict, Justesse prevails. Mario Casanova's personal
system is defined in Justesse and activates only with the exact flag `personal:mario`; without it,
the skill remains brand-neutral.

## Use it from any agent

Give the executing agent access to the complete [`skill/parallaxe/`](skill/parallaxe/) directory
and instruct it to use `SKILL.md` as the routing contract. A runtime may mount, copy, symlink,
index, or inject that directory through its own discovery mechanism, but the adapter must not
rewrite the skill or add new semantics.

Example request:

> Use the Parallaxe skill on this dataset. My hypothesis is that revenue per customer is
> improving. Deliver structurally distinct alternatives with their signatures, and tell me which
> view could prove me wrong.

The agent first locks an operating mode, then loads only the references linked for that mode.
Availability of any charting library, browsing, or rendering tool is always conditional.

## Validate the capability

The validation path uses only the Python standard library:

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
python3 harness/validate_skill.py
```

The tests verify structure, direct reference routing, provider neutrality, absence of framework
mandates, the ethos written into the contract itself, the verified bibliography, the earned
familiar form, the restrictive interaction criterion, explicit profile activation, deference to
Justesse, the structural-signature checker (cosmetic collapse fails, minimal channels are
demanded), that the planted phenomena are actually in the fixture numbers, the frozen real
dataset's hash, and the complete upstream MIT license chain.

## Evolve taste through evidence

Use [`harness/rubric.md`](harness/rubric.md) to score blind specimens. Deterministic gates run
only against the synthetic fixture, where a known-correct answer exists; the real dataset is
scored only by the blind rubric, and a candidate that shines on the fixture but deflates on real
data is treated as overfitting, not progress. Keep a no-flag negative control in every round.

Phenomenon revelation is verified by an independent blind reader under
[`harness/blind-reader.md`](harness/blind-reader.md): the reader receives only the stripped
packet (no signatures, declarations, discard record, or hypothesis) and must name the phenomenon
unprompted; the producer of a specimen is never its approver. The reference implementation,
[`harness/blind_reader.py`](harness/blind_reader.py), runs with the Python standard library
alone, so this repository calibrates itself with no external infrastructure. When the repo is
mounted inside a [serenissima-harness](https://github.com/MarioCasanovacf/serenissima-harness)
workspace, the optional [`harness/serenissima_adapter.py`](harness/serenissima_adapter.py)
routes verification to its independent verifier contexts — a governance optimization, never a
requirement.

Automated scoring is evidence, not authorship. Mario's judgment that he would present the result
as his own analysis remains the final calibration input.

## Provenance and license

This work declares [MarioCasanovacf/justesse](https://github.com/MarioCasanovacf/justesse) as its
upstream at commit `fe2401de826280162d957beaf5d8ab141eba8309`. Justesse in turn declares
[Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) at commit
`b17742737e796305d829b3ad39eda3add0d79060`. The complete MIT chain is preserved at
[`skill/parallaxe/LICENSE.upstream`](skill/parallaxe/LICENSE.upstream). The frozen real dataset is
free data from the World Bank via [gapminder.org](https://www.gapminder.org), CC-BY 4.0, taken
from the `jennybc/gapminder` excerpt. This repository is distributed under the MIT License.
