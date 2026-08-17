#!/usr/bin/env python3
"""Deterministic static checks for this skill. Standard library only.

The skill directory is discovered, never hardcoded, so renaming the skill touches no line here.
"""

import hashlib
import json
import re
from pathlib import Path

import blind_reader
import render_check
import serenissima_adapter
import signature

ROOT = Path(__file__).resolve().parents[1]
SKILL = next(p for p in (ROOT / "skill").iterdir() if p.is_dir())
HARNESS = Path(__file__).parent
CONTRACT = json.loads((HARNESS / "contract.json").read_text(encoding="utf-8"))
FIXTURE = json.loads((HARNESS / "fixture.json").read_text(encoding="utf-8"))
skill_text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
references = SKILL / "references"
texts = {
    path.name: " ".join(path.read_text(encoding="utf-8").split())
    for path in references.glob("*.md")
}
skill_flat = " ".join(skill_text.split())
checks: list[tuple[str, bool]] = []


def check(name: str, condition: bool) -> None:
    checks.append((name, bool(condition)))


# --- Routing contract -------------------------------------------------------
linked = set(re.findall(r"\]\(references/([a-z0-9-]+\.md)\)", skill_text))
check("all references directly linked", linked == set(texts))
check("mode lock present", "Lock the operating mode" in skill_flat)
check("no silent mode switch", "do not silently switch" in skill_flat)

# --- Ethos in the contract itself ------------------------------------------
check("bottleneck thesis in SKILL.md", "The bottleneck moved from reasoning to representation" in skill_flat)
check("form betrays content", "The form betrays the content" in skill_flat)
check("gap-closing purpose", "the visualization must live up to the analysis that produced it" in skill_flat)
check("instrument versus judge of form", "This skill is that instrument; Justesse remains the judge of form" in skill_flat)

# --- Familiar form earned, ornament rejected --------------------------------
check("bar chart not banned", "does not ban the bar chart" in skill_flat)
check("familiar form earned", "The familiar form must be earned" in skill_flat)
check("discard record required", "explicitly discarded" in skill_flat and "record of that discard" in skill_flat)
check("ornament rejected", all(phrase in skill_flat for phrase in ("a Sankey where a table sufficed", "a treemap where bars belonged", "chord diagram")))

# --- Bibliography, operative and verified -----------------------------------
check("Bertin 1967", "Bertin" in skill_flat and "1967" in skill_flat)
check("Cleveland and McGill 1984 JASA", all(term in skill_flat for term in ("Cleveland", "McGill", "Journal of the American Statistical Association", "531")))
check("measured not postulated", "measured, not postulated" in skill_flat)
check("verified task ordering in bibliography", "positions along nonaligned scales" in skill_flat and "length, direction, and angle" in skill_flat)
check("Wilkinson grammar", "Wilkinson" in skill_flat and "The Grammar of Graphics" in skill_flat)
check("Cairo wheel six axes", all(axis in skill_flat for axis in ("abstraction", "figuration", "density", "lightness", "multidimensionality", "unidimensionality", "originality", "familiarity", "novelty", "redundancy")))
check("Truthful Art five qualities", all(quality in skill_flat for quality in ("truthful", "functional", "beautiful", "insightful", "enlightening")))
check("Tufte with reserve", "a useful heuristic, not a commandment" in skill_flat)

# --- Encoding criterion -----------------------------------------------------
encoding = texts["encoding-criterion.md"]
check("criterion not catalog", "criterion for encodings, not a catalog of chart types" in encoding)
check("hierarchy stated as in the source", "position along a common scale" in encoding.casefold())
check("shared third rank preserved", "length, direction, and angle (one shared rank)" in encoding)
check("knowing break allowed", "Breaking the hierarchy is allowed as a knowing act" in encoding)
check("order by magnitude", "never alphabetically" in encoding)
check("shared scales structural", "Keep scales shared across views that will be compared" in encoding)
for rejected in ("Truncated axes", "Dual y-axes", "Rainbow ramps"):
    check(f"rejects {rejected.casefold()} on structural grounds", rejected in encoding)
