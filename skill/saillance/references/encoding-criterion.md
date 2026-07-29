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

- Order categories by magnitude of the effect under study, never alphabetically. Alphabetical
  order is justified only when lookup by name is the actual task.
- Prefer direct annotation to a legend whenever the number of series permits labels beside the
  marks. A legend is a lookup table the reader pays for on every glance.
- Preserve units, period, sample size, source, and uncertainty on the figure itself.
- Keep scales shared across views that will be compared, whenever the encoding permits it.

## Rejection list

Each rejection has a reason; none is a matter of taste.

| Rejected | Reason |
| --- | --- |
| Decorative gradients on marks | Value ramps imply an order or quantity the data does not carry. |
| 3D without a third variable | The added dimension encodes nothing and distorts position and area judgments. |
| Donut charts | Angle judgment is weak and the hole removes the only anchor; a sorted bar or a labeled number does the job. |
| Truncated axes without signaling | Amplifies differences the data does not support; if truncation is necessary, mark the break visibly. |
| Dual y-axes | The intersection and relative slopes are artifacts of two arbitrary scale choices. Use two aligned panels or index both series. |
| Rainbow ramps for continuous variables | Perceptually non-uniform: equal data steps produce unequal visual steps and spurious boundaries. |

## Color

Palette construction, semantic status color, single-grey discipline, and numeric alignment are
Justesse's jurisdiction and are already legislated there. Do not redefine them here; apply
Justesse's data-visualization rules, and under the exact `personal:mario` flag, Justesse's Mario
semantic map. This skill decides only *which variable* color encodes and whether color is the right
channel for it.
