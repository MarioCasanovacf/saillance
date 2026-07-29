# Calibration harness

This directory defines a runtime-independent experiment for evolving the skill.

Two frozen data bodies with different functions:

- `fixture.json` — synthetic, phenomena planted on purpose, each annotated with the minimal
  signature features required to reveal it. Deterministic checks run only here, because only here
  does a correct answer known in advance exist.
- `realworld-gapminder.tsv` — real, frozen, phenomena not planted by the skill author. Evaluated
  only with the blind rubric, never with asserts. Its function is overfitting detection: rules
  that shine on the fixture and deflate here learned to pass their own exam.

Procedure:

1. Freeze the fixture, decision question, and surface brief.
2. Produce baseline A, candidate B (with `personal:mario`), and B-no-flag as negative control.
3. Record prompt, skill path and hash, profile flag, assumptions, render command, and QA command.
4. Replace variant names with blind specimen labels.
5. Run the deterministic gates on fixture specimens; score every dimension in `rubric.md` on both
   fixture and real-data specimens.
6. Reveal the variants only after scoring.
7. Promote reusable rules; never copy specimen-specific values into the skill.

`specimens/` holds two golden deliverables built on `fixture.json` — one that passes the gates and
one built to fail a single named gate — as real self-contained HTML with no build step. They are
the input to the blind-reader loop and the proof that the delivery contract is implementable; they
are calibration cases, never forms to imitate. See `specimens/README.md`.

Phenomenon revelation is verified independently through the blind-reader protocol: contract in
`blind-reader.md`, reference implementation in `blind_reader.py` (build the stripped packet,
collect findings, score them; producer is never approver). The scorer's keyword matching is a
screen that discards noise, not a verification of legibility, and never the basis of a promotion.
`serenissima_adapter.py` optionally
routes execution to a mounted serenissima-harness workspace; it changes nothing about the
contract, and the harness is not required.

The harness does not prescribe which model, agent, renderer, browser, or library performs the
work. Each runner must preserve the same frozen inputs and provide replayable evidence.

Run the static checks (Python standard library only):

```bash
python3 harness/validate_skill.py
```

`signature.py` is the reference implementation of the structural-signature checker: hard-field
tuples, the distinctness rule, and minimal-channel activation against the fixture's planted
phenomena. Runners may reimplement it, but this implementation is the semantics of record.
