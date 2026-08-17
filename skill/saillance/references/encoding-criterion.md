# Encoding criterion

The core of this skill is a criterion for encodings, not a catalog of chart types. A chart type is
what an encoding looks like after the decisions are made; make the decisions.

## Channel aptitude by variable type

Following Bertin: a visual channel is apt or inept for a data type independently of taste.

| Variable type | Apt channels | Inept channels |
| --- | --- | --- |
| Quantitative | Position on a common scale, then length | Hue alone, shape, area for precise comparison |
| Ordered | Position, lightness/value, size | Unordered hue, shape |
| Nominal | Spatial grouping, hue (few categories), shape, facet | Lightness ramps, size (implies order that does not exist) |
| Temporal | Position on a shared time axis with intervals preserved | Angle, discontinuous or reversed time position |

## The measured hierarchy

Cleveland and McGill ordered the elementary perceptual tasks from most to least accurate:
position along a common scale; positions along nonaligned scales; length, direction, and angle
(one shared rank); area; volume and curvature; shading and color saturation. Put the variable
that answers the question on the most precise channel it can occupy. Demote a variable down the
hierarchy only for a stated reason.

Breaking the hierarchy is allowed as a knowing act. A choropleth encodes quantity in color because
position is already spent on geography; a dense heatmap trades per-cell precision for pattern
coverage. In both cases the break is chosen and stated, not inherited from a template.

## Composition discipline

Two rules live here because they are structural — they decide what the reader can compare, not how
the figure looks:

- Order categories by magnitude of the effect under study, never alphabetically. Alphabetical
  order is justified only when lookup by name is the actual task.
- Keep scales shared across views that will be compared, whenever the encoding permits it. Where a
  scale cannot be shared, say so on the figure.

The rest of composition discipline is legislated in Justesse's data-visualization reference and
applied from there, not restated here: direct annotation over a legend and when a group legend is
still required, naming the salient observations in a point cloud, anchoring numeric labels to the
mark they describe, one grey data encoding per chart, stable categorical order across views, and
carrying unit, period, source, sample size, freshness, and uncertainty on the figure. This skill
asserts one thing about that last item and asserts it as structure rather than as style: a view
whose units, period, or sample size are absent cannot be checked, and an uncheckable view is not
evidence whatever its polish.

## Rejection list

Two jurisdictions reject overlapping things for different reasons, and the split is worth keeping
straight rather than blurring into one list. Justesse rejects a form because of what it does to the
surface; this skill rejects a form because of what it does to the correspondence between the
encoding and the structure of the data. Where both reject, they do not disagree, and on any
conflict Justesse prevails.

These three are structural, and they are this skill's to enforce:

| Rejected | Structural reason |
| --- | --- |
| Truncated axes without signaling | Amplifies differences the data does not support: the mark length stops standing for the quantity. If truncation is necessary, mark the break visibly. |
| Dual y-axes | The intersection and the relative slopes are artifacts of two arbitrary scale choices, so the comparison the reader makes is one the data never made. Use two aligned panels or index both series. |
| Rainbow ramps for continuous variables | Perceptually non-uniform: equal data steps produce unequal visual steps and spurious boundaries, so the channel misreports the quantity it carries. |

Decorative gradients on marks, 3D without a third variable, donut charts, gauges, radar charts, and
decorative area fills are rejected in Justesse's data-visualization reference. Apply them from
there. Where an exotic form is proposed, this skill still asks its own question first — whether the
structure of the data demands it — per the ornament clause in SKILL.md.

## Color

Palette construction, semantic status color, single-grey discipline, and numeric alignment are
Justesse's jurisdiction and are already legislated there. Do not redefine them here; apply
Justesse's data-visualization rules, and under the exact `personal:<name>` flag, the semantic
values that profile's declaration fixes. This skill decides only *which variable* color encodes and whether color is the right
channel for it.
