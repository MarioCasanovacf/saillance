# Delivery contract

## One self-contained file

All alternatives are rendered; none is described in the abstract hoping the user imagines it. They
ship together in a single self-contained HTML file, with no build step and no runtime dependency,
so it opens identically as an artifact, as a local file, or pasted into any editor. This is a
requirement of agnosticism, not an aesthetic preference: the deliverable must not care which
agent, host, or viewer opens it.

## Shared substrate

The alternatives share one in-memory dataset, one set of design tokens, one typography, and one
palette. They share scales whenever the encoding permits it, so that what the user compares is the
content and not the style. Where a scale cannot be shared — a distribution view against a level
view — say so on the figure.

## What the file contains

- Every rendered alternative, ordered from greater to lesser informative power with respect to the
  question, with the ordering stated openly.
- The per-view declarations from
  [alternatives-procedure.md](alternatives-procedure.md): privileges, sacrifices, refutation
  condition — visible on the page, next to each view.
- One machine-readable structural signature per alternative, embedded per
  [structural-signature.md](structural-signature.md).
- The discard record when a familiar form was chosen.
- The data provenance: source, period, units, sample size, and any transformation applied before
  the file was built.
- Checks that could not run, stated instead of claimed.

Mark the data so the file can be measured rather than described. Each alternative sits in an
element carrying `data-alt` with its signature's `alternative_id`, and every data mark carries
`data-mark` naming the observation it draws; axes, gridlines, reference lines, and labels carry no
`data-mark` because they are apparatus. See [render-verification.md](render-verification.md) for
what an instrument does with those marks and for what it must report as unmeasured.

Mark the analytical apparatus so a blind-reading packet can be built mechanically: signature
blocks carry `class="structural-signature"`, per-view declarations `class="declares"`, the discard
record `class="discard-record"`, and the ordering rationale `class="ordering-rationale"`. Keep
each of these in its own element with the class on the opening tag, because independent
verification strips exactly those nodes before a blind reader sees the file.

## Skeleton

```html
<!doctype html>
<meta charset="utf-8">
<title>Study — revenue by segment</title>
<style>/* tokens, typography, layout — inline */</style>
<script type="application/json" id="dataset">[ /* frozen rows, inline */ ]</script>

<section data-alt="a1">
  <h2>1 · Small multiples by segment</h2>
  <p class="declares">Privileges heterogeneity; sacrifices aggregate legibility;
     refuted if all panels move together.</p>
  <svg viewBox="0 0 720 240"></svg>
  <script type="application/json" class="structural-signature">{ "alternative_id": "a1",
    "observation_unit": "group_aggregate", "transformation": "aggregate",
    "channels": {"week": "x", "revenue": "y", "segment": "facet"},
    "question": "Do segments move together or apart?" }</script>
</section>
<!-- a2, a3 … same pattern, same dataset, shared scales where the encoding permits -->
<script>/* plain DOM/SVG rendering from #dataset — no framework required */</script>
```

The skeleton above is a fragment. Two complete files that open in a browser live in
`harness/specimens/`: one that satisfies this contract and one built to fail a single named gate.
Read them as proof that the contract is implementable and as the input to the blind-reader loop —
not as a shape to copy. Their view shapes were derived from their questions, and yours must be too;
`harness/specimens/README.md` states that risk and how the pair is built to resist it.

## Surface

The visual quality of the page — palette, typography, density, materiality, numeric alignment —
is judged by Justesse's rules, under the jurisdiction split in
[justesse-boundary.md](justesse-boundary.md). This skill's contract ends where the encoding ends.
