# Library selection

This skill does not mandate any charting library and does not assume any is installed. The choice
is conditioned on what the environment declares available, exactly as Justesse treats the
availability of browsing or image generation. When nothing is declared, the floor is hand-built
SVG through standard DOM APIs, which is always available in a browser.

## Selection criteria

Reason from the encoding, not from habit:

- **A declarative grammar** suffices when the alternatives use standard encodings — positions,
  lengths, facets, ordinary scales. Grammar-of-graphics libraries express a structural signature
  almost literally, which makes the signature auditable against the code.
- **A reproducible specification** matters when the deliverable must be audited, versioned, or
  re-rendered elsewhere: prefer a library whose chart is a data structure over one whose chart is
  a sequence of imperative calls.
- **Direct DOM manipulation** is warranted when the encoding is genuinely non-standard — a custom
  geometry, a coordinate system no grammar ships, marks whose behavior a specification cannot
  express. Do not reach for it to rebuild a bar chart.
- **A stateful application context** — shared state, frequent updates, performance requirements —
  argues for whatever integration the host application already uses; do not bolt a second
  rendering world onto an app that has one.

## Constraints

- Never install a dependency merely because this skill mentions a capability. If a library is
  needed and absent, say so and either use the floor or ask.
- Example code must be executable and must not depend on any framework to run: plain HTML, inline
  data, standard DOM APIs. A reader should be able to paste it into a file and open it.
- The delivery remains a single self-contained file per
  [delivery-contract.md](delivery-contract.md); a library is acceptable only inlined, and only
  when its license and size permit that.
