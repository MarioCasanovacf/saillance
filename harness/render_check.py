#!/usr/bin/env python3
"""Check a delivered study's declared signatures against its measured render.

Standard library only. This is the direction that proves something: a structural signature is
a claim about a render, and the render is the only thing that can answer it. Until this ran,
a producer could declare `observation_unit: raw_row` and draw three marks, or declare a
variable on `x` and put every mark in one column, and every gate in this repository passed.

    node harness/inspect_render.mjs <specimen.html> > <specimen>.render.ndjson   # measure
    python3 harness/render_check.py <specimen.html> <specimen>.render.ndjson     # judge

The inventory is produced by a browser and frozen beside each specimen, so this checker — and
the test suite that calls it — needs no browser, no network, and nothing installed.

What it cannot measure is reported, never assumed: `facet`, `color`, and `size` carry no check
here, because a check with no specimen to fail against is a claim, not an instrument.
"""

import json
import re
import sys
from pathlib import Path

HARNESS = Path(__file__).parent
SIGNATURE_BLOCK = re.compile(
    r"class=\"structural-signature\">\s*(\{.*?\})\s*</script>", re.DOTALL
)
DATASET_BLOCK = re.compile(
    r"<script type=\"application/json\" id=\"dataset\">(.*?)</script>", re.DOTALL
)
MEASURED_CHANNELS = ("x", "y", "order")
UNMEASURED_CHANNELS = ("facet", "color", "size")
MINIMUM_TEXT_PX = 10.0
TOLERANCE = 0.5


def signatures(html_text):
    return [json.loads(block) for block in SIGNATURE_BLOCK.findall(html_text)]


def tables(html_text):
    """The inlined tables, so declarations can be checked against the data actually shipped."""
    match = DATASET_BLOCK.search(html_text)
    if match is None:
        return {}
    dataset = json.loads(match.group(1))
    return {
        name: value
        for name, value in dataset.items()
        if isinstance(value, dict) and isinstance(value.get("rows"), list)
    }


def distinct_values(table, variable):
    """How many values the variable takes in the shipped data, or None when it is derived."""
    columns = table.get("columns") or []
    if variable not in columns:
        return None
    index = columns.index(variable)
    return len({row[index] for row in table["rows"]})


def load_inventory(ndjson_text):
    header, views = None, {}
    for line in ndjson_text.splitlines():
        if not line.strip():
            continue
        record = json.loads(line)
        if record["record"] == "specimen":
            header = record
        elif record["record"] == "view":
            views[record["alternative_id"]] = record
    return header, views


def encoded_extent(marks):
    """The dimension the marks actually vary in: the one carrying the quantity."""
    widths = [m["width"] for m in marks]
    heights = [m["height"] for m in marks]
    return "width" if len(set(widths)) >= len(set(heights)) else "height"


def monotone(values):
    return values == sorted(values) or values == sorted(values, reverse=True)


