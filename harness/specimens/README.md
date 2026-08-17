# Golden specimens

Two frozen deliverables built on `../fixture.json`, both single self-contained HTML files with no
build step, no runtime dependency, and no framework: standard DOM and SVG, inline data, plain CSS.
They exist because the delivery contract and the blind-reader loop were, until they were added,
described but never executed against real rendered output.

| File | Expectation | Phenomena in scope | What it demonstrates |
| --- | --- | --- | --- |
| `passing-account-homogeneity.html` | passes | dispersion hidden by the mean, high-leverage outlier | The delivery contract is implementable: three structurally distinct rendered views, embedded signatures, per-view declarations, a declared ordering, a discard record, and the marker classes a packet build needs. |
| `failing-aggregate-only.html` | fails | sign reversal across segments | The gates close. Two well-formed, genuinely distinct alternatives that still cannot reveal the phenomenon they are pointed at, because both pool every customer into one weighted mean. |

`manifest.json` records, per specimen, the phenomena in scope, the expected verdict, and — for the
negative specimen — the gate it must fail and the reasons it must *not* fail for. The rules these
files answer to live in [`../blind-reader.md`](../blind-reader.md) and in `delivery-contract.md`
and `structural-signature.md` under the skill's references.

## These are calibration cases, not canonical forms

The risk of freezing an example is that it becomes a template: the agent copies the specimen's
structure instead of deriving alternatives from the question, and the skill degenerates into
producing raw-points-plus-ranked-bars-plus-summary for everything, or small multiples for
everything. That failure would pass every gate in this repository while defeating the purpose of
the skill, because the gates check that alternatives are distinct from *each other*, not that they
were derived from *this* question.

Protections, in order of strength:

1. The two specimens work on different phenomena of the fixture and share no view shape. There is
   no single structure to copy.
2. The passing specimen's third view is a deliberately weak summary kept for contrast. A template
   reader would copy the weakest view along with the strong ones.
3. The negative specimen is a structurally valid set that still fails. Structure copied from an
   example is exactly how a set ends up valid and blind at the same time.

Read them as evidence that the contract is executable and that the gates bite. Do not read them as
a shape to reproduce.

## Running the loop

```bash
python3 harness/blind_reader.py build-packet \
  harness/specimens/passing-account-homogeneity.html /tmp/packet.html
python3 harness/blind_reader.py score harness/specimens/passing-findings-named.json
```

`build-packet` strips the elements marked `structural-signature`, `declares`, `discard-record`, and
`ordering-rationale`, leaving marks, axes, direct labels, captions, the inline dataset, and the
renderer. Two consequences worth knowing before reading a packet:

- Stripping removes elements, not stylesheet rules, so the inline CSS still carries the apparatus
  class selectors. Nothing about the analysis survives in a selector name, but the packet does
  reveal *that* apparatus was removed.
- The packet keeps the inline dataset, because otherwise it would not render. A specimen that
  inlines raw rows therefore hands the reader data no view encodes. The negative specimen
  deliberately inlines the pre-aggregated weekly series it plots, with that transformation stated
  on the page, so its blindness is a property of the encoding rather than an accident of what the
  reader could recover from JSON.

The specimens carry no interpretive annotation on the figures: labels are limited to axes, groups,
values, and marked reference statistics. An on-figure sentence naming the finding would prompt the
blind reader, and a prompted reading is void by contract.

## Measuring the render

Each specimen ships a `.render.ndjson` beside it: the inventory a browser produced from the file at
a 1440px viewport — 3 views and 27 marks for the passing specimen, 2 views and 15 marks for the
negative one. Regenerate it with `inspect_render.mjs` and check it with `render_check.py`; both
commands are in [`../README.md`](../README.md).

The pair is what makes the instrument testable. Both specimens survive their own render, and the
negative one survives it while still failing the study — a correct drawing of an inadequate set,
which is precisely the case a geometry check cannot catch and the signature-set gate can. The
checker was also confirmed to fire in the failing direction, by mutating the frozen inventories
into dropped marks, a collapsed channel, a broken rank, a mark outside the frame, text below the
legibility floor, and text on text; those mutations live in the test suite rather than on disk.

## The findings files are fixtures

`passing-findings-named.json`, `passing-findings-surface.json`, and
`failing-findings-missed.json` exercise the scorer against these packets. They were not produced by
an independent reader — the producer of these specimens wrote them — so they are evidence about the
scorer and the specimens, never a verification verdict. A real calibration round needs a reader who
is not the producer, and its verdict rests on the blind rubric rather than on lexical matching; see
[`../blind-reader.md`](../blind-reader.md).

`manifest.json` and this file name phenomena and expected outcomes, which the blind-reader contract
lists as forbidden inputs. Never hand either of them, or the fixture, to a blind reader.
