#!/usr/bin/env python3
"""Reference implementation of the blind-reader contract (blind-reader.md).

Standard library only. Two operations:

  build-packet  strip the analytical apparatus from a specimen HTML file
  score         score a findings JSON file against the fixture's blind_evidence_keys

This module is the semantics of record for the local execution context. The optional
serenissima adapter routes execution elsewhere but never changes these semantics.
"""

import json
import re
import sys
from pathlib import Path

HARNESS = Path(__file__).parent
MANIFEST = HARNESS / "specimens" / "manifest.json"
STRIP_CLASSES = ("structural-signature", "declares", "discard-record", "ordering-rationale")
READER_INSTRUCTION = (
    "Describe what these views show about the data. Report anything that would change a "
    "decision made on this data. For each finding, say which view supports it."
)


def build_packet(html_text):
    """Return the specimen HTML with every marked analytical-apparatus element removed.

    The delivery contract requires the apparatus to sit in dedicated elements whose opening
    tag carries the marker class; this strips exactly those nodes.
    """
    for marker in STRIP_CLASSES:
        script_pattern = re.compile(
            r"<script\b[^>]*class=\"[^\"]*\b%s\b[^\"]*\"[^>]*>.*?</script>" % re.escape(marker),
            re.DOTALL | re.IGNORECASE,
        )
        html_text = script_pattern.sub("", html_text)
        element_pattern = re.compile(
            r"<(?P<tag>[a-z][a-z0-9]*)\b[^>]*class=\"[^\"]*\b%s\b[^\"]*\"[^>]*>.*?</(?P=tag)>"
            % re.escape(marker),
            re.DOTALL | re.IGNORECASE,
        )
        html_text = element_pattern.sub("", html_text)
    return html_text


def statement_matches(statement, key_group):
    """Every term in the group must appear in the statement, case-insensitive substring.

    This is a screen, not a verification of legibility: substring conjunction is keyword
    bingo and fails in both directions — a correct finding phrased in other vocabulary is
    scored missed, and a parroted one is scored named. It is kept because a deterministic
    standard-library floor discards noise and surface-only readings at no cost. The judgment
    belongs to the blind rubric and to an adjudicator who is not the producer; see
    blind-reader.md, and never promote a rule on lexical agreement alone.
    """
    lowered = statement.casefold()
    return all(term.casefold() in lowered for term in key_group)


def phenomenon_named(phenomenon, findings):
    groups = phenomenon["blind_evidence_keys"]["any_of"]
    return any(
        statement_matches(finding["statement"], group)
        for finding in findings
        for group in groups
    )


def phenomena_for_tables(fixture, source_tables):
    """The phenomena a study is answerable for: those planted in the tables it consumes.

    Scope is derived from data consumption, never from a list the producer writes: a study
    cannot drop a phenomenon from its own scope without dropping the table that carries it.
    """
    tables = set(source_tables)
    return {
        phenomenon["phenomenon_id"]
        for phenomenon in fixture["planted_phenomena"]
        if phenomenon["table"] in tables
    }


def scope_for_specimen(fixture, specimen, manifest=None):
    """Derive a specimen's scope from the manifest's source_tables, or None when unknown.

    None means every planted phenomenon is in scope, which is the conservative reading: an
    unregistered specimen is answerable for the whole fixture rather than for nothing.
    """
    if manifest is None:
        if not MANIFEST.is_file():
            return None
        manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for entry in manifest.get("specimens", []):
        if entry.get("file") == specimen:
            return phenomena_for_tables(fixture, entry.get("source_tables", ()))
    return None


def score(findings_doc, fixture, phenomena_in_scope=None):
    """Score a findings document. Returns a report dict; see blind-reader.md for semantics.

    Every planted phenomenon appears in the report as `named`, `missed`, or `out_of_scope`.
    `passed` means the study revealed what was present in the data it used: a phenomenon
    planted in a table the study never touched cannot count against it, and a phenomenon
    planted in a table it did touch cannot be excused.
    """
    report = {"governance": "ok", "phenomena": {}, "passed": True}
    reader = findings_doc.get("reader", "")
    producer = findings_doc.get("producer", "")
    if not reader or not producer:
        report["governance"] = "refused: findings must declare both reader and producer"
        report["passed"] = False
        return report
    if reader == producer:
        report["governance"] = "refused: producer may not be the blind reader (producer != approver)"
        report["passed"] = False
        return report
    findings = findings_doc.get("findings", [])
    for phenomenon in fixture["planted_phenomena"]:
        pid = phenomenon["phenomenon_id"]
        if phenomena_in_scope is not None and pid not in phenomena_in_scope:
            report["phenomena"][pid] = "out_of_scope"
            continue
        named = phenomenon_named(phenomenon, findings)
        report["phenomena"][pid] = "named" if named else "missed"
        if not named:
            report["passed"] = False
    return report


def main(argv):
    if len(argv) >= 2 and argv[0] == "build-packet":
        source = Path(argv[1])
        packet = build_packet(source.read_text(encoding="utf-8"))
        if len(argv) >= 3:
            Path(argv[2]).write_text(packet, encoding="utf-8")
            print(f"packet written: {argv[2]}")
        else:
            sys.stdout.write(packet)
        return 0
    if len(argv) >= 2 and argv[0] == "score":
        findings_doc = json.loads(Path(argv[1]).read_text(encoding="utf-8"))
        fixture = json.loads((HARNESS / "fixture.json").read_text(encoding="utf-8"))
        scope = scope_for_specimen(fixture, findings_doc.get("specimen", ""))
        report = score(findings_doc, fixture, scope)
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 1
    print("usage: blind_reader.py build-packet <specimen.html> [out.html]")
    print("       blind_reader.py score <findings.json>")
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