check("structural reasons given", "Structural reason" in encoding and "the mark length stops standing for the quantity" in encoding)
for deferred in ("Decorative gradients", "3D without a third variable", "donut", "gauges", "radar"):
    check(f"defers {deferred.casefold()} to Justesse", deferred in encoding)
check("surface rejections handed over, not restated", "rejected in Justesse's data-visualization reference" in encoding)
check("composition discipline deferred", "legislated in Justesse's data-visualization reference and applied from there, not restated here" in encoding)
check("evidence on the figure kept as structure", "an uncheckable view is not evidence" in encoding)
check("color deferred to Justesse", "Do not redefine them here" in encoding)

# --- Alternatives procedure -------------------------------------------------
alternatives = texts["alternatives-procedure.md"]
check("two or three by default", "two or three that differ in what they make visible" in alternatives)
check("cosmetic non-alternatives named", "the same chart groomed three ways" in alternatives)
check("structural example triple", "level" in alternatives and "volatility" in alternatives and "heterogeneity" in alternatives)
check("privileges and sacrifices", "What it privileges" in alternatives and "What it sacrifices" in alternatives)
check("refutation condition", "refutation condition" in alternatives.casefold())
check("confirm-only is not evidence", "A view that can only confirm is not evidence" in alternatives)
check("hypothesis demanded explicit", "demand it explicit before plotting" in alternatives)
check("distinct axes of inquiry", "not three versions of the same axis" in alternatives)
check("degradation budget", "the last alternative receives the same care as the first" in alternatives)
check("two complete outrank three", "Two complete alternatives outrank three" in alternatives)
check("ordering by informative power", "informative power" in alternatives)

# --- Structural signature ---------------------------------------------------
sig_text = texts["structural-signature.md"]
spec = CONTRACT["structural_signature"]
check("four fields declared", all(field in sig_text for field in spec["fields"]))
check("observation units enumerated", all(unit in sig_text for unit in spec["observation_units"]))
check("machine readable embedding", "application/json" in sig_text and "structural-signature" in sig_text)
check("variable aliasing forbidden", "Renaming a variable does not create a new alternative" in sig_text)
check("distinctness rule stated", "if and only if" in sig_text)
check("self-reported failure", "the skill must say so itself before delivering" in sig_text)
check("minimal channel activation", "the set fails even if every piece is impeccable" in sig_text)

# --- Aggregation traps ------------------------------------------------------
traps = texts["aggregation-traps.md"]
check("Simpson documented", "Simpson" in traps)
check("aggregation changes associations", "Aggregation changes associations" in traps)
check("survivorship documented", "Survivorship" in traps)
check("dispersion documented", "The mean hides dispersion" in traps)
check("outlier leverage documented", "High-leverage outliers" in traps)
check("noise seduction documented", "seduction of pattern in noise" in traps.casefold())

# --- Engine and interaction -------------------------------------------------
engine = texts["engine-and-interaction.md"]
check("python capable, defaults the problem", "not the language but that nobody fights its defaults" in engine)
check("web stack rationale", "genuine interaction" in engine and "total control over the render" in engine)
check("restrictive criterion", "restrictive, not permissive" in engine)
check("slop with a better stack", "slop with a better stack" in engine)
check("static open question rule", "resolves a question the static version leaves open" in engine)
check("animation object identity", "preserves object identity" in engine and "never as an entrance" in engine)
check("hover surplus rule", "answered at a glance" in engine)
check("efficiency minimum apparatus", "minimum technical apparatus that sustains the reading" in engine)
check("aggregate before plotting", "Aggregate before plotting" in engine)
check("render tiers", "SVG" in engine and "Canvas" in engine and "WebGL" in engine)
check("webgl vanity threshold", "it is vanity" in engine)

