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

Two frozen deliverables in `specimens/` are the worked examples — one that passes the gates and one
built to fail a named gate — so the packet build and the scoring below can be run end to end
against real rendered output rather than described. Note that inline data survives stripping: a
specimen that inlines raw rows hands the reader structure no view encodes, so a specimen meant to
be blind to a phenomenon must not inline the rows that carry it. See `specimens/README.md`.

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

A phenomenon counts as **named unprompted** when a reader who was told nothing states what the
data does, in their own words, and the statement is about the phenomenon rather than about the
page. That judgment belongs to the blind rubric and to a human adjudicator who is not the producer.

The mechanical criterion is a **screen, not a verification of legibility**. `blind_reader.py`
matches a finding against that phenomenon's `blind_evidence_keys` groups in the fixture: every
term in a group must appear in the statement as a case-insensitive substring. That is keyword
bingo, and it is wrong in both directions:

- **False negative.** A reader who describes the phenomenon correctly in vocabulary the key groups
  do not contain is scored `missed` while having understood everything.
- **False positive.** A reader who parrots the domain's words without understanding the data is
  scored `named` while having understood nothing.

It is kept anyway, and deliberately: as a deterministic floor that runs with the standard library
alone, it discards noise and surface-only readings at zero cost and with no infrastructure, which
is exactly what a floor is for. What it must never do is stand in for the judgment.

Consequences, stated openly:

- A screen miss is not proof of failure. A human adjudicator may accept a finding the keys
  missed, recording the statement and the reason — but that adjudicator is never the producer.
- A screen hit is not proof of insight, and it is worth nothing if the packet leaked. Governance
  (what the reader received) outranks scoring (what the reader said).
- **Optimizing against the screen is learning to pass your own exam.** Wording a specimen, a
  caption, or a rule so that expected readings land on the key groups improves the score and
  nothing else. No rule is promoted on lexical agreement alone: promotion requires the blind
  rubric, and a candidate that gains only on the screen has produced no evidence.

`blind_reader.py score` applies the screen mechanically and reports, per phenomenon, `named`,
`missed`, or `out_of_scope`, plus the governance verdict. Scope is derived from the tables the
specimen consumes, never from a list the producer writes: a phenomenon planted in a table the study
never touched is `out_of_scope` and cannot count against it, and one planted in a table it did touch
cannot be excused. Passing therefore means the study revealed what was present in the data it used.
It exits nonzero when any phenomenon in scope goes unnamed or the producer≠reader rule is violated,
so the screen can gate a calibration round — gate, not decide it.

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
