# Calibration

Use calibration to test the skill's rules, not to tune a specimen after seeing its score. The
harness mirrors Justesse's: frozen inputs, blind specimens, hard gates, a negative control, and a
human gate that automation never replaces.

## Two data bodies, two functions

Validation rests on two frozen datasets whose functions are different, and the difference is what
makes the harness prove anything.

**The synthetic fixture** (`harness/fixture.json`) contains phenomena planted on purpose:
subgroup heterogeneity with sign contrary to the aggregate, dispersion the mean hides, a
high-leverage outlier, a series with a structural break. Each phenomenon is annotated with the
minimal signature features required to reveal it. Deterministic tests run only against this
fixture, because only here does a correct answer known in advance exist.

**The real dataset** (`harness/realworld-gapminder.tsv`) is frozen, real, and its phenomena were
not planted by the skill's author. It is never scored with deterministic asserts; it is evaluated
only with the blind rubric. Its function is overfitting detection: if the rules shine against the
synthetic fixture and deflate against real data, the skill learned to pass its own exam and not to
read the world. A demonstration that only recovers what one planted proves nothing; document this
asymmetry wherever the harness is described.

## Procedure

1. Freeze the fixture, the question, and the surface brief.
2. Produce baseline A from the prior skill state; candidate B from the revised skill; and
   B-no-flag from the same revised skill without `personal:mario` as the negative control.
3. Record prompt, skill path and hash, profile flag, assumptions, render command, and QA command
   for every variant. Assign blind specimen labels; reveal identity only after scoring.
4. Run the deterministic checks on fixture specimens: structural distinctness of the set,
   minimal-channel activation, signature validity. Any failed hard gate blocks promotion.
5. Score the blind rubric (`harness/rubric.md`) on both fixture and real-data specimens. For
   phenomenon revelation, prefer the independent blind-reader protocol defined in
   `harness/blind-reader.md`: a reader who never saw the analytical apparatus must name the
   phenomenon unprompted, and the producer of a specimen is never its approver.
6. Promote only when every hard gate passes, the candidate clears the declared improvement
   threshold, no dimension regresses, and the no-flag output remains brand-neutral with no leak of
   the personal profile into neutral work.

Automated scoring is evidence, not authorship. A rule is promoted only when it survives the hard
gates, holds up against the real dataset under the blind rubric, and does not leak the personal
profile. Do not copy specimen-specific values into the skill.
