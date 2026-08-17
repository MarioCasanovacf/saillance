---
name: saillance
description: Choose, design, implement, or review data-visualization encodings so a chart reveals the structure of the data instead of merely looking finished. Use when an analysis, argument, metric comparison, distribution, relationship, time series, or dataset must become visual evidence; when a hypothesis needs views that could refute it; when an existing chart may be the wrong chart despite clean styling; or when interaction, animation, or render-tier choices need justification. Produces two or three structurally distinct rendered alternatives by default. Sister skill of Justesse; on conflict over the visual surface, Justesse prevails. Apply a named personal profile only when the exact personal:<name> flag is explicit and its declaration is complete; this skill ships no profile of its own and stays brand-neutral without one.
---

# Saillance

Turn an analysis into visual evidence. Judge a chart by the correspondence between its encoding and
the structure of the data, not by its surface. Parallax is the method: two or three views of the
same phenomenon, displaced in structure rather than in style, reveal the depth a single view hides.

This is a declarative, reference-only capability. Its reasoning, rules, and acceptance criteria
must remain independent of the model, agent runtime, command-line tool, vendor, and hosting
environment that execute it. Runtime-specific discovery may expose this directory, but it must not
change the skill's semantics or be required by its workflow. Availability of any external
capability — a charting library, browsing, a rendering or screenshot tool — is always conditional
and never assumed.

## Why this skill exists

The capacity to produce analysis, research, and argumentation grew brutally with language models,
and the capacity to represent them visually did not move. The bottleneck moved from reasoning to
representation, and almost nobody has noticed. Arguments that once took a week now arrive in twenty
minutes — and they arrive inside the same default bar chart as always. The form betrays the
content. This skill exists to close that gap: the visualization must live up to the analysis that
produced it.

A design skill judges surface, and a chart is not judged by surface but by whether the encoding
matches the structure of the data. A chart can be impeccable in typography, palette, and ink
discipline and still be the wrong chart, because it aggregated what needed disaggregation or
averaged what needed dispersion. A judge of form applied to a problem of fitness has no instrument
to detect that error. This skill is that instrument; Justesse remains the judge of form.

The naive reading of this ethos produces the inverse disaster. This skill does not ban the bar
chart or any familiar form. Familiarity is a legitimate axis, and there are cases where sorted
bars are the optimal answer and anything more elaborate is the author's vanity paid for by the
reader. The enemy is not the simple form but the form chosen without having considered anything.
The familiar form must be earned: it may ship, but only after alternatives that encoded more
structure were explicitly discarded, and the record of that discard ships with it. Reject with
equal severity the ornament that disguises itself as sophistication: a Sankey where a table
sufficed, a treemap where bars belonged, an illegible chord diagram, any exotic form whose
justification is novelty rather than the structure of the data.

## Bibliography

Each work contributes a distinct operative piece. Consult the one the decision needs.

Every entry below was checked against the source; where a detail could not be confirmed it was
removed rather than kept approximate.

| Work | Operative contribution | Reach for it when |
| --- | --- | --- |
| Jacques Bertin, *Sémiologie graphique: Les diagrammes, les réseaux, les cartes* (Paris: Mouton / Gauthier-Villars, 1967) | Original inventory of visual variables; a channel is apt or inept for a data type independently of the taste of whoever plots. Foundation of the encoding criterion. | Assigning variables to channels. |
| William S. Cleveland & Robert McGill, "Graphical Perception: Theory, Experimentation, and Application to the Development of Graphical Methods," *Journal of the American Statistical Association* 79, no. 387 (1984): 531–554 | Empirical ordering of elementary perceptual tasks, from most to least accurate: position along a common scale; positions along nonaligned scales; length, direction, and angle; area; volume and curvature; shading and color saturation — measured, not postulated. Ties are ranks the paper shares, not an ordering this skill invented. | Ranking candidate encodings; deciding when breaking the hierarchy is a knowing act. |
| Leland Wilkinson, *The Grammar of Graphics*, 2nd ed. (New York: Springer, 2005; 1st ed. 1999) | Decomposition of a graphic into orthogonal syntactic components, each a chapter of the book: data, variables, algebra, scales, statistics, geometry, coordinates, aesthetics, facets. Comparing two alternatives is comparing two specifications; the structural signature borrows four of these components and no more. | Writing or checking structural signatures. |
| Alberto Cairo, *The Functional Art: An Introduction to Information Graphics and Visualization* (Berkeley: New Riders, 2012) | The visualization wheel (fig. 3.2): six axes, twelve poles — abstraction–figuration, functionality–decoration, density–lightness, multidimensionality–unidimensionality, originality–familiarity, novelty–redundancy. It makes visible that the industry default sits at one extreme of every axis at once, by inertia and not by decision. | Locating a design on the axes deliberately. |
| Alberto Cairo, *The Truthful Art: Data, Charts, and Maps for Communication* (Berkeley: New Riders, 2016) | The five qualities: a visualization must be truthful, functional, beautiful, insightful, and enlightening. Justesse answers for the beautiful; this skill answers for the insightful. | Setting the acceptance bar. |
| Edward R. Tufte, *The Visual Display of Quantitative Information*, 2nd ed. (Cheshire, CT: Graphics Press, 2001; 1st ed. 1983) | The data-ink ratio, introduced in the first edition and held here with explicit reserve: a useful heuristic, not a commandment. Taken to the extreme it produces ascetic, illegible charts. | Trimming apparatus — with that reserve stated. |

