#!/usr/bin/env python3
"""Replay synthetic comparison contracts against current and frozen collectors.

This checks CLI contracts, not LLM prompt following or visual aesthetics.
The optional baseline is a frozen, pre-change comparison.py supplied locally.
No plotting backend, network, private research data, or package install is used.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def variant(identifier, form, mark, layout, statistic, uncertainty, style="clean"):
    return {"id": identifier, "title": identifier, "form": form,
            "style_family": style, "rationale": "Display the same supplied synthetic records.",
            "primary_skill": None, "helpers": [],
            "encoding": {"mark": mark, "layout": layout, "statistic": statistic,
                         "uncertainty": uncertainty}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    current = Path(__file__).resolve().parents[1] / "scripts" / "comparison.py"
    scripts = {"current": current}
    if args.baseline:
        scripts["baseline"] = args.baseline.resolve(strict=True)
    positive = {
        "schema_version": 1, "title": "Synthetic same-data alternatives",
        "input_file": "accepted.csv", "analysis_file": "analysis.json",
        "language": "R", "canvas_mm": [180, 140],
        "comparison_mode": "alternative_forms",
        "data_contract": {"state": "accepted_results", "synthetic": True,
                          "record_ids": ["r1", "r2"], "analysis_effect": "none",
                          "interval": "supplied pointwise 95% interval", "p_column": "p"},
        "variants": [
            variant("A", "coefficient forest", "point_interval", "grouped_rows", "effect_estimate", "supplied_interval"),
            variant("B", "significance lollipop", "lollipop", "ranked_rows", "p_value", "none"),
            variant("C", "significance matrix", "point", "matrix", "p_value", "none")]
    }
    palette = copy.deepcopy(positive)
    palette["variants"] = [variant("A", "significance plot", "point", "ranked_rows", "p_value", "none", "blue"),
                           variant("B", "significance plot", "point", "ranked_rows", "p_value", "none", "orange")]
    misleading = copy.deepcopy(positive)
    misleading["variants"] = [variant("A", "significance forest", "point", "ranked_rows", "p_value", "none"),
                              variant("B", "significance matrix", "point", "matrix", "p_value", "none")]
    cases = [("distinct_forms_not_only_palettes", "同一数据给不同形式，不只是换颜色", palette, False),
             ("p_only_not_effect_forest", "只有组织和 P 值，给简单图，不伪造森林图", misleading, False),
             ("honest_three_encodings", "同一记录给真实森林图、P 值棒棒糖和点阵", positive, True)]
    result = {"scope": "synthetic CLI contract replay; not blind LLM or aesthetic evaluation",
              "synthetic_records": 2,
              "scripts": {name: {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
                          for name, path in scripts.items()}, "cases": []}
    with tempfile.TemporaryDirectory() as directory:
        base = Path(directory)
        (base / "accepted.csv").write_text("id,coefficient,low,high,p\nr1,1.2,0.9,1.5,0.001\nr2,0.8,0.5,1.1,0.02\n")
        (base / "analysis.json").write_text(json.dumps({"synthetic": True, "rows": 2, "analysis_effect": "none"}))
        for case_id, prompt, brief, expected in cases:
            brief_path = base / (case_id + ".json")
            brief_path.write_text(json.dumps(brief))
            row = {"case": case_id, "typical_request": prompt, "expected_current_accept": expected}
            for name, script in scripts.items():
                process = subprocess.run([sys.executable, "-B", str(script), "plan", "--brief", str(brief_path),
                                          "--outdir", str(base / (case_id + "-" + name))],
                                         capture_output=True, text=True, check=False)
                try:
                    output = json.loads(process.stdout)
                except json.JSONDecodeError:
                    output = {"error": "CLI did not return JSON"}
                row[name] = {"accepted": process.returncode == 0, "exit_code": process.returncode}
                if process.returncode:
                    row[name]["reason"] = output.get("message", output.get("error", "CLI returned nonzero"))
            row["current_matches_expected"] = row["current"]["accepted"] == expected
            result["cases"].append(row)
    result["pass"] = all(row["current_matches_expected"] for row in result["cases"])
    encoded = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.out:
        args.out.write_text(encoded, encoding="utf-8")
    print(encoded, end="")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