# --- Library selection ------------------------------------------------------
library = texts["library-selection.md"]
check("no library mandated", "does not mandate any charting library" in library)
check("nothing assumed installed", "does not assume any is installed" in library)
check("availability conditional", "conditioned on what the environment declares available" in library)
check("declarative grammar criterion", "declarative grammar" in library)
check("reproducible spec criterion", "reproducible specification" in library)
check("direct DOM criterion", "genuinely non-standard" in library)
check("stateful app criterion", "stateful application context" in library)
check("framework-free examples", "must not depend on any framework to run" in library)

# --- Delivery contract ------------------------------------------------------
delivery = texts["delivery-contract.md"]
check("single self-contained file", "single self-contained HTML file" in delivery)
check("no build step", "no build step" in delivery and "no runtime dependency" in delivery)
check("agnosticism not aesthetics", "requirement of agnosticism, not an aesthetic preference" in delivery)
check("shared substrate", "share one in-memory dataset" in delivery.casefold() or "one in-memory dataset" in delivery)
check("shared scales for comparison", "compares is the content and not the style" in delivery)
check("all alternatives rendered", "none is described in the abstract" in delivery)

# --- Justesse boundary ------------------------------------------------------
boundary = texts["justesse-boundary.md"]
check("Justesse keeps visual judgment", "Justesse keeps visual judgment" in boundary)
check("no double legislation", "does not re-legislate" in boundary)
check("encoding jurisdiction", "Whether the encoding corresponds to the structure of the data" in boundary)
check("border redrawn against upstream data-viz", "Upstream now carries a data-visualization reference of its own" in boundary)
check("one rule one owner", "One rule may not sit in both" in boundary and "A rule restated in both trees will drift" in boundary)
check("catalogue is upstream's", "the default form per analytical job" in boundary)
check("precedence clause", "on conflict, Justesse prevails" in boundary)
check("profile mechanism defined in Justesse", "mechanism is defined in Justesse, not here" in boundary)
check("no bundled profile", "neither repository ships a profile" in boundary)
check("declaration precedes application", "grants no visual system" in boundary and "ten-field declaration" in boundary)
check("incomplete declaration blocks", "blocked task, not a license to improvise" in boundary)
check("declaration is not stored here", "belongs to its owner, not to a public tree" in boundary)
check("exact flag only", "exact flag is explicit" in boundary and "never infer" in boundary.casefold())
check("no-flag neutrality", "remain brand-neutral" in boundary)
check("negative control", "no-flag negative control" in boundary)
check("contract ships no profile", CONTRACT["activation"]["ships_bundled_profile"] is False and CONTRACT["activation"]["declaration_required"] is True)
check("contract flag is generic", CONTRACT["activation"]["flag"] == "personal:<name>")
check("human gate is a role, not a person", "operator" in CONTRACT["human_gate"] and "Not: is it good" in CONTRACT["human_gate"])

# --- Calibration asymmetry --------------------------------------------------
calibration = texts["calibration.md"]
check("two data bodies", "Two data bodies, two functions" in calibration)
check("planted fixture asserts only", "Deterministic tests run only against this fixture" in calibration)
check("real data no asserts", "never scored with deterministic asserts" in calibration)
check("overfitting function", "learned to pass its own exam" in calibration)
check("planted proves nothing", "only recovers what one planted proves nothing" in calibration)
check("negative control in procedure", "negative control" in calibration)
check("human gate retained", "Automated scoring is evidence, not authorship" in calibration)
check("no specimen leakage", "Do not copy specimen-specific values into the skill" in calibration)

