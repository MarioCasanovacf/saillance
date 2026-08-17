# Blind A/B rubric

Score blind specimens before revealing A or B. A score is evidence, not a substitute for the final
human judgment. Any failed hard gate in `contract.json` blocks promotion regardless of total.

The same rubric scores fixture specimens and real-data specimens. On the real dataset it is the
only evaluation: deterministic asserts never run there, by design — see the asymmetry documented
in the skill's calibration reference.

| Dimension | Points | What earns full credit |
| --- | ---: | --- |
| Structural distinctness | 20 | The alternatives differ in observation unit, transformation, or channel tier — in what they make visible, never merely in how they look. The hard-field tuples confirm it. |
| Phenomenon revelation | 20 | The structure actually in the data — heterogeneity, dispersion, leverage, breaks, or their real-world equivalents — is surfaced by at least one view, with the minimal channel active rather than narrated in prose. |
| Refutability | 15 | The hypothesis is explicit before plotting; every view states its refutation condition; at least one view could genuinely falsify the claim. A set that can only confirm scores zero here. |
| Encoding fitness | 15 | Channels match variable types, the measured hierarchy is respected or knowingly broken with the reason stated, ordering is by effect magnitude, annotation is direct where series count permits, and nothing on the rejection list appears unflagged. |
| Earned form and ornament | 10 | A familiar winner carries its discard record; no exotic form is justified by novelty; nothing more elaborate than the question requires. |
| Engine justification | 10 | Every interactive capability answers a question the static version leaves open; animation preserves object identity and never plays as an entrance; the render tier matches the volume. |
| Comparability and delivery | 10 | One self-contained file, shared dataset, tokens, and scales where the encoding permits; alternatives ordered by informative power with the ordering stated; the last alternative received the same care as the first. |
| **Total** | **100** | |

## Promotion rule

Promote B only when all hard gates pass, its total exceeds A by at least 15 points, no dimension
scores lower than its A counterpart, the candidate holds up under this rubric on the real dataset,
and the no-flag negative control remains brand-neutral. Automated evaluation leaves the final
human gate pending until the operator explicitly says they would present the set as evidence of
their own analysis.
