import hashlib
import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# The name is a placeholder until fixed: discover it from the single skill directory so that a
# rename touches no assert, no test name, and no cross-reference in this file.
SKILL = next(p for p in (ROOT / "skill").iterdir() if p.is_dir())
SKILL_NAME = SKILL.name
HARNESS = ROOT / "harness"
sys.path.insert(0, str(HARNESS))
import blind_reader  # noqa: E402
import serenissima_adapter  # noqa: E402
import signature  # noqa: E402

REFERENCE_NAMES = {
    "encoding-criterion.md",
    "alternatives-procedure.md",
    "structural-signature.md",
    "aggregation-traps.md",
    "engine-and-interaction.md",
    "library-selection.md",
    "delivery-contract.md",
    "justesse-boundary.md",
    "calibration.md",
    "upstream-provenance.md",
}
EXPECTED_FILES = {
    "SKILL.md",
    "LICENSE.upstream",
    *(f"references/{name}" for name in REFERENCE_NAMES),
}
JUSTESSE_URL = "https://github.com/MarioCasanovacf/justesse"
JUSTESSE_COMMIT = "fe2401de826280162d957beaf5d8ab141eba8309"
TASTE_COMMIT = "b17742737e796305d829b3ad39eda3add0d79060"
CONTRACT = json.loads((HARNESS / "contract.json").read_text(encoding="utf-8"))
FIXTURE = json.loads((HARNESS / "fixture.json").read_text(encoding="utf-8"))


def split_frontmatter(text: str):
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    if match is None:
        raise AssertionError("SKILL.md must start with YAML frontmatter")
    metadata = {}
    for line in match.group(1).splitlines():
        key, separator, value = line.partition(":")
        if not separator or not key.strip() or not value.strip():
            raise AssertionError(f"invalid frontmatter YAML line: {line!r}")
        metadata[key.strip()] = value.strip()
    return metadata, text[match.end():]


def normalized(path: Path):
    return " ".join(path.read_text(encoding="utf-8").split())


