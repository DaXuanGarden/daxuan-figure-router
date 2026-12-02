#!/usr/bin/env python3
"""Validate an article-level multi-method evidence-figure brief.

The validator checks units, denominators, panel roles and overlapping-method
encodings. It never reads or recomputes scientific results and never runs a
renderer. The brief is a display contract for accepted or derived results.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys


SCHEMA = "evidence-brief.v1"
UNITS = {
    "gene×trait-pair",
    "gene×tissue",
    "locus×trait",
    "trait-pair",
    "gene",
    "locus",
    "tissue",
}
PANEL_ROLES = {"hero", "summary", "mechanism", "supplement"}
DATA_STATES = {"accepted-results", "derived-results"}
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,95}$")
MAX_TEXT = 8192


class EvidenceBriefError(ValueError):
    """A structural or scientific-display-contract error."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise EvidenceBriefError(message)


def read_json(path: Path):
    require(path.is_file(), f"missing JSON file: {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise EvidenceBriefError(f"invalid JSON: {path}: {exc}") from exc


def obj(value, label: str, *, nonempty: bool = False) -> dict:
    require(isinstance(value, dict), f"{label} must be an object")
    require(not nonempty or bool(value), f"{label} must be non-empty")
    return value


def array(value, label: str, *, nonempty: bool = False) -> list:
    require(isinstance(value, list), f"{label} must be an array")
    require(not nonempty or bool(value), f"{label} must be non-empty")
    return value


def text(value, label: str, *, allow_empty: bool = False) -> str:
    require(isinstance(value, str), f"{label} must be text")
    require("\x00" not in value and len(value) <= MAX_TEXT,
            f"{label} contains invalid or oversized text")
    if not allow_empty:
        require(bool(value.strip()), f"{label} must be non-empty")
    return value


def identifier(value, label: str) -> str:
    value = text(value, label)
    require(SAFE_ID.fullmatch(value) is not None, f"{label} has unsafe id: {value!r}")
    return value


def positive_int(value, label: str) -> int:
    require(isinstance(value, int) and not isinstance(value, bool) and value > 0,
            f"{label} must be a positive integer")
    return value


def validate_denominator(value, label: str) -> dict:
    value = obj(value, label, nonempty=True)
    positive_int(value.get("value"), f"{label}.value")
    text(value.get("label"), f"{label}.label")
    return value


def validate_encoding(value, label: str) -> dict:
    value = obj(value, label, nonempty=True)
    for key in ("support_grade", "method_identity", "trait_category"):
        text(value.get(key), f"{label}.{key}")
    if "stacked" in value:
        require(isinstance(value["stacked"], bool), f"{label}.stacked must be boolean")
    if "stacking_mode" in value:
        require(value["stacking_mode"] in {"mutually_exclusive", "support_grade"},
                f"{label}.stacking_mode is invalid")
    return value


def validate_panel(item: dict, index: int, *, hero_unit: str, methods_overlap: bool) -> dict:
    label = f"panels[{index}]"
    item = obj(item, label, nonempty=True)
    ident = identifier(item.get("id"), f"{label}.id")
    require(item.get("role") in PANEL_ROLES,
            f"{label}.role must be one of {sorted(PANEL_ROLES)}")
    unit = text(item.get("unit"), f"{label}.unit")
    require(unit in UNITS, f"{label}.unit must be one of {sorted(UNITS)}")
    text(item.get("question"), f"{label}.question")
    text(item.get("statistic"), f"{label}.statistic")
    validate_denominator(item.get("denominator"), f"{label}.denominator")
    encoding = validate_encoding(item.get("encoding"), f"{label}.encoding")
    if unit != hero_unit:
        require(item.get("unit_change_declared") is True,
                f"{label} changes unit from {hero_unit}; set unit_change_declared=true")
    if methods_overlap and (encoding.get("stacked") is True or "stacked" in encoding.get("layout", "").lower()):
        require(encoding.get("stacking_mode") in {"mutually_exclusive", "support_grade"},
                f"{label} stacks overlapping methods without an explicit stacking_mode")
    if item.get("role") == "hero":
        require(unit == hero_unit, f"{label} hero unit must match hero_unit {hero_unit}")
    return {"id": ident, "role": item["role"], "unit": unit}


def validate_brief(value: dict) -> dict:
    value = obj(value, "EvidenceBrief", nonempty=True)
    require(value.get("schema_version") == SCHEMA, f"schema_version must be {SCHEMA}")
    for key in ("project", "hero_question", "unit"):
        text(value.get(key), key)
    require(value.get("data_status") in DATA_STATES,
            f"data_status must be one of {sorted(DATA_STATES)}")
    hero_unit = value["unit"]
    require(hero_unit in UNITS, f"unit must be one of {sorted(UNITS)}")
    validate_denominator(value.get("denominator"), "denominator")

    methods = array(value.get("methods"), "methods", nonempty=True)
    require(all(isinstance(item, str) and item.strip() for item in methods),
            "methods must contain non-empty strings")
    require(len(set(methods)) == len(methods), "methods must be unique")
    methods_overlap = value.get("methods_overlap")
    require(isinstance(methods_overlap, bool), "methods_overlap must be boolean")
    validate_encoding(value.get("primary_encoding"), "primary_encoding")

    panels = array(value.get("panels"), "panels", nonempty=True)
    require(len(panels) <= 12, "panels must contain at most 12 entries")
    ids = set()
    roles = []
    summaries = []
    for index, item in enumerate(panels):
        info = validate_panel(item, index, hero_unit=hero_unit, methods_overlap=methods_overlap)
        require(info["id"] not in ids, f"duplicate panel id: {info['id']}")
        ids.add(info["id"])
        roles.append(info["role"])
        summaries.append(info)
    require(roles.count("hero") == 1, "panels must contain exactly one hero panel")
    if "source_url" in value:
        source_url = text(value["source_url"], "source_url")
        require(source_url.startswith("https://"), "source_url must use HTTPS")
        require(value.get("claim_scope") == "style-only",
                "claim_scope must be style-only when source_url is provided")
    if "analysis_effect" in value:
        require(value["analysis_effect"] == "none", "analysis_effect must remain none")
    return {
        "ok": True,
        "schema_version": SCHEMA,
        "panel_count": len(panels),
        "hero_unit": hero_unit,
        "method_count": len(methods),
        "methods_overlap": methods_overlap,
        "roles": {role: roles.count(role) for role in sorted(set(roles))},
        "unit_changes_declared": sum(item["unit"] != hero_unit for item in summaries),
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="validate an evidence brief")
    validate.add_argument("--brief", required=True, type=Path)
    validate.add_argument("--json", action="store_true", help="print a JSON summary")
    args = parser.parse_args(argv)
    try:
        brief = args.brief.resolve(strict=True)
        result = validate_brief(read_json(brief))
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else
              f"PASS EvidenceBrief {brief} ({result['panel_count']} panels, {result['method_count']} methods)")
        return 0
    except (OSError, ValueError, TypeError, KeyError, EvidenceBriefError) as exc:
        if getattr(args, "json", False):
            print(json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False))
        else:
            print(f"FAIL {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
