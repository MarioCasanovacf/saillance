# Structural signature

So that structural distinctness is verifiable by machine and not left to judgment, every
alternative ships with a structured, program-readable metadata block. Three of its four fields name
components of Wilkinson's grammar — data and variables for what the data became, statistics for how
it got there, aesthetics for where each variable lives visually — and the fourth, the question, is
this skill's own and belongs to no grammar. The signature is a deliberate projection of that
grammar, not a summary of it: scales, coordinates, and guides sit outside it.

## The four fields

| Field | Meaning | Allowed values |
| --- | --- | --- |
| `observation_unit` | The unit of observation after transformation | `raw_row`, `group_aggregate`, `period_delta`, `model_residual`, `rank_position` |
| `transformation` | The transformation applied to reach that unit | `identity`, `aggregate`, `delta`, `rate`, `residual`, `rank`, `bin`, `share`, `cumulative`, `smooth` |
| `channels` | Explicit assignment of each encoded variable to a visual channel | object mapping variable name to `x`, `y`, `color`, `size`, `facet`, or `order` |
| `question` | The question this view answers | one sentence, free text |

`observation_unit`, `transformation`, and `channels` are the hard fields. `question` is required
but does not participate in the distinctness tuple. A free-text `transformation_note` may
accompany `transformation` to state the concrete computation.

`source_table` names the table the view was drawn from. It is required whenever the deliverable
ships more than one table, and it is not decoration: without it a declared observation unit cannot
be checked against the marks the view actually drew, which is the check
[render-verification.md](render-verification.md) exists to make. It takes no part in the
distinctness tuple either — two views of the same table can be as distinct as two views of
different ones.

## Embedding

Embed one block per alternative in the deliverable itself, as JSON the harness can parse:

```html
<script type="application/json" class="structural-signature">
{
  "alternative_id": "a2",
  "observation_unit": "group_aggregate",
  "transformation": "rate",
  "transformation_note": "week-over-week percentage change of mean revenue per customer",
  "channels": {"week": "x", "pct_change": "y", "segment": "facet"},
  "question": "Is the volatility of change similar across segments?"
}
</script>
```

## The distinctness rule

Two alternatives count as structurally distinct if and only if at least one holds:

1. Their `observation_unit` values differ.
2. Their `transformation` values differ.
3. Some variable changes channel across a step of the perceptual hierarchy. The channel tiers are:
   `x`, `y`, `facet`, and `order` are position; `size` is area; `color` is color. A variable moving
   between two position channels does not cross a step; a variable moving from `color` to `x`
   does. A variable encoded in one alternative and absent from the other also counts as a
   structural difference.

Variable names in `channels` must be the dataset's column names after transformation. Renaming a
variable does not create a new alternative; the checker compares names literally and cannot police
an alias, so an alias is a lie to the harness, not a loophole.

Any set where two alternatives return the same tuple in the hard fields is a failed set, and the
skill must say so itself before delivering — a cosmetic collapse is self-reported, never
discovered by the reader.

## Minimal-channel activation

When a known phenomenon is present — planted in a calibration fixture or established in the data —
it carries an annotation of the minimal signature features required to reveal it: a `facet` or
`color` channel on the group variable for heterogeneity, an `observation_unit` of `raw_row` or a
distribution transformation for dispersion hidden by the mean, an encoding where the individual
point remains visible for a high-leverage outlier. If no alternative in the set activates the
required feature, the set fails even if every piece is impeccable on its own.