# --- Provenance -------------------------------------------------------------
provenance = texts["upstream-provenance.md"]
check("justesse pinned", "https://github.com/MarioCasanovacf/justesse" in provenance and "17ae0ce62b828c125150254a72bc7b0334df9b45" in provenance)
check("taste-skill chain retained", "b17742737e796305d829b3ad39eda3add0d79060" in provenance)
check("impeccable chain retained", "https://github.com/pbakaus/impeccable" in provenance and "c8f476b330395031bc8f7a7aee8d848bc85c81e4" in provenance)
check("apache upstream not restated as MIT", "Apache-2.0" in provenance)
check("license chain file", "LICENSE.upstream" in provenance)
apache_chain = (SKILL / "LICENSE.upstream-impeccable").read_text(encoding="utf-8")
check("apache license carried in full", "Apache License" in apache_chain and "TERMS AND CONDITIONS" in apache_chain)

# --- Realworld dataset frozen ----------------------------------------------
realworld = HARNESS / CONTRACT["realworld"]["file"]
digest = hashlib.sha256(realworld.read_bytes()).hexdigest()
check("realworld dataset frozen by hash", digest == CONTRACT["realworld"]["sha256"])
check("realworld evaluated blind only", "blind rubric only" in CONTRACT["realworld"]["evaluation"])

# --- Signature checker self-tests -------------------------------------------
BARS = {"alternative_id": "bars", "observation_unit": "group_aggregate", "transformation": "aggregate",
        "channels": {"segment": "y", "value": "x"}, "question": "Which segment is largest?"}
LOLLIPOP = {"alternative_id": "lollipop", "observation_unit": "group_aggregate", "transformation": "aggregate",
            "channels": {"segment": "y", "value": "x"}, "question": "Which segment is largest?"}
DELTAS = {"alternative_id": "deltas", "observation_unit": "period_delta", "transformation": "rate",
          "channels": {"week": "x", "pct_change": "y"}, "question": "How volatile is the change?"}
FACETED = {"alternative_id": "faceted", "observation_unit": "group_aggregate", "transformation": "aggregate",
           "channels": {"week": "x", "value": "y", "segment": "facet"}, "question": "Do segments diverge?"}
RAW = {"alternative_id": "raw", "observation_unit": "raw_row", "transformation": "identity",
       "channels": {"region": "x", "monthly_revenue": "y"}, "question": "What does each account look like?"}
RANKED = {"alternative_id": "ranked", "observation_unit": "rank_position", "transformation": "rank",
          "channels": {"account_id": "order", "minutes": "x"}, "question": "Who carries the mean?"}
CROSSING_A = {"alternative_id": "xa", "observation_unit": "group_aggregate", "transformation": "aggregate",
              "channels": {"week": "x", "value": "y", "segment": "color"}, "question": "q"}
CROSSING_B = {"alternative_id": "xb", "observation_unit": "group_aggregate", "transformation": "aggregate",
              "channels": {"week": "x", "value": "y", "segment": "facet"}, "question": "q"}

check("cosmetic pair is not distinct", not signature.structurally_distinct(BARS, LOLLIPOP))
check("transformation difference is distinct", signature.structurally_distinct(BARS, DELTAS))
check("tier crossing is distinct", signature.structurally_distinct(CROSSING_A, CROSSING_B))
check("cosmetic set fails", any("cosmetic collapse" in f for f in signature.validate_set([BARS, LOLLIPOP])))
phenomena = FIXTURE["planted_phenomena"]
good_set = [FACETED, DELTAS, RAW, RANKED]
check("good set passes all phenomena", signature.validate_set(good_set, phenomena) == [])
blind_set = [BARS, DELTAS]
blind_failures = signature.validate_set(blind_set, phenomena)
check("set without segment channel fails Simpson", any("sign_reversal_across_segments" in f for f in blind_failures))
check("set without raw rows fails dispersion", any("dispersion_hidden_by_mean" in f for f in blind_failures))

