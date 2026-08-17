# Saillance

**A phenomenon counts as visible only when an independent reader names it without being prompted.**
That is the acceptance criterion this skill is named after, and everything below exists to enforce
it.

Saillance is a model-, runtime-, and vendor-independent data-visualization skill, sister of
[Justesse](https://github.com/MarioCasanovacf/justesse). Justesse judges the visual surface;
Saillance judges the correspondence between an encoding and the structure of the data — the thing a
surface-perfect chart cannot detect about itself.

The capacity to produce analysis grew brutally with language models; the capacity to represent it
visually did not move. The bottleneck moved from reasoning to representation. Saillance closes that
gap by refusing to deliver one chart: it renders two or three structurally distinct views of the
same phenomenon, each declaring what it privileges, what it sacrifices, and what would refute the
hypothesis, with a machine-checkable structural signature per view. Parallax is the method — views
displaced in structure rather than in style produce the depth a single view hides — and the reader
naming the phenomenon unprompted is the test of whether the method worked.

The repository has three layers:

- [`skill/saillance/`](skill/saillance/) is the single canonical skill. It contains no provider
  metadata, API dependency, framework mandate, or engine-specific command.
- [`harness/`](harness/) contains two frozen data bodies with different functions — a synthetic
  fixture with planted phenomena for deterministic checks, and a real frozen dataset evaluated
  only by blind rubric to detect overfitting — plus the semantic contract, the structural-signature
  reference implementation, the blind-reader protocol, and the deterministic checks.
- [`harness/specimens/`](harness/specimens/) holds two golden deliverables: real self-contained
  HTML files, standard DOM and SVG, no build step, one that passes the gates and one built to fail
  a named gate on purpose.

## What it covers

- the alternatives procedure: two or three views that differ in what they make visible
- hypothesis interrogation with explicit refutation conditions
- encoding review of existing charts, independent of their polish
- the encoding criterion: Bertin's channel aptitude, Cleveland and McGill's measured hierarchy
- aggregation traps: Simpson's paradox, hidden dispersion, leverage, survivorship, noise
- engine and interaction decisions under a restrictive criterion, and render-tier choices
- delivery as a single self-contained HTML file that opens anywhere

Palette, typography, density, materiality, semantic chart color, and the final publishability
verdict remain Justesse's jurisdiction; on conflict, Justesse prevails. The profile mechanism is
Justesse's too: this repository ships no profile, and the exact flag `personal:<name>` opens a
ten-field declaration rather than granting a visual system. Without the flag the skill is
brand-neutral, and no declared profile is stored here — a declaration belongs to its owner, not to
a public tree.

## Use it from any agent

Give the executing agent access to the complete [`skill/saillance/`](skill/saillance/) directory
and instruct it to use `SKILL.md` as the routing contract. A runtime may mount, copy, symlink,
index, or inject that directory through its own discovery mechanism, but the adapter must not
rewrite the skill or add new semantics.

Example request:

> Use the Saillance skill on this dataset. My hypothesis is that revenue per customer is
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
dataset's hash, and the upstream license chain in both of its licenses.

They also verify the two golden specimens as output rather than as prose: that the passing
specimen parses, references no external resource, and needs no build step; that its embedded
signatures are valid and mutually distinct under the four-field rule; that its inlined data is the
fixture's own rows; that a packet built from it loses the analytical apparatus and keeps the
figures; that findings naming the planted phenomena pass while surface-only findings fail; and that
the negative specimen fails on the gate it was built to fail and on no other — its signatures are
valid, its alternatives are genuinely distinct, and it still cannot reveal the phenomenon it was
pointed at. A specimen that failed for the wrong reason would prove nothing.

## Two golden specimens, not two templates

[`harness/specimens/`](harness/specimens/) exists because a skill whose thesis is that the output
medium is the browser had shipped no browser code, and because the loop it prescribes — produce a
study, strip its analytical apparatus, hand it to a blind reader, score it — had never been run
against real output.

They are calibration cases, not canonical forms. The risk of freezing an example is that the agent
copies its structure instead of deriving alternatives from the question, and the skill degenerates
into producing the same three views for every dataset — a failure that would pass every gate here,
since the gates check that alternatives differ from each other, not that they were derived from
this question. The pair is built to resist that: the two specimens work on different phenomena of
the fixture and share no view shape, the passing one deliberately ships a weak summary view for
contrast, and the failing one is a structurally valid set that is blind anyway. Derive your views
from the question; read these only as evidence that the contract is executable and that the gates
bite.

## Measure the render, not the claim

A structural signature and the file it describes are produced by the same party at the same time,
so a signature checked only against itself proves the producer was consistent — not that the view
shows what it says. A view can declare one mark per row and draw five over sixteen, or declare a
variable on `x` and put every mark in one column, and still be internally impeccable.

So the check runs in the other direction. [`harness/inspect_render.mjs`](harness/inspect_render.mjs)
opens a deliverable in a real browser and emits a measured inventory of every mark and label;
[`harness/render_check.py`](harness/render_check.py) — standard library, no browser — checks the
declarations against it:

```bash
node harness/inspect_render.mjs harness/specimens/passing-account-homogeneity.html --viewport 1440 \
  > harness/specimens/passing-account-homogeneity.render.ndjson
python3 harness/render_check.py harness/specimens/passing-account-homogeneity.html \
  harness/specimens/passing-account-homogeneity.render.ndjson
```

Measuring needs a browser, which is the runner's business and never a dependency of this
repository; checking does not. The inventories are frozen beside the specimens, so the test suite
verifies the checker against real measurements — including six mutations that must make it fail —
without launching anything. The instrument names what it cannot see: `facet`, `color`, and `size`
channels, and any variable derived rather than shipped, are reported as unchecked rather than
counted as verified. Two label collisions in the passing specimen were found this way and repaired
as geometry.

## Evolve taste through evidence

Use [`harness/rubric.md`](harness/rubric.md) to score blind specimens, and record what each round proved and failed to prove in [`harness/calibration-log.md`](harness/calibration-log.md) — including the conditions that would falsify the mechanism, written down before the next round rather than after it. Deterministic gates run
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

The automated half of that protocol is a screen, not a verification of legibility. The scorer
matches a reader's statements against conservative key terms by substring conjunction — keyword
bingo — which fails in both directions: a reader who describes the phenomenon in other vocabulary
is scored as having missed it, and a reader who parrots the domain's words is scored as having
named it. It stays because a deterministic standard-library floor discards noise and surface-only
readings at no cost, and it is bounded accordingly: it gates a round, it never decides one. The
judgment is the blind rubric's and the adjudicator's, and the adjudicator is never the producer.
Optimizing against the screen is learning to pass your own exam; no rule is promoted on lexical
agreement alone.

Automated scoring is evidence, not authorship. The operator's judgment that they would present the
result as their own analysis remains the final calibration input, and it is a different question
from whether the result is good.

## Provenance and license

This work declares [MarioCasanovacf/justesse](https://github.com/MarioCasanovacf/justesse) as its
upstream at commit `17ae0ce62b828c125150254a72bc7b0334df9b45`. Justesse in turn declares
[Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) at commit
`b17742737e796305d829b3ad39eda3add0d79060` and pbakaus/impeccable at
`c8f476b330395031bc8f7a7aee8d848bc85c81e4`, the second of them under Apache-2.0 rather than MIT.
Both travel with this repository: the MIT chain at
[`skill/saillance/LICENSE.upstream`](skill/saillance/LICENSE.upstream) and the Apache-2.0 text in
full at
[`skill/saillance/LICENSE.upstream-impeccable`](skill/saillance/LICENSE.upstream-impeccable),
because a chain that keeps only its convenient halves is not a chain. The frozen real dataset is
free data from the World Bank via [gapminder.org](https://www.gapminder.org), CC-BY 4.0, taken
from the `jennybc/gapminder` excerpt. This repository is distributed under the MIT License.