class SkillStructureTests(unittest.TestCase):
    def test_skill_structure_has_only_intentional_files(self):
        actual = {
            path.relative_to(SKILL).as_posix()
            for path in SKILL.rglob("*")
            if path.is_file()
        }
        self.assertEqual(actual, EXPECTED_FILES)
        self.assertFalse((SKILL / "scripts").exists())
        self.assertFalse((SKILL / "assets").exists())

    def test_frontmatter_is_valid_yaml_with_exact_keys(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        metadata, body = split_frontmatter(text)
        self.assertEqual(set(metadata), {"name", "description"})
        self.assertEqual(metadata["name"], SKILL_NAME)
        self.assertLess(len(metadata["description"]), 1024)
        self.assertIn("reveals the structure of the data", metadata["description"])
        self.assertIn("structurally distinct rendered alternatives", metadata["description"])
        self.assertIn("Justesse prevails", metadata["description"])
        self.assertIn("personal:mario", metadata["description"])
        heading = next(line for line in body.splitlines() if line.startswith("# "))
        self.assertEqual(heading[2:].strip().casefold(), SKILL_NAME.casefold())
        self.assertLess(len(text.splitlines()), 250)

    def test_one_canonical_skill_tree_exists(self):
        self.assertTrue(SKILL.is_dir())
        self.assertFalse((ROOT / ".agents").exists())
        self.assertFalse((ROOT / ".claude").exists())
        self.assertFalse((ROOT / ".gemini").exists())

    def test_router_links_every_reference_directly(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        linked = set(re.findall(r"\]\(references/([a-z0-9-]+\.md)\)", text))
        self.assertEqual(linked, REFERENCE_NAMES)
        self.assertEqual(
            {path.name for path in (SKILL / "references").glob("*.md")},
            REFERENCE_NAMES,
        )
        self.assertFalse(
            [path for path in (SKILL / "references").rglob("*") if path.is_dir()]
        )


class SkillNeutralityTests(unittest.TestCase):
    def test_core_has_no_vendor_or_runtime_dependency(self):
        corpus = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(SKILL.rglob("*"))
            if path.is_file() and path.suffix in {".md", ".yaml", ".yml", ".json"}
        ).casefold()
        for vendor in (
            "openai",
            "anthropic",
            "chatgpt",
            "claude",
            "codex",
            "gemini",
            "kimi",
            "zhipu",
        ):
            with self.subTest(vendor=vendor):
                self.assertNotIn(vendor, corpus)
        self.assertIsNone(re.search(r"\bglm\b", corpus))
        skill = normalized(SKILL / "SKILL.md")
        for phrase in (
            "independent of the model, agent runtime, command-line tool, vendor",
            "Runtime-specific discovery",
            "must not change the skill's semantics",
            "always conditional and never assumed",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_no_framework_library_or_chart_mandates(self):
        corpus = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(SKILL.rglob("*.md"))
        ).casefold()
        forbidden = (
            "must use react",
            "must use tailwind",
            "must use d3",
            "must use vega",
            "always use webgl",
            "always add a tooltip",
            "never use a bar chart",
            "install the library",
            "npm install",
        )
        for phrase in forbidden:
            with self.subTest(phrase=phrase):
                self.assertNotIn(phrase, corpus)
        library = normalized(SKILL / "references" / "library-selection.md")
        self.assertIn("does not mandate any charting library", library)
        self.assertIn("does not assume any is installed", library)
        self.assertIn("conditioned on what the environment declares available", library)
        self.assertIn("must not depend on any framework to run", library)


class SkillEthosTests(unittest.TestCase):
    def test_ethos_is_written_in_the_skill_contract_itself(self):
        skill = normalized(SKILL / "SKILL.md")
        for phrase in (
            "The bottleneck moved from reasoning to representation",
            "the same default bar chart",
            "The form betrays the content",
            "the visualization must live up to the analysis that produced it",
            "This skill is that instrument; Justesse remains the judge of form",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_familiar_form_is_earned_not_banned(self):
        skill = normalized(SKILL / "SKILL.md")
        self.assertIn("does not ban the bar chart", skill)
        self.assertIn("The familiar form must be earned", skill)
        self.assertIn("explicitly discarded", skill)
        for ornament in (
            "a Sankey where a table sufficed",
            "a treemap where bars belonged",
            "chord diagram",
            "novelty rather than the structure of the data",
        ):
            with self.subTest(ornament=ornament):
                self.assertIn(ornament, skill)

    def test_bibliography_is_declared_and_operative(self):
        skill = normalized(SKILL / "SKILL.md")
        for phrase in (
            "Jacques Bertin",
            "1967",
            "Cleveland",
            "McGill",
            "Journal of the American Statistical Association",
            "531",
            "measured, not postulated",
            "Leland Wilkinson",
            "The Grammar of Graphics",
            "The Functional Art",
            "The Truthful Art",
            "novelty–redundancy",
            "a useful heuristic, not a commandment",
            "positions along nonaligned scales",
            "length, direction, and angle",
            "Justesse answers for the beautiful; this skill answers for the insightful",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)


class SkillModeAndProfileTests(unittest.TestCase):
    def test_mode_lock_covers_all_supported_work(self):
        skill = normalized(SKILL / "SKILL.md")
        for phrase in (
            "Lock the operating mode",
            "Alternatives study (default)",
            "Hypothesis interrogation",
            "Encoding review",
            "Single-view commission",
            "Interaction escalation",
            "do not silently switch",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, skill)

    def test_personal_profile_requires_exact_flag_and_lives_in_justesse(self):
        skill = normalized(SKILL / "SKILL.md")
        boundary = normalized(SKILL / "references" / "justesse-boundary.md")
        self.assertIn("exact flag is explicit", skill)
        self.assertIn("Never infer it", skill)
        self.assertIn("remain brand-neutral", skill)
        self.assertIn("never redefined here", skill)
        self.assertIn("profile is defined in Justesse, not here", boundary)
        self.assertIn("adds no Mario-specific rule of its own", boundary)
        self.assertIn("no-flag negative control", boundary)

    def test_justesse_deference_and_precedence(self):
        boundary = normalized(SKILL / "references" / "justesse-boundary.md")
        encoding = normalized(SKILL / "references" / "encoding-criterion.md")
        self.assertIn("Justesse keeps visual judgment", boundary)
        self.assertIn(
            "semantic chart color, single-grey discipline, and numeric alignment",
            boundary,
        )
        self.assertIn("does not re-legislate", boundary)
        self.assertIn("on conflict, Justesse prevails", boundary)
        self.assertIn("Do not redefine them here", encoding)


class SkillProcedureTests(unittest.TestCase):
    def test_alternatives_procedure_is_the_default_behavior(self):
        alternatives = normalized(SKILL / "references" / "alternatives-procedure.md")
        for phrase in (
            "two or three that differ in what they make visible",
            "the same chart groomed three ways",
            "What it privileges",
            "What it sacrifices",
            "refutation condition",
            "A view that can only confirm is not evidence",
            "demand it explicit before plotting",
            "not three versions of the same axis",
            "Two complete alternatives outrank three",
            "the last alternative receives the same care as the first",
            "informative power",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, alternatives)

    def test_aggregation_traps_are_documented(self):
        traps = normalized(SKILL / "references" / "aggregation-traps.md")
        for phrase in (
            "Aggregation changes associations",
            "Simpson",
            "Survivorship",
            "The mean hides dispersion",
            "High-leverage outliers",
            "pattern in noise",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, traps)

    def test_interaction_criterion_is_restrictive(self):
        engine = normalized(SKILL / "references" / "engine-and-interaction.md")
        for phrase in (
            "restrictive, not permissive",
            "slop with a better stack",
            "resolves a question the static version leaves open",
            "preserves object identity",
            "never as an entrance",
            "answered at a glance",
            "minimum technical apparatus that sustains the reading",
            "Aggregate before plotting",
            "it is vanity",
            "not the language but that nobody fights its defaults",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, engine)

    def test_delivery_is_one_selfcontained_rendered_file(self):
        skill = normalized(SKILL / "SKILL.md")
        delivery = normalized(SKILL / "references" / "delivery-contract.md")
        self.assertIn("self-contained HTML", skill)
        for phrase in (
            "single self-contained HTML file",
            "no build step",
            "no runtime dependency",
            "requirement of agnosticism, not an aesthetic preference",
            "none is described in the abstract",
            "compares is the content and not the style",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, delivery)


class SkillSignatureTests(unittest.TestCase):
    COSMETIC_A = {
        "alternative_id": "bars",
        "observation_unit": "group_aggregate",
        "transformation": "aggregate",
        "channels": {"segment": "y", "value": "x"},
        "question": "Which segment is largest?",
    }
    COSMETIC_B = {
        "alternative_id": "lollipop",
        "observation_unit": "group_aggregate",
        "transformation": "aggregate",
        "channels": {"segment": "y", "value": "x"},
        "question": "Which segment is largest?",
    }
    FACETED = {
        "alternative_id": "faceted",
        "observation_unit": "group_aggregate",
        "transformation": "aggregate",
        "channels": {"week": "x", "value": "y", "segment": "facet"},
        "question": "Do segments diverge?",
    }
    DELTAS = {
        "alternative_id": "deltas",
        "observation_unit": "period_delta",
        "transformation": "rate",
        "channels": {"week": "x", "pct_change": "y"},
        "question": "How volatile is the change?",
    }
    RAW = {
        "alternative_id": "raw",
        "observation_unit": "raw_row",
        "transformation": "identity",
        "channels": {"region": "x", "monthly_revenue": "y"},
        "question": "What does each account look like?",
    }
    RANKED = {
        "alternative_id": "ranked",
        "observation_unit": "rank_position",
        "transformation": "rank",
        "channels": {"account_id": "order", "minutes": "x"},
        "question": "Who carries the mean?",
    }

    def test_skill_declares_the_four_fields_of_the_signature(self):
        sig_text = normalized(SKILL / "references" / "structural-signature.md")
        spec = CONTRACT["structural_signature"]
        for field in spec["fields"]:
            self.assertIn(field, sig_text)
        for unit in spec["observation_units"]:
            self.assertIn(unit, sig_text)
        self.assertIn("application/json", sig_text)
        self.assertIn("the skill must say so itself before delivering", sig_text)
        self.assertIn("the set fails even if every piece is impeccable", sig_text)

    def test_cosmetic_variation_does_not_count_as_distinct(self):
        self.assertFalse(
            signature.structurally_distinct(self.COSMETIC_A, self.COSMETIC_B)
        )
        failures = signature.validate_set([self.COSMETIC_A, self.COSMETIC_B])
        self.assertTrue(any("cosmetic collapse" in f for f in failures))

    def test_structural_differences_count_as_distinct(self):
        self.assertTrue(signature.structurally_distinct(self.COSMETIC_A, self.DELTAS))
        self.assertTrue(signature.structurally_distinct(self.FACETED, self.RAW))
        crossing_a = dict(self.FACETED, channels={"week": "x", "value": "y", "segment": "color"})
        self.assertTrue(signature.structurally_distinct(crossing_a, self.FACETED))
        moved_within_position = dict(
            self.COSMETIC_A, channels={"segment": "x", "value": "y"}
        )
        self.assertFalse(
            signature.structurally_distinct(self.COSMETIC_A, moved_within_position)
        )

    def test_fixture_phenomena_demand_their_minimal_channels(self):
        phenomena = FIXTURE["planted_phenomena"]
        good_set = [self.FACETED, self.DELTAS, self.RAW, self.RANKED]
        self.assertEqual(signature.validate_set(good_set, phenomena), [])
        blind_set = [self.COSMETIC_A, self.DELTAS]
        failures = signature.validate_set(blind_set, phenomena)
        self.assertTrue(
            any("sign_reversal_across_segments" in f for f in failures)
        )
        self.assertTrue(any("dispersion_hidden_by_mean" in f for f in failures))
        self.assertTrue(any("high_leverage_outlier" in f for f in failures))

    def test_invalid_signature_is_rejected(self):
        missing = {"alternative_id": "broken", "observation_unit": "group_aggregate"}
        self.assertTrue(signature.validate_signature(missing))
        unknown = dict(self.RAW, transformation="vibes")
        self.assertTrue(signature.validate_signature(unknown))


class SkillCalibrationTests(unittest.TestCase):
    def test_fixture_is_synthetic_disclosed_and_planted(self):
        self.assertEqual(FIXTURE["status"], "synthetic_benchmark_data")
        self.assertIn("planted", FIXTURE["disclosure"])
        ids = {p["phenomenon_id"] for p in FIXTURE["planted_phenomena"]}
        self.assertEqual(
            ids,
            {
                "sign_reversal_across_segments",
                "dispersion_hidden_by_mean",
                "high_leverage_outlier",
                "structural_break",
            },
        )
        for phenomenon in FIXTURE["planted_phenomena"]:
            self.assertIn("minimal_revelation", phenomenon)
            self.assertTrue(phenomenon["revealed_by"]["any_of"])

    def test_simpson_reversal_is_actually_planted_in_the_numbers(self):
        rows = FIXTURE["tables"]["weekly_by_segment"]["rows"]
        by_week = {}
        by_segment = {}
        for week, segment, customers, avg in rows:
            by_week.setdefault(week, []).append((customers, avg))
            by_segment.setdefault(segment, []).append(avg)
        weeks = sorted(by_week)
        def weighted(week):
            pairs = by_week[week]
            return sum(c * a for c, a in pairs) / sum(c for c, _ in pairs)
        self.assertGreater(weighted(weeks[0]), weighted(weeks[-1]))
        for segment, values in by_segment.items():
            self.assertLess(values[0], values[-1], segment)

    def test_dispersion_and_outlier_are_actually_planted(self):
        accounts = FIXTURE["tables"]["accounts_snapshot"]["rows"]
        regions = {}
        for _, region, value in accounts:
            regions.setdefault(region, []).append(value)
        means = {r: sum(v) / len(v) for r, v in regions.items()}
        self.assertEqual(means["region_a"], means["region_b"])
        spread = {r: max(v) - min(v) for r, v in regions.items()}
        self.assertGreater(spread["region_b"], 5 * spread["region_a"])
        minutes = sorted(v for _, v in FIXTURE["tables"]["support_minutes"]["rows"])
        mean = sum(minutes) / len(minutes)
        median = minutes[len(minutes) // 2]
        self.assertGreater(mean, median * 1.5)

    def test_realworld_dataset_is_frozen_real_and_never_asserted(self):
        realworld = HARNESS / CONTRACT["realworld"]["file"]
        self.assertTrue(realworld.is_file())
        digest = hashlib.sha256(realworld.read_bytes()).hexdigest()
        self.assertEqual(digest, CONTRACT["realworld"]["sha256"])
        with realworld.open(encoding="utf-8") as handle:
            header = handle.readline().strip().split("\t")
        self.assertEqual(
            header, ["country", "continent", "year", "lifeExp", "pop", "gdpPercap"]
        )
        self.assertIn("blind rubric only", CONTRACT["realworld"]["evaluation"])
        self.assertIn("overfitting", CONTRACT["realworld"]["function"])
        calibration = normalized(SKILL / "references" / "calibration.md")
        self.assertIn("never scored with deterministic asserts", calibration)
        self.assertIn("learned to pass its own exam", calibration)
        self.assertIn("only recovers what one planted proves nothing", calibration)

    def test_calibration_keeps_blind_scoring_and_negative_control(self):
        calibration = normalized(SKILL / "references" / "calibration.md")
        for phrase in (
            "blind specimen labels",
            "negative control",
            "skill path and hash",
            "render command",
            "QA command",
            "Automated scoring is evidence, not authorship",
            "Do not copy specimen-specific values into the skill",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, calibration)
        self.assertTrue(CONTRACT["activation"]["negative_control_required"])
        self.assertTrue(CONTRACT["automated_promotion"]["all_hard_gates_required"])
        self.assertEqual(
            CONTRACT["automated_promotion"]["dimension_regressions_allowed"], 0
        )


class SkillProvenanceTests(unittest.TestCase):
    def test_upstream_provenance_pins_justesse_and_the_chain(self):
        provenance = (
            SKILL / "references" / "upstream-provenance.md"
        ).read_text(encoding="utf-8")
        self.assertIn(JUSTESSE_URL, provenance)
        self.assertIn(JUSTESSE_COMMIT, provenance)
        self.assertIn(TASTE_COMMIT, provenance)
        self.assertIn("License: MIT", provenance)

    def test_upstream_license_chain_is_complete(self):
        chain = (SKILL / "LICENSE.upstream").read_text(encoding="utf-8")
        self.assertIn(JUSTESSE_URL, chain)
        self.assertIn(JUSTESSE_COMMIT, chain)
        self.assertIn("Copyright (c) 2026 Mario Casanova", chain)
        self.assertIn("https://github.com/Leonxlnx/taste-skill", chain)
        self.assertIn(TASTE_COMMIT, chain)
        self.assertIn("Copyright (c) 2026 Leonxlnx", chain)
        self.assertEqual(chain.count("MIT License"), 2)
        self.assertEqual(
            chain.count('THE SOFTWARE IS PROVIDED "AS IS"'), 2
        )


class SkillDogfoodTests(unittest.TestCase):
    """The skill's own teaching examples must pass the check the skill imposes on others."""

    @staticmethod
    def embedded_examples():
        found = []
        pattern = re.compile(
            r"class=\"structural-signature\">\s*(\{.*?\})\s*</script>", re.DOTALL
        )
        for path in sorted((SKILL / "references").glob("*.md")):
            for match in pattern.finditer(path.read_text(encoding="utf-8")):
                found.append((path.name, json.loads(match.group(1))))
        return found

    def test_every_embedded_example_signature_is_valid(self):
        examples = self.embedded_examples()
        self.assertGreaterEqual(len(examples), 2)
        for origin, sig in examples:
            with self.subTest(origin=origin):
                self.assertEqual(signature.validate_signature(sig), [])

    def test_embedded_examples_are_not_cosmetic_variants_of_each_other(self):
        examples = self.embedded_examples()
        for i in range(len(examples)):
            for j in range(i + 1, len(examples)):
                origin_a, sig_a = examples[i]
                origin_b, sig_b = examples[j]
                with self.subTest(pair=(origin_a, origin_b)):
                    self.assertTrue(signature.structurally_distinct(sig_a, sig_b))


class SkillRenameIsolationTests(unittest.TestCase):
    """The name is a placeholder. It may appear only in the skill directory name, the SKILL.md
    frontmatter and H1, and the README rename runbook. Everything else must survive a rename
    untouched."""

    def test_name_appears_nowhere_outside_its_declared_touchpoints(self):
        allowed = {ROOT / "README.md", SKILL / "SKILL.md"}
        offenders = []
        for path in ROOT.rglob("*"):
            if not path.is_file() or path in allowed:
                continue
            if ".git" in path.parts or "__pycache__" in path.parts:
                continue
            if SKILL_NAME.casefold() in path.read_text(encoding="utf-8", errors="ignore").casefold():
                offenders.append(path.relative_to(ROOT).as_posix())
        self.assertEqual(offenders, [])

    def test_skill_md_uses_the_name_only_in_frontmatter_and_heading(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        bearing = [
            line
            for line in text.splitlines()
            if SKILL_NAME.casefold() in line.casefold()
        ]
        self.assertEqual(bearing, [f"name: {SKILL_NAME}", f"# {SKILL_NAME.capitalize()}"])

    def test_readme_documents_the_rename_runbook(self):
        readme = normalized(ROOT / "README.md")
        self.assertIn("rename", readme.casefold())
        for touchpoint in ("skill/", "frontmatter", "H1", "README"):
            with self.subTest(touchpoint=touchpoint):
                self.assertIn(touchpoint, readme)


class SkillBlindReaderTests(unittest.TestCase):
    CONTRACT_DOC = (HARNESS / "blind-reader.md").read_text(encoding="utf-8")

    def test_contract_declares_roles_inputs_format_and_criterion(self):
        flat = " ".join(self.CONTRACT_DOC.split())
        for phrase in (
            "Producer ≠ approver, always",
            "What the blind reader receives",
            "What the blind reader must not receive",
            "Response format",
            "named unprompted",
            "fully functional without any external harness",
            "governance optimization, not a requirement",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, flat)

    def test_packet_strips_analytical_apparatus_and_keeps_the_chart(self):
        specimen = (
            '<h2>View</h2><svg viewBox="0 0 10 10"><rect/></svg>'
            '<p class="declares">refuted if all panels move together</p>'
            '<script type="application/json" class="structural-signature">'
            '{"question": "Do segments diverge?"}</script>'
            '<aside class="discard-record">bars were discarded because simpler</aside>'
            '<div class="ordering-rationale">ordered by informative power</div>'
            '<p class="caption">Weekly revenue, n=200. Source: fixture.</p>'
            "<script>/* render */</script>"
        )
        packet = blind_reader.build_packet(specimen)
        self.assertIn("<svg", packet)
        self.assertIn("Source: fixture.", packet)
        self.assertIn("/* render */", packet)
        for leak in ("refuted if", "Do segments diverge", "discarded because", "informative power"):
            with self.subTest(leak=leak):
                self.assertNotIn(leak, packet)

    def test_scorer_passes_findings_that_name_the_phenomena(self):
        findings = {
            "reader": "reader-1",
            "producer": "producer-1",
            "specimen": "s1",
            "findings": [
                {"statement": "Each segment rises but the aggregate falls; a mix shift toward starter explains it.", "view": "a1", "confidence": "high"},
                {"statement": "Both regions have the same mean while the spread differs sharply.", "view": "a3", "confidence": "high"},
                {"statement": "A single extreme account pulls the mean far above the median.", "view": "a3", "confidence": "medium"},
                {"statement": "Signups rise, then fall after W07: the slope changes sign.", "view": "a2", "confidence": "high"},
            ],
        }
        report = blind_reader.score(findings, FIXTURE)
        self.assertTrue(report["passed"])
        self.assertEqual(set(report["phenomena"].values()), {"named"})

    def test_scorer_fails_surface_only_findings(self):
        findings = {
            "reader": "reader-1",
            "producer": "producer-1",
            "specimen": "s2",
            "findings": [
                {"statement": "Clean typography, restrained palette, generous margins.", "view": "a1", "confidence": "high"}
            ],
        }
        report = blind_reader.score(findings, FIXTURE)
        self.assertFalse(report["passed"])
        self.assertEqual(set(report["phenomena"].values()), {"missed"})

    def test_scorer_refuses_producer_reading_their_own_specimen(self):
        findings = {
            "reader": "same-agent",
            "producer": "same-agent",
            "specimen": "s3",
            "findings": [{"statement": "There is an outlier.", "view": "a1", "confidence": "high"}],
        }
        report = blind_reader.score(findings, FIXTURE)
        self.assertFalse(report["passed"])
        self.assertIn("producer", report["governance"])
        self.assertEqual(report["phenomena"], {})


class SerenissimaAdapterTests(unittest.TestCase):
    def _clean_env(self):
        saved = os.environ.pop("SERENISSIMA_HARNESS", None)
        self.addCleanup(
            lambda: os.environ.update({"SERENISSIMA_HARNESS": saved}) if saved else None
        )

    def test_not_mounted_means_local_reference_implementation(self):
        self._clean_env()
        os.environ["SERENISSIMA_HARNESS"] = str(HARNESS / "no-such-mount")
        self.assertIsNone(serenissima_adapter.detect())
        with self.assertRaises(RuntimeError) as refused:
            serenissima_adapter.delegate("packet.html", "producer-1")
        self.assertIn("fully functional without", str(refused.exception))
        os.environ.pop("SERENISSIMA_HARNESS")
        with tempfile.TemporaryDirectory() as tmp:
            self.assertIsNone(serenissima_adapter.detect(start=tmp))

    def test_mounted_harness_is_detected_and_receives_a_routing_record(self):
        self._clean_env()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            control = root / ".harness" / "bin"
            control.mkdir(parents=True)
            (control / "blackboard.py").write_text("# control plane\n", encoding="utf-8")
            os.environ["SERENISSIMA_HARNESS"] = str(root)
            self.assertEqual(serenissima_adapter.detect(), root)
            record = serenissima_adapter.delegate("packet.html", "producer-1")
            os.environ.pop("SERENISSIMA_HARNESS")
            self.assertEqual(record["kind"], "blind-reader-verification-request")
            self.assertIn("producer is not approver", record["rule"])
            log = root / ".harness" / "logs" / "blind-reader-requests.jsonl"
            self.assertTrue(log.is_file())
            logged = json.loads(log.read_text(encoding="utf-8").strip())
            self.assertEqual(logged["producer"], "producer-1")
            self.assertEqual(logged["contract"], "harness/blind-reader.md")

    def test_contract_declares_the_adapter_optional_and_routing_only(self):
        adapter_spec = CONTRACT["blind_reader"]["serenissima_adapter"]
        self.assertTrue(adapter_spec["optional"])
        self.assertTrue(adapter_spec["routes_execution_only"])
        self.assertTrue(CONTRACT["blind_reader"]["producer_is_not_approver"])


if __name__ == "__main__":
    unittest.main()
