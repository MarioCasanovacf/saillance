# Aggregation traps

The traps the alternatives procedure routinely uncovers. For each: what it is, and which view
shape exposes it. These are the errors a surface-perfect chart cannot detect about itself.

## Aggregation changes associations

Correlations and trends measured on aggregates routinely differ in strength — and can differ in
sign — from the same measures inside the groups that compose them. Any conclusion drawn at one
level of aggregation is a claim about that level only. Exposing view: the same relationship
plotted at both levels, side by side with shared scales.

## Simpson's paradox

The limiting case: every subgroup moves in one direction while the aggregate moves in the other,
because group weights shift. A single aggregate series is structurally incapable of revealing it.
Exposing view: `facet` or `color` on the group variable, with the aggregate shown alongside so the
reversal is visible rather than asserted.

## Survivorship in time series

A series built from entities that exist today, projected backward, shows the history of survivors
— attrition is invisible and the past looks better or worse than it was. Exposing views: cohort
entry and exit made explicit, or the series recomputed on a fixed cohort, compared against the
naive series.

## The mean hides dispersion

Two groups with identical means can have incomparable spreads, and decisions that depend on tail
behavior cannot be read from centers. Exposing view: a representation of the distribution — raw
points, histogram, quantiles — not only of the center.

## High-leverage outliers

One extreme observation can carry a mean, a trend line, or a correlation on its own. Exposing
view: an encoding where the individual point remains visible, paired with a center-comparison
(mean against median) so the leverage is quantified rather than suspected.

## The seduction of pattern in noise

Small samples, zoomed axes, and smoothed lines manufacture patterns the data does not contain.
Before narrating a wiggle, show the uncertainty: sample size on the figure, intervals in the
geometry, or a comparison view against reshuffled or reference data that shows what pure noise
looks like at this n.