# --- Blind-reader contract and reference implementation ---------------------
contract_doc = (HARNESS / "blind-reader.md").read_text(encoding="utf-8")
contract_flat = " ".join(contract_doc.split())
check("blind contract: producer is not approver", "Producer ≠ approver, always" in contract_flat)
check("blind contract: forbidden inputs listed", "must not receive" in contract_flat and "blind_evidence_keys" in contract_flat)
check("blind contract: response format defined", '"findings"' in contract_flat and '"reader"' in contract_flat)
check("blind contract: unprompted criterion", "named unprompted" in contract_flat)
check("blind contract: local always available", "fully functional without any external harness" in contract_flat)
check("blind contract: delegation optional", "governance optimization, not a requirement" in contract_flat)
check("calibration points to blind reader", "blind-reader.md" in texts["calibration.md"])
check("delivery marks strippable apparatus", all(marker in texts["delivery-contract.md"] for marker in blind_reader.STRIP_CLASSES))

SPECIMEN = (
    '<h2>View</h2><svg viewBox="0 0 10 10"></svg>'
    '<p class="declares">refuted if all panels move together</p>'
    '<script type="application/json" class="structural-signature">{"question": "Do segments diverge?"}</script>'
    '<aside class="discard-record">bars were discarded because…</aside>'
    '<p class="caption">Weekly revenue, 2026-W01 to 2026-W08, n=200. Source: fixture.</p>'
)
packet = blind_reader.build_packet(SPECIMEN)
check("packet keeps marks and captions", "<svg" in packet and "Source: fixture." in packet)
check("packet strips declarations", "refuted if all panels" not in packet)
check("packet strips signatures", "Do segments diverge" not in packet)
check("packet strips discard record", "discarded because" not in packet)

phenomena_list = FIXTURE["planted_phenomena"]
GOOD_FINDINGS = {
    "reader": "reader-1", "producer": "producer-1", "specimen": "specimen-1",
    "findings": [
        {"statement": "Each segment rises while the aggregate falls; the customer mix shift explains it.", "view": "a1", "confidence": "high"},
        {"statement": "The two regions share a mean near 100 but the spread differs enormously.", "view": "a3", "confidence": "high"},
        {"statement": "One extreme account pulls the mean far above the median.", "view": "a3", "confidence": "medium"},
        {"statement": "Signups rise until W07 and then decline; the slope changes sign.", "view": "a2", "confidence": "high"},
    ],
}
STYLE_FINDINGS = {
    "reader": "reader-1", "producer": "producer-1", "specimen": "specimen-2",
    "findings": [{"statement": "The typography is clean and the palette is restrained.", "view": "a1", "confidence": "high"}],
}
SELF_READ = dict(GOOD_FINDINGS, reader="producer-1")
good_report = blind_reader.score(GOOD_FINDINGS, FIXTURE)
check("blind scorer passes real findings", good_report["passed"] and all(v == "named" for v in good_report["phenomena"].values()))
style_report = blind_reader.score(STYLE_FINDINGS, FIXTURE)
check("blind scorer fails style-only findings", not style_report["passed"] and all(v == "missed" for v in style_report["phenomena"].values()))
self_report = blind_reader.score(SELF_READ, FIXTURE)
check("blind scorer refuses producer as reader", not self_report["passed"] and "producer" in self_report["governance"])
check("every phenomenon carries blind keys", all(p.get("blind_evidence_keys", {}).get("any_of") for p in phenomena_list))

# --- Serenissima adapter: optional, detectable, routing only ----------------
import os as _os
_saved = _os.environ.pop("SERENISSIMA_HARNESS", None)
try:
    _os.environ["SERENISSIMA_HARNESS"] = str(HARNESS / "nonexistent-harness-root")
    check("adapter rejects invalid mount", serenissima_adapter.detect() is None)
finally:
    _os.environ.pop("SERENISSIMA_HARNESS", None)
    if _saved is not None:
        _os.environ["SERENISSIMA_HARNESS"] = _saved
adapter_doc = serenissima_adapter.__doc__ or ""
check("adapter routes execution only", "routes execution" in adapter_doc and "semantics of record" in adapter_doc)
check("adapter is optional by contract", CONTRACT["blind_reader"]["serenissima_adapter"]["optional"] is True)
check("contract governance flag", CONTRACT["blind_reader"]["producer_is_not_approver"] is True)

