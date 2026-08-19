import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# The name is confined to three touchpoints by design: discover it from the single skill directory
# so that a rename touches no assert, no test name, and no cross-reference in this file.
SKILL = next(p for p in (ROOT / "skill").iterdir() if p.is_dir())
SKILL_NAME = SKILL.name
HARNESS = ROOT / "harness"
SPECIMENS = HARNESS / "specimens"
sys.path.insert(0, str(HARNESS))
import blind_reader  # noqa: E402
import render_check  # noqa: E402
import serenissima_adapter  # noqa: E402
import signature  # noqa: E402

REFERENCE_NAMES = {
    "encoding-criterion.md",
    "render-verification.md",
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
    "LICENSE.upstream-impeccable",
    *(f"references/{name}" for name in REFERENCE_NAMES),
}
JUSTESSE_URL = "https://github.com/MarioCasanovacf/justesse"
JUSTESSE_COMMIT = "17ae0ce62b828c125150254a72bc7b0334df9b45"
TASTE_COMMIT = "b17742737e796305d829b3ad39eda3add0d79060"
IMPECCABLE_URL = "https://github.com/pbakaus/impeccable"
IMPECCABLE_COMMIT = "c8f476b330395031bc8f7a7aee8d848bc85c81e4"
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
        self.assertIn("personal:<name>", metadata["description"])
        self.assertIn("ships no profile of its own", metadata["description"])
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

    def test_personal_profile_requires_exact_flag_and_a_complete_declaration(self):
        """The repository ships the mechanism and no profile: a flag opens a declaration."""
        skill = normalized(SKILL / "SKILL.md")
        boundary = normalized(SKILL / "references" / "justesse-boundary.md")
        self.assertIn("exact flag is explicit", skill)
        self.assertIn("Never infer it", skill)
        self.assertIn("remain brand-neutral", skill)
        self.assertIn("ships the profile mechanism and no profile", skill)
        self.assertIn("does not grant a visual system", skill)
        self.assertIn("ten-field declaration", skill)
        self.assertIn("mechanism is defined in Justesse, not here", boundary)
        self.assertIn("neither repository ships a profile", boundary)
        self.assertIn("blocked task, not a license to improvise", boundary)
        self.assertIn("no-flag negative control", boundary)
        self.assertIn("a declaration belongs to its owner, not to a public tree", boundary)

    def test_no_identity_is_bundled_anywhere_in_the_tree(self):
        """A named person's system in a public tree is a leak, not an example."""
        corpus = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(ROOT.rglob("*"))
            if path.is_file()
            and path.suffix in {".md", ".json", ".py", ".html"}
            and ".git" not in path.parts
            and "__pycache__" not in path.parts
            # The license chain carries its copyright holders by law, and this file has to name
            # the strings it forbids in order to forbid them.
            and path.name not in {"LICENSE", "LICENSE.upstream", "LICENSE.upstream-impeccable"}
            and path != Path(__file__).resolve()
        )
        # Look for the shape of a leak, not for a blacklist of names. A guard that names the
        # person it protects has published the name it was written to keep out, and it catches
        # only that one person.
        named_flags = set(re.findall(r"personal:([A-Za-z][\w-]*)", corpus))
        self.assertEqual(named_flags, set(), f"a real name is bound to the flag: {named_flags}")
        # A bundled visual system leaves fingerprints even when nobody is named: a declared
        # palette or type stack. The skill legislates encoding; it fixes no colour and no face.
        visual_system = "\n".join(
            path.read_text(encoding="utf-8")
            for path in sorted(SKILL.rglob("*.md"))
        )
        for fingerprint in (r"#[0-9a-fA-F]{6}\b", r"font-family", r"\brgb\(", r"\bhsl\("):
            with self.subTest(fingerprint=fingerprint):
                self.assertIsNone(re.search(fingerprint, visual_system))
        activation = CONTRACT["activation"]
        self.assertEqual(activation["flag"], "personal:<name>")
        self.assertFalse(activation["ships_bundled_profile"])
        self.assertTrue(activation["declaration_required"])
        self.assertIn("belongs to its owner", activation["no_declaration_stored_here"])
        gitignore = (ROOT / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("harness/rounds/", gitignore)
        self.assertIn("does not ship", gitignore)

    def test_justesse_deference_and_precedence(self):
        boundary = normalized(SKILL / "references" / "justesse-boundary.md")
        encoding = normalized(SKILL / "references" / "encoding-criterion.md")
        self.assertIn("Justesse keeps visual judgment", boundary)
        self.assertIn(
            "numeric alignment, single-grey discipline, semantic chart color",
            boundary,
        )
        self.assertIn("does not re-legislate", boundary)
        self.assertIn("on conflict, Justesse prevails", boundary)
        self.assertIn("Do not redefine them here", encoding)

    def test_no_rule_is_legislated_in_both_trees(self):
        """Upstream now has its own data-visualization reference: one rule, one owner."""
        boundary = normalized(SKILL / "references" / "justesse-boundary.md")
        encoding = normalized(SKILL / "references" / "encoding-criterion.md")
        self.assertIn("One rule may not sit in both", boundary)
        self.assertIn("A rule restated in both trees will drift", boundary)
        self.assertIn("the default form per analytical job", boundary)
        # The surface rejections are named and handed over, not carried as reasoned rows here.
        self.assertIn("rejected in Justesse's data-visualization reference", encoding)
        rows = [
            line.strip()
            for line in (SKILL / "references" / "encoding-criterion.md")
            .read_text(encoding="utf-8")
            .splitlines()
            if line.startswith("|")
        ]
        rejected_cells = " ".join(rows).casefold()
        for surface_rejection in ("decorative gradient", "3d without a third variable", "donut"):
            with self.subTest(rejected=surface_rejection):
                self.assertNotIn(surface_rejection, rejected_cells)
        # The structural ones stay, and stay reasoned.
        for structural in ("Truncated axes", "Dual y-axes", "Rainbow ramps"):
            with self.subTest(rejected=structural):
                self.assertIn(structural, encoding)
        self.assertIn("Structural reason", encoding)
        self.assertIn("the mark length stops standing for the quantity", encoding)
        self.assertIn("an uncheckable view is not evidence", encoding)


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
        self.assertIn(IMPECCABLE_URL, provenance)
        self.assertIn(IMPECCABLE_COMMIT, provenance)
        self.assertIn("Apache-2.0", provenance)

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

    def test_the_chain_carries_the_apache_upstream_it_inherits(self):
        """Upstream declares two licenses; a chain that keeps only the MIT halves is not the chain."""
        chain = (SKILL / "LICENSE.upstream").read_text(encoding="utf-8")
        self.assertIn(IMPECCABLE_URL, chain)
        self.assertIn(IMPECCABLE_COMMIT, chain)
        apache = (SKILL / "LICENSE.upstream-impeccable").read_text(encoding="utf-8")
        self.assertIn("Apache License", apache)
        self.assertIn("Version 2.0, January 2004", apache)
        self.assertIn("TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION", apache)
        self.assertNotIn("MIT License", apache)
        for document, name in (
            (normalized(ROOT / "README.md"), "README.md"),
            (normalized(SKILL / "references" / "justesse-boundary.md"), "justesse-boundary.md"),
        ):
            with self.subTest(document=name):
                self.assertNotIn("complete MIT chain", document)
                self.assertNotIn("complete MIT license chain", document)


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


class SkillNameIsolationTests(unittest.TestCase):
    """The name is settled but stays confined: it may appear only in the skill directory name and
    in the SKILL.md frontmatter and H1, plus the README. No test, assert, contract id, CSS class,
    or cross-reference carries it, so a future rename would touch three places."""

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

    def test_the_name_denotes_the_acceptance_criterion_in_the_readme(self):
        """What the name means is the criterion, not the method: the README must open with it."""
        readme = normalized(ROOT / "README.md")
        opening = readme[: readme.index("## ")]
        self.assertIn(
            "A phenomenon counts as visible only when an independent reader names it "
            "without being prompted",
            opening,
        )
        self.assertIn("acceptance criterion", opening)
        self.assertIn("Parallax is the method", opening)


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


class GoldenSpecimenTests(unittest.TestCase):
    """The specimens are the only place where this repository's claims meet real rendered output.

    Everything here judges procedure — signature validity, distinctness, packet hygiene, provenance,
    and whether a declared gate closes — never whether a chart reached the right conclusion.
    """

    VOID_TAGS = {
        "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
        "meta", "param", "source", "track", "wbr",
    }
    EXTERNAL_TAGS = {"link", "img", "iframe", "object", "embed", "video", "audio", "source"}
    SVG_NAMESPACE = "http://www.w3.org/2000/svg"

    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads(
            (SPECIMENS / "manifest.json").read_text(encoding="utf-8")
        )
        cls.by_expectation = {s["expectation"]: s for s in cls.manifest["specimens"]}
        cls.passing = cls.by_expectation["pass"]
        cls.failing = cls.by_expectation["fail"]

    def text_of(self, entry):
        return (SPECIMENS / entry["file"]).read_text(encoding="utf-8")

    def signatures_of(self, entry):
        pattern = re.compile(
            r"class=\"structural-signature\">\s*(\{.*?\})\s*</script>", re.DOTALL
        )
        return [json.loads(m) for m in pattern.findall(self.text_of(entry))]

    def dataset_of(self, entry):
        match = re.search(
            r"<script type=\"application/json\" id=\"dataset\">(.*?)</script>",
            self.text_of(entry),
            re.DOTALL,
        )
        self.assertIsNotNone(match, "specimen must inline its dataset as JSON")
        return json.loads(match.group(1))

    def scope_of(self, entry):
        """The specimen's scope, derived from the tables it consumes — never declared by hand."""
        scope = blind_reader.scope_for_specimen(FIXTURE, entry["file"], self.manifest)
        self.assertTrue(scope, f"{entry['file']} is answerable for no phenomenon")
        return scope

    def phenomena_in_scope(self, entry):
        scope = self.scope_of(entry)
        return [p for p in FIXTURE["planted_phenomena"] if p["phenomenon_id"] in scope]

    def parse(self, entry):
        """Parse a specimen with the standard-library HTML parser and report its structure."""
        void_tags = self.VOID_TAGS

        class Structure(HTMLParser):
            def __init__(self):
                super().__init__(convert_charrefs=True)
                self.stack = []
                self.unbalanced = []
                self.tags = []
                self.attributes = []
                self.declarations = []

            def handle_decl(self, decl):
                self.declarations.append(decl)

            def handle_starttag(self, tag, attrs):
                self.tags.append(tag)
                self.attributes.extend((tag, key, value) for key, value in attrs)
                if tag not in void_tags:
                    self.stack.append(tag)

            def handle_startendtag(self, tag, attrs):
                self.tags.append(tag)
                self.attributes.extend((tag, key, value) for key, value in attrs)

            def handle_endtag(self, tag):
                if tag in void_tags:
                    return
                if self.stack and self.stack[-1] == tag:
                    self.stack.pop()
                else:
                    self.unbalanced.append(tag)

        structure = Structure()
        structure.feed(self.text_of(entry))
        structure.close()
        return structure

    def assert_self_contained(self, entry):
        text = self.text_of(entry)
        structure = self.parse(entry)
        self.assertEqual(structure.unbalanced, [], "unbalanced end tags")
        self.assertEqual(structure.stack, [], "unclosed elements")
        self.assertEqual([d.casefold() for d in structure.declarations], ["doctype html"])
        for tag, key, value in structure.attributes:
            with self.subTest(tag=tag, attribute=key):
                self.assertNotEqual(key, "src", "no element may fetch a resource")
                if key == "href":
                    self.assertTrue(value.startswith("#"), f"external href: {value}")
        for tag in sorted(self.EXTERNAL_TAGS):
            with self.subTest(tag=tag):
                self.assertNotIn(
                    tag, structure.tags, f"<{tag}> can only reference an external asset"
                )
        for forbidden in ("@import", "url(", "npm ", "require(", 'type="module"'):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, text)
        occurrences = re.findall(r"https?://[^\s\"'<)]+", text)
        self.assertEqual(
            set(occurrences),
            {self.SVG_NAMESPACE},
            "the only URL allowed is the SVG namespace passed to createElementNS",
        )

    # --- the passing specimen ------------------------------------------------

    def test_passing_specimen_is_parseable_self_contained_html(self):
        self.assert_self_contained(self.passing)
        structure = self.parse(self.passing)
        self.assertGreaterEqual(structure.tags.count("svg"), 2)
        self.assertIn("figcaption", structure.tags)
        self.assertIn("title", structure.tags)

    def test_passing_specimen_signatures_are_valid_and_mutually_distinct(self):
        signatures = self.signatures_of(self.passing)
        self.assertEqual(
            [s["alternative_id"] for s in signatures], self.passing["alternatives"]
        )
        self.assertGreaterEqual(len(signatures), 2)
        for sig in signatures:
            with self.subTest(alternative=sig["alternative_id"]):
                self.assertEqual(signature.validate_signature(sig), [])
        for i in range(len(signatures)):
            for j in range(i + 1, len(signatures)):
                pair = (signatures[i]["alternative_id"], signatures[j]["alternative_id"])
                with self.subTest(pair=pair):
                    self.assertTrue(
                        signature.structurally_distinct(signatures[i], signatures[j])
                    )

    def test_passing_specimen_activates_its_phenomena_and_declares_every_view(self):
        entry = self.passing
        self.assertEqual(
            signature.validate_set(self.signatures_of(entry), self.phenomena_in_scope(entry)),
            [],
        )
        text = self.text_of(entry)
        self.assertEqual(text.count('class="declares"'), len(entry["alternatives"]))
        self.assertEqual(text.count('class="ordering-rationale"'), 1)
        self.assertEqual(text.count('class="discard-record"'), 1)

    def test_passing_specimen_inlines_the_fixtures_own_rows(self):
        dataset = self.dataset_of(self.passing)
        for table in self.passing["source_tables"]:
            with self.subTest(table=table):
                self.assertEqual(
                    dataset[table]["rows"], FIXTURE["tables"][table]["rows"]
                )
                self.assertEqual(
                    dataset[table]["columns"], FIXTURE["tables"][table]["columns"]
                )

    def test_packet_from_the_passing_specimen_keeps_the_figures_and_loses_the_apparatus(self):
        packet = blind_reader.build_packet(self.text_of(self.passing))
        for kept in ("<svg", "<figcaption", 'id="dataset"', "createElementNS", "<h2>"):
            with self.subTest(kept=kept):
                self.assertIn(kept, packet)
        self.assertEqual(packet.count("<svg"), self.text_of(self.passing).count("<svg"))
        for leaked in (
            "Privileges",
            "refuted if",
            "observation_unit",
            "informative power",
            "discarded as the answer",
            '<p class="declares"',
            '<aside class="discard-record"',
        ):
            with self.subTest(leaked=leaked):
                self.assertNotIn(leaked, packet)

    def test_findings_naming_the_phenomena_pass_and_surface_only_findings_fail(self):
        entry = self.passing
        scope = self.scope_of(entry)
        named = json.loads(
            (SPECIMENS / entry["findings"]["names_the_phenomena"]).read_text(encoding="utf-8")
        )
        surface = json.loads(
            (SPECIMENS / entry["findings"]["surface_only"]).read_text(encoding="utf-8")
        )
        named_report = blind_reader.score(named, FIXTURE, scope)
        self.assertTrue(named_report["passed"], named_report)
        self.assertEqual(
            {v for k, v in named_report["phenomena"].items() if k in scope}, {"named"}
        )
        surface_report = blind_reader.score(surface, FIXTURE, scope)
        self.assertFalse(surface_report["passed"])
        self.assertEqual(
            {v for k, v in surface_report["phenomena"].items() if k in scope}, {"missed"}
        )
        for report in (named_report, surface_report):
            out_of_scope = {
                k for k, v in report["phenomena"].items() if v == "out_of_scope"
            }
            self.assertEqual(
                out_of_scope,
                {p["phenomenon_id"] for p in FIXTURE["planted_phenomena"]} - scope,
            )

    # --- the negative specimen ----------------------------------------------

    def test_negative_specimen_fails_the_gate_it_was_built_to_fail_and_no_other(self):
        entry = self.failing
        signatures = self.signatures_of(entry)
        declared = entry["declared_failure"]
        failures = signature.validate_set(signatures, self.phenomena_in_scope(entry))
        self.assertEqual(len(failures), 1, failures)
        self.assertIn(f"phenomenon not revealed: {declared['phenomenon']}", failures[0])
        # …and not for any of the wrong reasons.
        for sig in signatures:
            with self.subTest(alternative=sig["alternative_id"]):
                self.assertEqual(signature.validate_signature(sig), [])
        for i in range(len(signatures)):
            for j in range(i + 1, len(signatures)):
                self.assertTrue(
                    signature.structurally_distinct(signatures[i], signatures[j]),
                    "the negative specimen must fail on revelation, not on cosmetic collapse",
                )
        text = self.text_of(entry)
        self.assertEqual(text.count('class="declares"'), len(entry["alternatives"]))
        self.assertEqual(text.count('class="ordering-rationale"'), 1)
        self.assert_self_contained(entry)

    def test_negative_specimen_series_is_recomputable_from_the_fixture(self):
        dataset = self.dataset_of(self.failing)
        by_week = {}
        for week, _segment, customers, average in FIXTURE["tables"]["weekly_by_segment"]["rows"]:
            by_week.setdefault(week, []).append((customers, average))
        expected = [
            [
                week,
                sum(c for c, _ in by_week[week]),
                sum(c * a for c, a in by_week[week]) / sum(c for c, _ in by_week[week]),
            ]
            for week in sorted(by_week)
        ]
        rows = dataset["weekly_aggregate"]["rows"]
        self.assertEqual(len(rows), len(expected))
        for (week, customers, average), (e_week, e_customers, e_average) in zip(rows, expected):
            with self.subTest(week=week):
                self.assertEqual(week, e_week)
                self.assertEqual(customers, e_customers)
                self.assertAlmostEqual(average, e_average, delta=0.005)

    def test_negative_specimen_leaves_its_phenomenon_unnamed_under_the_blind_screen(self):
        entry = self.failing
        findings = json.loads(
            (SPECIMENS / entry["findings"]["misses_the_phenomenon"]).read_text(encoding="utf-8")
        )
        scope = self.scope_of(entry)
        report = blind_reader.score(findings, FIXTURE, scope)
        self.assertEqual(report["governance"], "ok")
        self.assertFalse(report["passed"])
        self.assertEqual(scope, {entry["declared_failure"]["phenomenon"]})
        self.assertEqual(
            report["phenomena"][entry["declared_failure"]["phenomenon"]], "missed"
        )
        # The packet cannot carry the phenomenon: no segment-level value survives in it, only the
        # pre-aggregated series the views plot, with that transformation stated on the page.
        packet = blind_reader.build_packet(self.text_of(entry))
        self.assertNotIn("starter", packet)
        self.assertEqual(
            self.dataset_of(entry)["weekly_aggregate"]["columns"],
            ["week", "customers", "avg_revenue_per_customer"],
        )
        self.assertIn("aggregated to one customer-weighted mean per week", packet)

    # --- scope, and the commands the README publishes ------------------------

    def test_scope_is_derived_from_the_tables_a_specimen_consumes(self):
        planted = {p["phenomenon_id"] for p in FIXTURE["planted_phenomena"]}
        for entry in self.manifest["specimens"]:
            with self.subTest(specimen=entry["file"]):
                self.assertNotIn(
                    "phenomena_in_scope",
                    entry,
                    "a producer must not be able to declare its own scope",
                )
                consumed = set(entry["source_tables"])
                self.assertEqual(
                    self.scope_of(entry),
                    {
                        p["phenomenon_id"]
                        for p in FIXTURE["planted_phenomena"]
                        if p["table"] in consumed
                    },
                )
        # Scope follows the data: a table cannot be consumed and its phenomenon excluded.
        self.assertEqual(blind_reader.phenomena_for_tables(FIXTURE, []), set())
        self.assertEqual(
            blind_reader.phenomena_for_tables(FIXTURE, ["weekly_by_segment"]),
            {"sign_reversal_across_segments"},
        )
        self.assertEqual(blind_reader.phenomena_for_tables(FIXTURE, list(FIXTURE["tables"])), planted)
        # An unregistered specimen is answerable for the whole fixture, not for nothing.
        self.assertIsNone(
            blind_reader.scope_for_specimen(FIXTURE, "unregistered.html", self.manifest)
        )

    def test_the_documented_commands_run_as_written(self):
        block = re.search(
            r"## Running the loop\s*```bash\n(.*?)```",
            (SPECIMENS / "README.md").read_text(encoding="utf-8"),
            re.DOTALL,
        )
        self.assertIsNotNone(block, "the specimens README must publish the loop's commands")
        commands = [
            command.strip()
            for command in block.group(1).replace("\\\n", " ").splitlines()
            if command.strip()
        ]
        self.assertEqual(len(commands), 2, commands)
        for command in commands:
            with self.subTest(command=command):
                run = subprocess.run(
                    ["bash", "-c", command], cwd=ROOT, capture_output=True, text=True
                )
                self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        report = json.loads(
            subprocess.run(
                ["bash", "-c", commands[-1]], cwd=ROOT, capture_output=True, text=True
            ).stdout
        )
        self.assertTrue(report["passed"])
        self.assertIn("out_of_scope", set(report["phenomena"].values()))
        # The same CLI still fails the specimen built to fail, on its own scope.
        negative = subprocess.run(
            [
                "bash",
                "-c",
                "python3 harness/blind_reader.py score "
                f"harness/specimens/{self.failing['findings']['misses_the_phenomenon']}",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(negative.returncode, 1, negative.stdout + negative.stderr)
        negative_report = json.loads(negative.stdout)
        self.assertEqual(
            negative_report["phenomena"][self.failing["declared_failure"]["phenomenon"]],
            "missed",
        )

    # --- the pair -----------------------------------------------------------

    def test_the_two_specimens_do_not_share_a_phenomenon_or_a_view_shape(self):
        passing_scope = self.scope_of(self.passing)
        failing_scope = self.scope_of(self.failing)
        self.assertEqual(passing_scope & failing_scope, set())
        passing_tuples = {signature.hard_tuple(s) for s in self.signatures_of(self.passing)}
        failing_tuples = {signature.hard_tuple(s) for s in self.signatures_of(self.failing)}
        self.assertEqual(passing_tuples & failing_tuples, set())
        for a in self.signatures_of(self.passing):
            for b in self.signatures_of(self.failing):
                with self.subTest(pair=(a["alternative_id"], b["alternative_id"])):
                    self.assertTrue(signature.structurally_distinct(a, b))

    def test_specimens_are_documented_as_calibration_cases_not_templates(self):
        manifest_flat = " ".join(json.dumps(self.manifest).split())
        self.assertIn("calibration cases, not shapes to imitate", manifest_flat)
        self.assertIn("findings_are_fixtures", manifest_flat)
        specimens_readme = normalized(SPECIMENS / "README.md")
        for phrase in (
            "calibration cases, not canonical forms",
            "becomes a template",
            "Do not read them as",
            "not produced by an independent reader",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, specimens_readme)
        root_readme = normalized(ROOT / "README.md")
        self.assertIn("calibration cases, not canonical forms", root_readme)
        delivery = normalized(SKILL / "references" / "delivery-contract.md")
        self.assertIn("not as a shape to copy", delivery)

    def test_the_lexical_screen_is_never_presented_as_verification(self):
        contract = normalized(HARNESS / "blind-reader.md")
        calibration = normalized(SKILL / "references" / "calibration.md")
        root_readme = normalized(ROOT / "README.md")
        for document, name in (
            (contract, "blind-reader.md"),
            (calibration, "calibration.md"),
            (root_readme, "README.md"),
        ):
            with self.subTest(document=name):
                self.assertIn("screen, not a verification of legibility", document)
                self.assertIn("lexical", document.casefold())
        self.assertIn("Optimizing against the screen is learning to pass your own exam", contract)
        self.assertIn("promoted on lexical agreement alone", root_readme)
        self.assertIn("No promotion ever rests on lexical agreement alone", calibration)


class RenderVerificationTests(unittest.TestCase):
    """A signature is a claim about a render, so the render is what has to answer it.

    The inventories are produced by a browser and frozen beside each specimen; nothing here
    launches one, so the suite stays hermetic and needs nothing installed.
    """

    @classmethod
    def setUpClass(cls):
        cls.manifest = json.loads((SPECIMENS / "manifest.json").read_text(encoding="utf-8"))

    def specimens(self):
        for entry in self.manifest["specimens"]:
            html = (SPECIMENS / entry["file"]).read_text(encoding="utf-8")
            inventory = (SPECIMENS / entry["file"]).with_suffix(".render.ndjson")
            yield entry, html, inventory

    def test_every_specimen_ships_a_frozen_render_inventory(self):
        for entry, html, inventory in self.specimens():
            with self.subTest(specimen=entry["file"]):
                self.assertTrue(inventory.is_file(), "no measured inventory beside the specimen")
                header, views = render_check.load_inventory(inventory.read_text(encoding="utf-8"))
                self.assertEqual(header["views"], len(entry["alternatives"]))
                self.assertEqual(sorted(views), sorted(entry["alternatives"]))
                self.assertGreater(header["marks"], 0)

    def test_declared_signatures_survive_their_own_render(self):
        for entry, html, inventory in self.specimens():
            with self.subTest(specimen=entry["file"]):
                failures, unmeasured, _ = render_check.check(
                    html, inventory.read_text(encoding="utf-8")
                )
                self.assertEqual(failures, [])
                # Silence about the unmeasured would be the failure mode this reports against.
                self.assertTrue(unmeasured)
                for note in unmeasured:
                    self.assertIn("unchecked, not verified", note)

    def test_specimens_declare_what_the_instrument_needs(self):
        for entry, html, _ in self.specimens():
            with self.subTest(specimen=entry["file"]):
                self.assertIn("data-mark", html)
                for sig in render_check.signatures(html):
                    self.assertIn("source_table", sig, sig.get("alternative_id"))
                    self.assertIn(sig["source_table"], render_check.tables(html))

    def test_the_check_fires_in_every_direction_it_claims(self):
        """An unverified check is a claim. Each rule is broken on purpose and must be caught."""
        entry = next(e for e in self.manifest["specimens"] if e["expectation"] == "pass")
        html = (SPECIMENS / entry["file"]).read_text(encoding="utf-8")
        records = [
            json.loads(line)
            for line in (SPECIMENS / entry["file"])
            .with_suffix(".render.ndjson")
            .read_text(encoding="utf-8")
            .splitlines()
        ]

        def broken(mutate):
            import copy

            mutated = copy.deepcopy(records)
            mutate(mutated)
            failures, _, _ = render_check.check(
                html, "\n".join(json.dumps(record) for record in mutated)
            )
            return failures

        def drop_marks(records):
            records[1]["marks"] = records[1]["marks"][:5]

        def collapse_channel(records):
            for mark in records[1]["marks"]:
                mark["x"] = 200.0

        def unrank(records):
            marks = records[2]["marks"]
            marks[0], marks[3] = marks[3], marks[0]

        def escape_frame(records):
            records[3]["marks"][0]["x"] = 900.0

        def shrink_text(records):
            records[1]["texts"][0]["font_px"] = 6.0

        def collide_text(records):
            first, second = records[1]["texts"][0], records[1]["texts"][1]
            second.update({key: first[key] for key in ("left", "top", "width", "height")})

        cases = (
            (drop_marks, "but drew 5 marks"),
            (collapse_channel, "the channel is declared and not used"),
            (unrank, "is not monotone"),
            (escape_frame, "falls outside the viewBox"),
            (shrink_text, "below the 10.0px floor"),
            (collide_text, "overlap once rendered"),
        )
        for mutate, expected in cases:
            with self.subTest(rule=expected):
                failures = broken(mutate)
                self.assertTrue(failures, "the check did not fire")
                self.assertTrue(
                    any(expected in failure for failure in failures),
                    f"fired for the wrong reason: {failures}",
                )

    def test_the_calibration_log_records_limits_and_falsification(self):
        """A log that only lists wins is a brochure; the entry must carry its own limits."""
        log = " ".join((HARNESS / "calibration-log.md").read_text(encoding="utf-8").split())
        self.assertIn("Round 001", log)
        self.assertIn("Producer and scorer were the same party", log)
        self.assertIn("What would falsify the mechanism", log)
        self.assertIn("Stated before the next round", log)
        self.assertIn("This was not a promotion round", log)
        # No profile, no personal specimen path, no declaration may leak into the public log.
        self.assertNotIn("personal:", log.replace("personal-*/", ""))

    def test_the_reference_states_the_requirements_without_naming_a_tool(self):
        reference = normalized(SKILL / "references" / "render-verification.md")
        for phrase in (
            "A structural signature is a claim about a render",
            "Verify in the other direction",
            "data-mark",
            "data-alt",
            "source_table",
            "Report what could not be measured",
            "unchecked",
            "on conflict Justesse prevails",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, reference)
        for tool in ("playwright", "node ", "chrome", "chromium", ".mjs", "python3"):
            with self.subTest(tool=tool):
                self.assertNotIn(tool, reference.casefold())


if __name__ == "__main__":
    unittest.main()
