# Calibration log

One entry per round that produced evidence. A round is recorded whether or not it promoted
anything, and the limitations are part of the record: a log that only lists wins is a brochure.

Rounds that use a personal profile produce specimens under `harness/specimens/personal-*/` and
working files under `harness/rounds/`, both untracked by design — a declaration belongs to its
owner. Only the round's verdict and its limitations belong here.

---

## Round 001 — Does the render-verification instrument work?

**Date** 2026-08-17
**Subject under test** `harness/inspect_render.mjs` and `harness/render_check.py`, not the skill's
rules. The question was whether measuring a delivered file finds anything that checking a signature
against itself cannot.

**This was not a promotion round.** No baseline A / candidate B / no-flag control was produced, the
real dataset was not scored, and no independent reader saw anything. Nothing here clears a
candidate for promotion, and it is recorded because the instrument that will judge future rounds
had to be judged first.

### Frozen inputs

| Item | Value |
| --- | --- |
| Skill tree hash (sha256 over path+bytes, sorted) | `9c87f7858eb852455a65e94aa5f42e49877483b8cb892ed2bb061d5a866e3a9d` |
| `harness/fixture.json` | `426f5cad5690c78f1beb3a067d2df57de321b5ccccf9b543b2140eb2f517a95f` |
| `harness/specimens/passing-account-homogeneity.html` | `7d3f8d82a5b42bbbe065e7be57c70bf16bd0be83f495f99fee808ef5272141ca` |
| `harness/specimens/failing-aggregate-only.html` | `78d3cf28ca541e0d36b10a5cbe50acbdc9e84feda9501a933dc1001c7268bf3c` |
| Profile flag | none — both specimens are brand-neutral |
| Runner | Node 24.15.0, Playwright 1.62.1 (Chromium), Python 3.9.6, macOS |

Specimen hashes are of the files as they stand after this round; the two repairs recorded below
were made during it.

### Commands

```bash
node harness/inspect_render.mjs harness/specimens/<file>.html --viewport 1440 \
  > harness/specimens/<file>.render.ndjson
python3 harness/render_check.py harness/specimens/<file>.html harness/specimens/<file>.render.ndjson
python3 harness/validate_skill.py
python3 -m unittest discover -s tests -p 'test_*.py'
```

### What happened

**The instrument found two real defects in the specimen that had already passed every other gate.**
In `passing-account-homogeneity.html`, view 1's axis title sat on a tick label, and in view 3 the
`mean 108` reference label sat on `median 67`. Both files parsed, both sets of signatures were
valid and distinct, minimal channels were activated, the blind packet built cleanly — and two
labels were unreadable. Repaired as geometry only: the axis title moved from y 22 to 14 with the
plot top from 46 to 56, and the two reference labels were anchored outward from their lines. No
copy was changed, because changing the words to fit the box is how a legibility check gets
answered instead of passed.

**One false positive changed a rule rather than a threshold.** View 3 was flagged for declaring a
channel it did not use: both regional means are exactly 100, so the two bars have the same height.
That identity *is* the planted phenomenon. The rule was rewritten to ask whether the render
realizes the variation the shipped data holds — required distinct positions = distinct values in
the source column, capped by the mark count — instead of demanding variation the data does not
contain. Tuning the threshold until the specimen passed would have taught the instrument to accept
a collapsed channel whenever the collapse was inconvenient.

**The instrument was confirmed to fire in the failing direction** before it was trusted. Six
mutations of the frozen inventories, each breaking exactly one rule: dropped marks, a collapsed
position channel, a broken rank order, a mark outside the viewBox, text below the 10px floor, and
text overlapping text. All six produced a failure naming the right rule. The mutations live in
`tests/test_skill.py` so the claim re-verifies on every run.

**Both inventories regenerate byte-for-byte** from the specimens on this runner, which is what
makes freezing them beside the specimens honest rather than convenient.

### Verdict

The instrument is trusted for the six rules it states, at one viewport, on two specimens, on one
browser engine. That is the whole of the claim. It is now a gate in `harness/contract.json` and a
step in the skill's workflow.

### Limitations of this round

- Producer and scorer were the same party. Every finding above is self-reported.
- One viewport (1440px) and one engine (Chromium). Legibility at other widths, in print, and under
  a different text-shaping stack is unmeasured.
- `facet`, `color`, and `size` channels are not measured by this instrument, and neither is any
  variable derived rather than shipped as a column. Both specimens contain such a variable, and
  both report it as unchecked.
- Geometry says nothing about whether the encoding was the right one. The negative specimen renders
  perfectly and still fails the study — that separation is deliberate, and it means a clean render
  report is never evidence that a view is good.
- Two specimens are two specimens. They were written by the same author as the instrument, which is
  the weakest possible sample.

### What would falsify the mechanism

Stated before the next round, so a later result cannot be reinterpreted into a success:

1. A deliverable that passes `render_check.py` at 1440px and is illegible to a human opening it at
   1440px. One instance means the rule set is wrong, not that the human was unlucky.
2. A blind reader naming a phenomenon from a view whose signature the checker rejects, or failing
   to name one from a view it accepts, at a rate no better than chance across a round.
3. Any round where the fix for a render failure is a change to the words on the page rather than to
   the geometry. That is the instrument being satisfied instead of being answered, and it means the
   check measures the wrong thing.
4. The real dataset (`realworld-gapminder.tsv`) producing systematically worse blind-rubric scores
   than the fixture across a round. The rules would then be fitted to planted phenomena.
5. A specimen tuned after seeing its render report — a view redesigned to make the checker quiet
   rather than to answer its question. If that appears in a round, the round is void.