# --- Lexical scoring presented as a screen, never as verification -----------
for label, document in (
    ("blind-reader contract", contract_flat),
    ("calibration reference", texts["calibration.md"]),
):
    check(f"{label}: screen not verification", "screen, not a verification of legibility" in document)
    check(f"{label}: lexical limits stated", "lexical" in document.casefold())
check("blind contract: screen is wrong in both directions", "False negative" in contract_flat and "False positive" in contract_flat)
check("blind contract: no self-exam optimization", "learning to pass your own exam" in contract_flat)
check("calibration: no promotion on lexical agreement", "No promotion ever rests on lexical agreement alone" in texts["calibration.md"])
check("scorer docstring is honest", "screen, not a verification of legibility" in (blind_reader.statement_matches.__doc__ or ""))

# --- Golden specimens: real output, gates that actually close ---------------
SPECIMENS = HARNESS / "specimens"
manifest = json.loads((SPECIMENS / "manifest.json").read_text(encoding="utf-8"))
entries = {entry["expectation"]: entry for entry in manifest["specimens"]}
SIGNATURE_BLOCK = re.compile(r"class=\"structural-signature\">\s*(\{.*?\})\s*</script>", re.DOTALL)


def specimen_signatures(entry):
    text = (SPECIMENS / entry["file"]).read_text(encoding="utf-8")
    return [json.loads(block) for block in SIGNATURE_BLOCK.findall(text)]


def specimen_scope(entry):
    """Derived from the tables the specimen consumes, never from a declared list."""
    return blind_reader.scope_for_specimen(FIXTURE, entry["file"], manifest)


def scoped_phenomena(entry):
    wanted = specimen_scope(entry)
    return [p for p in FIXTURE["planted_phenomena"] if p["phenomenon_id"] in wanted]


check("specimens: manifest lists a passing and a failing case", set(entries) == {"pass", "fail"})
check("specimens: files exist", all((SPECIMENS / e["file"]).is_file() for e in entries.values()))
check("specimens: declared as calibration cases, not forms to imitate", "calibration cases, not shapes to imitate" in json.dumps(manifest))
check("specimens: findings are declared fixtures, not verdicts", "not produced by an independent reader" in manifest["findings_are_fixtures"])

passing_signatures = specimen_signatures(entries["pass"])
check("passing specimen: every signature valid", all(signature.validate_signature(s) == [] for s in passing_signatures))
check("passing specimen: set clears its scoped gates", signature.validate_set(passing_signatures, scoped_phenomena(entries["pass"])) == [])
passing_text = (SPECIMENS / entries["pass"]["file"]).read_text(encoding="utf-8")
check("passing specimen: renders in the browser without a build step", "createElementNS" in passing_text and "<svg" in passing_text)
check("passing specimen: no external resource", " src=" not in passing_text and "<link" not in passing_text and "@import" not in passing_text)
passing_packet = blind_reader.build_packet(passing_text)
check("passing specimen: packet keeps the figures", passing_packet.count("<svg") == passing_text.count("<svg"))
check("passing specimen: packet loses the apparatus", "Privileges" not in passing_packet and "observation_unit" not in passing_packet)