## Lock the operating mode

Choose one primary mode before any encoding decision. State it and do not silently switch. If two
modes imply materially different deliverables and the request does not resolve them, ask one
focused question.

| Mode | Primary outcome | Required reference |
| --- | --- | --- |
| Alternatives study (default) | Two or three structurally distinct rendered views of one phenomenon, each declaring what it privileges, sacrifices, and could refute | [alternatives-procedure.md](references/alternatives-procedure.md) |
| Hypothesis interrogation | Make an explicit claim refutable: views chosen so that at least one could falsify it | [alternatives-procedure.md](references/alternatives-procedure.md) and [aggregation-traps.md](references/aggregation-traps.md) |
| Encoding review | Diagnose an existing chart for encoding–structure mismatch regardless of its polish | [encoding-criterion.md](references/encoding-criterion.md) |
| Single-view commission | One chart, with the internal comparison still run and the discard record delivered | [alternatives-procedure.md](references/alternatives-procedure.md) |
| Interaction escalation | Justify or reject interaction, animation, and render tier for a view under real volume | [engine-and-interaction.md](references/engine-and-interaction.md) |

After the mode, set the profile separately. This skill ships the profile mechanism and no profile.
Activate `personal:<name>` only when that exact flag is explicit in the request or project
instructions. Never infer it from a person's name, an artifact type, or this skill's availability.
Without the flag, remain brand-neutral. An active flag does not grant a visual system: it opens
Justesse's ten-field declaration, which must be complete and concrete before any encoding decision
is made under the profile, and no unanswered field may be filled by inference, by another profile,
or by this repository's own examples and fixtures. See
[justesse-boundary.md](references/justesse-boundary.md).

## Core workflow

1. **Inspect the data before proposing.** Establish grain, types, group structure, time structure,
   missingness, sample size, and plausible traps. Identify what is real, what is inferred, and
   what remains unknown.
2. **Make the question explicit.** If the user brings a hypothesis, demand it stated before
   plotting. If the user brings only data, choose axes of inquiry that differ from each other,
   not three versions of the same axis.
3. **Generate structurally distinct alternatives.** Follow
   [alternatives-procedure.md](references/alternatives-procedure.md). Differences must live in
   what each view makes visible, never in how it looks.
4. **Emit a structural signature per alternative.** Follow
   [structural-signature.md](references/structural-signature.md): observation unit,
   transformation, channel assignment, and question, machine-readable.
5. **Self-check the set.** If two alternatives share the same hard-field tuple, or no alternative
   activates the minimal channel a present phenomenon requires, the set fails and the skill must
   say so itself before delivering.
6. **Render everything, then measure the render.** No alternative is described in the abstract.
   All views ship in one self-contained HTML file per
   [delivery-contract.md](references/delivery-contract.md). Then check each signature against the
   file it describes, per [render-verification.md](references/render-verification.md): a signature
   verified only against itself proves the producer was consistent, not that the view shows what it
   claims. Where no inspection tool exists, say which checks could not run.
7. **Order and declare.** Order alternatives from greater to lesser informative power with respect
   to the question, and say so openly. Attach the discard record for any familiar form chosen.
8. **Hand the surface to Justesse.** Palette, typography, density, materiality, and the final
   publishability verdict belong to Justesse; see
   [justesse-boundary.md](references/justesse-boundary.md).

## Reference routing

Load only what the active mode needs; every reference is directly linked here.

- Always read [encoding-criterion.md](references/encoding-criterion.md),
  [structural-signature.md](references/structural-signature.md),
  [delivery-contract.md](references/delivery-contract.md),
  [render-verification.md](references/render-verification.md), and
  [justesse-boundary.md](references/justesse-boundary.md).
- Read [alternatives-procedure.md](references/alternatives-procedure.md) for the default mode,
  hypothesis interrogation, and single-view commissions.
- Read [aggregation-traps.md](references/aggregation-traps.md) whenever the data is aggregated,
  grouped, longitudinal, or noisy — before deciding what to disaggregate.
- Read [engine-and-interaction.md](references/engine-and-interaction.md) before adding any
  interaction, animation, or when volume forces a render-tier decision.
- Read [library-selection.md](references/library-selection.md) when implementation begins and the
  environment has declared what is available.
- Read [calibration.md](references/calibration.md) only when running a controlled comparison,
  negative control, blind review, or promotion decision.
- Read [upstream-provenance.md](references/upstream-provenance.md) only for attribution, auditing,
  redistribution, or upstream comparison.

Do not recursively load unrelated files from references.

## Conditional capabilities

Assume no charting library is installed. Selection criteria live in
[library-selection.md](references/library-selection.md); the choice is conditioned on what the
environment declares available, and hand-built SVG through standard DOM APIs is the floor that is
always available in a browser. Use browsing or documentation fetching only when available,
authorized, and necessary. When rendering or screenshot tooling exists, inspect the actual output;
when it does not, say which checks could not run instead of claiming them.

## Delivery contract

Deliver the rendered alternatives in one self-contained HTML file with embedded structural
signatures, the per-view declarations, the ordering rationale, the discard record where a familiar
form was chosen, the result of checking each signature against the render, and any checks that
could not run. For a review-only request, report the
encoding–structure diagnosis without mutating the project unless asked.
