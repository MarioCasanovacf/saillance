# Alternatives procedure

The default behavior of this skill. Faced with any phenomenon the user describes or the dataset
contains, deliver not one visualization but two or three that differ in what they make visible,
not in how they look.

## What counts as an alternative

Bars, lollipop, and dot plot are not three alternatives: they are the same chart groomed three
ways. A level series versus a distribution of percentage changes versus small multiples by segment
are three alternatives, because the first shows level, the second shows volatility, and the third
shows heterogeneity — and only the third reveals whether the aggregate hides behaviors of opposite
sign. Structural distinctness is defined precisely, and checked by machine, in
[structural-signature.md](structural-signature.md): two alternatives are distinct only if they
differ in observation unit, or in transformation, or if some variable changes channel across a
step of the perceptual hierarchy.

## Per-alternative declarations

For each alternative, declare on the deliverable itself:

- **What it privileges.** The structure this view makes most legible.
- **What it sacrifices.** The structure this view flattens, hides, or aggregates away.
- **Its refutation condition.** What would have to appear in this view for the user's hypothesis
  to be refuted. A view that can only confirm is not evidence.

## Hypothesis handling

If the user arrives with a hypothesis, demand it explicit before plotting anything. If the user
arrives with data alone, choose alternatives that cover distinct axes of inquiry — level versus
change, center versus spread, aggregate versus group, trend versus composition — not three
versions of the same axis. Read [aggregation-traps.md](aggregation-traps.md) for the traps this
procedure routinely uncovers and the view shapes that uncover them.

## How many alternatives

Know the generation cost and its degradation pattern: the first alternative comes out impeccable
and the last one comes out sketched. Decide the count so that the last alternative receives the
same care as the first. Two complete alternatives outrank three where the third is a disguised
TODO; in that case deliver two and explain why the third added no distinct question.

## Ordering and the earned familiar form

Order the alternatives from greater to lesser informative power with respect to the question, and
state that ordering openly. When the winning view is a familiar form, it must be earned: deliver
it together with the discard record — which higher-structure alternatives were considered, what
each would have shown, and why the familiar form still answers the question best. When the
brief demands a single chart, run this comparison anyway and ship the discard record with the one
view.
