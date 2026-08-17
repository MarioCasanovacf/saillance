# Render verification

A structural signature is a claim about a render. The claim and the render are produced by the
same party, at the same time, with nothing between them — so a signature checked only against
itself proves that the producer was consistent, not that the view shows what it says it shows.
Verify in the other direction: measure the delivered file and check the declaration against it.

The failure this prevents is not exotic. A view can declare `observation_unit: raw_row` and draw
five marks over sixteen rows, or declare a variable on `x` and put every mark in one column, and
be internally impeccable: valid signature, distinct from its siblings, minimal channel satisfied,
apparatus complete. Everything upstream of the render agrees, because everything upstream of the
render is the same claim restated.

## Make the render measurable

The deliverable must be inspectable without a human reading it. Three requirements, none of which
constrains the design:

- Each alternative sits in its own element carrying `data-alt` with the alternative's id, matching
  its signature's `alternative_id`, and holds exactly one figure.
- Every data mark carries `data-mark` with the identity of the observation it draws — the row key,
  the group name, the period. Axes, gridlines, reference lines, labels, and annotations carry no
  `data-mark`: they are apparatus, and an instrument that counts them as marks counts wrong.
- When the deliverable inlines more than one table, each signature names the one it consumes in
  `source_table`. A declared unit cannot be checked against the marks drawn without knowing which
  rows the view was drawn from.

## What a render check must answer

| Question | How the render answers it |
| --- | --- |
| Does the mark count match the declared unit? | `raw_row` and `rank_position` draw one mark per row; `period_delta` draws one fewer; `group_aggregate` never draws more marks than there are rows. |
| Is a declared position channel realized? | The marks realize at least as many distinct positions on that channel as the variable takes values in the shipped data. |
| Is a ranked view drawn in rank order? | The encoded extent is monotone in document order. |
| Does every mark stay inside the frame? | No mark's box falls outside the declared viewport of the figure. |
| Is the text legible at the delivered size? | Every label clears a stated minimum at a stated viewport width, measured after the figure is scaled, not as authored. |
| Does any label sit on another? | No two text boxes overlap once wrapped and rendered. |

Ground the channel question in the data rather than in the geometry alone. A view whose marks
share one position is not automatically broken: two groups with an identical mean are supposed to
draw two bars of the same height, and that identity is usually the finding. The check is that the
render realizes the variation the data actually holds.

## Report what could not be measured

Some claims a signature makes are not measurable by an inspection of this kind — a variable on
`facet`, `color`, or `size`, or a derived quantity that appears in no shipped column. Name each one
as unchecked. An instrument that stays silent about what it did not examine reports a clean bill
that covers less than the reader assumes, and the gap is discovered by whoever trusted it.

The same applies when no inspection tool is available at all. State which checks could not run,
next to the deliverable, instead of describing the file as verified.

## Where this sits

This is a check on the correspondence between the declaration and the artifact, which is this
skill's jurisdiction. It is not a visual-quality check: whether the result is well composed,
correctly coloured, and publishable remains Justesse's, and on conflict Justesse prevails.