failing_entry = entries["fail"]
failing_signatures = specimen_signatures(failing_entry)
failing_failures = signature.validate_set(failing_signatures, scoped_phenomena(failing_entry))
declared_phenomenon = failing_entry["declared_failure"]["phenomenon"]
check("negative specimen: fails exactly once", len(failing_failures) == 1)
check("negative specimen: fails for its declared reason", any(f"phenomenon not revealed: {declared_phenomenon}" in f for f in failing_failures))
check("negative specimen: not failing on an invalid signature", all(signature.validate_signature(s) == [] for s in failing_signatures))
check("negative specimen: not failing on cosmetic collapse", all(
    signature.structurally_distinct(failing_signatures[i], failing_signatures[j])
    for i in range(len(failing_signatures))
    for j in range(i + 1, len(failing_signatures))
))
check("specimens: the pair works on different phenomena", not (specimen_scope(entries["pass"]) & specimen_scope(failing_entry)))
check("specimens: scope is derived from consumed tables, not declared", all("phenomena_in_scope" not in e for e in entries.values()))
check("specimens: scope derivation matches the planted tables", all(
    specimen_scope(e) == {p["phenomenon_id"] for p in FIXTURE["planted_phenomena"] if p["table"] in set(e["source_tables"])}
    for e in entries.values()
))

for entry, findings_key, expected_pass in (
    (entries["pass"], "names_the_phenomena", True),
    (entries["pass"], "surface_only", False),
    (failing_entry, "misses_the_phenomenon", False),
):
    document = json.loads((SPECIMENS / entry["findings"][findings_key]).read_text(encoding="utf-8"))
    scope = specimen_scope(entry)
    report = blind_reader.score(document, FIXTURE, scope)
    check(f"specimen findings '{findings_key}' score as expected", report["passed"] is expected_pass and report["governance"] == "ok")
    check(f"specimen findings '{findings_key}' report every phenomenon", set(report["phenomena"]) == {p["phenomenon_id"] for p in FIXTURE["planted_phenomena"]})
    check(f"specimen findings '{findings_key}' mark what the data never carried", {k for k, v in report["phenomena"].items() if v == "out_of_scope"} == {p["phenomenon_id"] for p in FIXTURE["planted_phenomena"]} - scope)

# --- Render verification: the declaration measured against the artifact -----
render = texts["render-verification.md"]
check("render: signature is a claim about a render", "A structural signature is a claim about a render" in render)
check("render: verification runs against the file, not the claim", "Verify in the other direction" in render)
check("render: marks are distinguishable from apparatus", "data-mark" in render and "they are apparatus" in render)
check("render: alternatives are addressable", "data-alt" in render)
check("render: the consumed table is named when it is ambiguous", "source_table" in render)
check("render: channel realization is grounded in the data", "realizes the variation the data actually holds" in render)
check("render: the unmeasured is reported, not assumed", "Report what could not be measured" in render and "unchecked" in render)
check("render: visual quality stays upstream", "on conflict Justesse prevails" in render)
check("render: no tool is named in the skill tree", not any(word in render.casefold() for word in ("playwright", "chrome", ".mjs", "python3")))
check("render: routed from the delivery contract", "render-verification.md" in texts["delivery-contract.md"])
check("render: the workflow measures after rendering", "Render everything, then measure the render" in skill_flat)
check("render: contract carries the gate", any("checked against the rendered file" in gate for gate in CONTRACT["hard_gates"]))

for expectation, entry in entries.items():
    html_text = (SPECIMENS / entry["file"]).read_text(encoding="utf-8")
    inventory_path = (SPECIMENS / entry["file"]).with_suffix(".render.ndjson")
    check(f"render: {expectation} specimen ships a measured inventory", inventory_path.is_file())
    failures, unmeasured, header = render_check.check(html_text, inventory_path.read_text(encoding="utf-8"))
    check(f"render: {expectation} specimen survives its own render", failures == [])
    check(f"render: {expectation} specimen measured every declared view", header["views"] == len(entry["alternatives"]))
    check(f"render: {expectation} specimen names what it could not measure", bool(unmeasured))
    check(f"render: {expectation} specimen marks its data", all("source_table" in s for s in render_check.signatures(html_text)))

failed = [name for name, ok in checks if not ok]
if failed:
    for name in failed:
        print(f"FAIL: {name}")
    raise SystemExit(f"FAILED {len(checks) - len(failed)}/{len(checks)}")

print(f"PASS {len(checks)}/{len(checks)} named assertions")