def check_view(sig, view, data):
    """Failures and unmeasured claims for one alternative: what it declared against what it drew."""
    failures, unmeasured = [], []
    alt = sig.get("alternative_id", "?")
    marks = view["marks"]
    if not marks:
        return (
            [f"{alt}: no data mark carries data-mark, so nothing about this view is measurable"],
            unmeasured,
        )

    unit = sig["observation_unit"]
    name = sig.get("source_table")
    table = data.get(name)
    if name is not None and table is None:
        failures.append(f"{alt}: source_table {name!r} is not among the inlined tables {sorted(data)}")
    elif name is None and len(data) > 1:
        failures.append(
            f"{alt}: source_table is required when the deliverable inlines more than one table"
        )
    elif table is not None:
        expected = len(table["rows"])
        drawn = len(marks)
        if unit == "raw_row" and drawn != expected:
            failures.append(
                f"{alt}: declares raw_row on {name} ({expected} rows) but drew {drawn} marks"
            )
        if unit == "rank_position" and drawn != expected:
            failures.append(
                f"{alt}: declares rank_position on {name} ({expected} rows) but drew {drawn} marks"
            )
        if unit == "period_delta" and drawn != expected - 1:
            failures.append(
                f"{alt}: declares period_delta on {name} ({expected} rows) but drew {drawn} marks, "
                f"not the {expected - 1} a change series has"
            )
        if unit == "group_aggregate" and drawn > expected:
            failures.append(
                f"{alt}: declares group_aggregate on {name} ({expected} rows) but drew {drawn} marks, "
                "which is more marks than there are rows to aggregate"
            )

    centers = {
        "x": {round(m["x"] + m["width"] / 2, 2) for m in marks},
        "y": {round(m["y"] + m["height"] / 2, 2) for m in marks},
    }
    for variable, channel in sig["channels"].items():
        if channel not in ("x", "y"):
            continue
        # A declared position channel has to realize as many distinct positions as the variable
        # has values in the shipped data. Grounding it in the data is what keeps the check from
        # firing on a view whose values are genuinely equal — which is often the finding.
        values = None if table is None else distinct_values(table, variable)
        if values is None:
            unmeasured.append(
                f"{alt}: {variable} on {channel} is derived rather than a column of "
                f"{name!r}, so the positions it realizes are unchecked, not verified"
            )
            continue
        required = min(values, len(marks))
        if len(centers[channel]) < required:
            failures.append(
                f"{alt}: declares {variable} on {channel} with {values} distinct values in "
                f"{name}, but the marks realize only {len(centers[channel])} distinct {channel} "
                f"positions — the channel is declared and not used"
            )
    if sig["transformation"] == "rank":
        extent = encoded_extent(marks)
        if not monotone([m[extent] for m in marks]):
            failures.append(
                f"{alt}: declares transformation rank, but the marks' {extent} is not monotone "
                "in document order, so the drawn order is not the ranked order"
            )

    box = view["view_box"]
    for mark in marks:
        outside = (
            mark["x"] < box["x"] - TOLERANCE
            or mark["y"] < box["y"] - TOLERANCE
            or mark["x"] + mark["width"] > box["x"] + box["width"] + TOLERANCE
            or mark["y"] + mark["height"] > box["y"] + box["height"] + TOLERANCE
        )
        if outside:
            failures.append(f"{alt}: mark {mark['name']!r} falls outside the viewBox")

    for text in view["texts"]:
        if text["font_px"] < MINIMUM_TEXT_PX:
            failures.append(
                f"{alt}: text {text['text']!r} renders at {text['font_px']}px, below the "
                f"{MINIMUM_TEXT_PX}px floor at this viewport"
            )
    for i, first in enumerate(view["texts"]):
        for second in view["texts"][i + 1:]:
            overlap_x = min(first["left"] + first["width"], second["left"] + second["width"]) - max(
                first["left"], second["left"]
            )
            overlap_y = min(first["top"] + first["height"], second["top"] + second["height"]) - max(
                first["top"], second["top"]
            )
            if overlap_x > 1 and overlap_y > 1:
                failures.append(
                    f"{alt}: text {first['text']!r} and {second['text']!r} overlap once rendered"
                )
    return failures, unmeasured


def check(html_text, ndjson_text):
    """Returns (failures, unmeasured). Empty failures means the render backs every claim."""
    header, views = load_inventory(ndjson_text)
    data = tables(html_text)
    failures, unmeasured = [], []
    declared = signatures(html_text)
    declared_ids = [s.get("alternative_id") for s in declared]
    for alt in declared_ids:
        if alt not in views:
            failures.append(f"{alt}: declared a signature but rendered no measurable view")
    for alt in views:
        if alt not in declared_ids:
            failures.append(f"{alt}: rendered a view that declares no signature")
    for sig in declared:
        view = views.get(sig.get("alternative_id"))
        if view is None:
            continue
        view_failures, view_unmeasured = check_view(sig, view, data)
        failures.extend(view_failures)
        unmeasured.extend(view_unmeasured)
        for variable, channel in sig["channels"].items():
            if channel in UNMEASURED_CHANNELS:
                unmeasured.append(
                    f"{sig.get('alternative_id')}: {variable} on {channel} — this instrument "
                    "does not measure that channel; it is unchecked, not verified"
                )
    return failures, unmeasured, header


def main(argv):
    if len(argv) != 2:
        print("usage: render_check.py <specimen.html> <specimen>.render.ndjson")
        return 2
    html_text = Path(argv[0]).read_text(encoding="utf-8")
    ndjson_text = Path(argv[1]).read_text(encoding="utf-8")
    failures, unmeasured, header = check(html_text, ndjson_text)
    report = {
        "specimen": argv[0],
        "measured_at_viewport": (header or {}).get("viewport"),
        "views": (header or {}).get("views"),
        "marks": (header or {}).get("marks"),
        "failures": failures,
        "unmeasured": unmeasured,
        "passed": not failures,
    }
    print(json.dumps(report, indent=2))
    return 0 if not failures else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
