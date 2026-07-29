# Engine and interaction

## Why the browser

Everything this skill produces lives in the browser: JavaScript or TypeScript, SVG or Canvas, real
CSS, web typography. State the justification precisely, because the lazy version contaminates what
follows. Python is a perfectly capable visualization tool — Vega-Lite, Altair, and Plotly prove
it — and the problem with matplotlib is not the language but that nobody fights its defaults: the
tab10 palette, the full frame, scientific notation on the axes, the legend sitting on the data.
The most generic chart in the world comes out, not because the library cannot do more, but because
whoever uses it is never thinking about visualization. What the web stack buys is what a static
file cannot give by definition: genuine interaction, integration with the design system of the
interface that contains the chart, and total control over the render.

## The restrictive criterion

"Exploit the graphics engine" is exactly the instruction that produces fireworks: WebGL for two
hundred points, transitions because the library ships them, six-field tooltips. That is slop with
a better stack. The criterion is restrictive, not permissive:

Every capability the browser offers and paper does not — hover, brushing, cross-filtering,
semantic zoom, animated transition, detail on demand — is justified only when it resolves a
question the static version leaves open.

- **Interaction** only when a real second question exists. If the chart is answered at a glance,
  the hover is surplus.
- **Animation** only when it preserves object identity between two states and the eye needs to
  follow the object; never as an entrance.
- **Detail on demand** only when the detail would damage the first read if always visible, and the
  reader has a concrete reason to request it.
- **Brushing and cross-filtering** only when the linked views exist and answer a question about
  the selected subset.

Efficiency means the minimum technical apparatus that sustains the reading, not the maximum the
engine tolerates.

## Volume under the same logic

- **Aggregate before plotting** when the question is about groups, trends, or distributions rather
  than individual observations; do not ship a hundred thousand marks to answer a question about
  five segments.
- **SVG** is the default: inspectable, styleable, accessible. It stops paying around the low
  thousands of live nodes, when layout and paint dominate.
- **Canvas** takes over from there: tens of thousands of marks, no per-mark DOM cost, at the price
  of losing element-level inspection and CSS.
- **WebGL** is necessary at hundreds of thousands of marks or continuous re-render under
  interaction. Below that scale it is vanity.

The thresholds are orders of magnitude, not contracts; measure when near a boundary. Moving down
the list costs inspectability — never pay that cost before the volume demands it.
