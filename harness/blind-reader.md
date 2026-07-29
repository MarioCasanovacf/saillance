# Blind-reader contract

Independent verification that a specimen reveals what it claims to reveal. The producer of a
specimen says which phenomena its views surface; this contract defines how someone who was not
told checks that claim. It lives in this repository and depends on nobody: the reference
implementation (`blind_reader.py`) runs with the Python standard library alone.

## Roles

- **Producer**: the agent or person who built the specimen.
- **Blind reader**: a human or model who inspects the packet and reports findings.
- **Adjudicator**: whoever accepts or rejects the verification verdict.

**Producer ≠ approver, always.** The producer may be neither the blind reader nor the
adjudicator. The reference scorer enforces the readable half of this rule mechanically: a
findings file whose `reader` equals its `producer` is refused, not scored.

## What the blind reader receives

Exactly one thing: the **packet** — the specimen's self-contained HTML with the analytical
apparatus stripped. `blind_reader.py build-packet` removes every element marked
`class="structural-signature"`, `class="declares"`, `class="discard-record"`, and
`class="ordering-rationale"` (the markers required by the delivery contract). What remains is
what a chart owes any reader: marks, axes, direct labels, and captions with units, period,
source, and sample size. Rendering scripts and inline data stay, so the packet still opens as a
plain file.

The reader also receives one fixed, neutral instruction, and only this one:

> Describe what these views show about the data. Report anything that would change a decision
> made on this data. For each finding, say which view supports it.

## What the blind reader must not receive

- The fixture's phenomenon list, annotations, or `blind_evidence_keys`.
- The structural signatures, per-view declarations, discard record, or ordering rationale.
- The producer's decision question, hypothesis, or any conversation with the producer.
- Any hint of what kind of structure to look for, including this contract's examples.

A reading taken after any of these leaked is void.

## Response format

The reader (or whoever transcribes the reader) answers as JSON:

```json
{
  "reader": "reader-id",
  "producer": "producer-id",
  "specimen": "specimen label or path",
  "findings": [
    {"statement": "free-text claim about the data", "view": "a1", "confidence": "high"}
  ]
}
```

`confidence` is one of `high`, `medium`, `low`. Statements are free text; the format constrains
structure, not vocabulary.

## Criterion: named unprompted

A phenomenon counts as **named unprompted** when at least one finding's statement matches one of
that phenomenon's `blind_evidence_keys` groups in the fixture: every term in the group must
appear in the statement (case-insensitive substring). The key groups are deliberately
conservative synonym families — a floor, not a ceiling. Two consequences, stated openly:

- A keyword miss is not proof of failure. A human adjudicator may accept a finding the keys
  missed, recording the statement and the reason — but that adjudicator is never the producer.
- A keyword hit is not proof of insight if the packet leaked. Governance (what the reader
  received) outranks scoring (what the reader said).

`blind_reader.py score` applies the criterion mechanically and reports, per phenomenon, named or
missed, plus the governance verdict. It exits nonzero when any phenomenon in scope goes unnamed
or the producer≠reader rule is violated, so the score can gate a calibration round.

## Execution contexts

**Local (always available).** `blind_reader.py` is the reference implementation and the
semantics of record. Anyone who installs only this repository can build packets, collect
findings, and score them with no infrastructure beyond the Python standard library. The skill is
fully functional without any external harness.

**Delegated (optional).** When the repository is mounted inside a workspace governed by
[serenissima-harness](https://github.com/MarioCasanovacf/serenissima-harness),
`serenissima_adapter.py` detects that mount and routes execution to it: the verification request
is recorded for the harness's independent verifier contexts, which honor its producer≠approver
separation. The adapter routes execution only — it does not rewrite this contract, does not add
rules, and does not change the scorer. Delegation is a governance optimization, not a
requirement; absence of the harness changes nothing about what a valid verification is.
