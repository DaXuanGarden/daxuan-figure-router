"""EvidenceBrief contract tests; no plotting runtime is needed."""

from __future__ import annotations

import copy
import importlib.util
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "evidence_brief.py"
SPEC = importlib.util.spec_from_file_location("evidence_brief", SCRIPT)
evidence_brief = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(evidence_brief)


def valid_brief():
    return {
        "schema_version": "evidence-brief.v1",
        "project": "synthetic LST-CVD gene evidence",
        "hero_question": "Which genes receive support across LST-CVD trait pairs?",
        "unit": "gene×trait-pair",
        "denominator": {"value": 20, "label": "20 candidate genes"},
        "data_status": "accepted-results",
        "methods": ["MAGMA", "TWAS", "SMR"],
        "methods_overlap": True,
        "primary_encoding": {
            "support_grade": "central point lightness, 0-3 methods",
            "method_identity": "fixed outer arcs",
            "trait_category": "bottom category strip",
        },
        "panels": [
            {
                "id": "hero",
                "role": "hero",
                "unit": "gene×trait-pair",
                "question": "Which genes receive support in each trait pair?",
                "statistic": "support_count",
                "denominator": {"value": 20, "label": "genes per trait pair"},
                "encoding": {
                    "support_grade": "point lightness",
                    "method_identity": "outer arcs",
                    "trait_category": "bottom strip",
                },
            },
            {
                "id": "trait_summary",
                "role": "summary",
                "unit": "trait-pair",
                "unit_change_declared": True,
                "question": "Which trait pairs have more three-method consensus?",
                "statistic": "all_methods_gene_count",
                "denominator": {"value": 20, "label": "genes per trait pair"},
                "encoding": {
                    "support_grade": "aligned count track",
                    "method_identity": "not encoded",
                    "trait_category": "shared category strip",
                },
            },
        ],
        "source_url": "https://pmc.ncbi.nlm.nih.gov/articles/PMC13443626/",
        "claim_scope": "style-only",
        "analysis_effect": "none",
    }


class EvidenceBriefTests(unittest.TestCase):
    def test_valid_brief(self):
        result = evidence_brief.validate_brief(valid_brief())
        self.assertTrue(result["ok"])
        self.assertEqual(result["panel_count"], 2)
        self.assertEqual(result["unit_changes_declared"], 1)

    def test_unit_change_requires_declaration(self):
        value = valid_brief()
        del value["panels"][1]["unit_change_declared"]
        with self.assertRaises(evidence_brief.EvidenceBriefError):
            evidence_brief.validate_brief(value)

    def test_overlapping_methods_cannot_be_stacked_without_mode(self):
        value = valid_brief()
        value["panels"][0]["encoding"]["stacked"] = True
        with self.assertRaises(evidence_brief.EvidenceBriefError):
            evidence_brief.validate_brief(value)
        value = valid_brief()
        value["panels"][0]["encoding"]["stacked"] = True
        value["panels"][0]["encoding"]["stacking_mode"] = "support_grade"
        self.assertTrue(evidence_brief.validate_brief(value)["ok"])

    def test_hero_and_panel_ids_are_strict(self):
        value = valid_brief()
        value["panels"][0]["role"] = "summary"
        with self.assertRaises(evidence_brief.EvidenceBriefError):
            evidence_brief.validate_brief(value)
        value = valid_brief()
        value["panels"].append(copy.deepcopy(value["panels"][0]))
        with self.assertRaises(evidence_brief.EvidenceBriefError):
            evidence_brief.validate_brief(value)

    def test_reference_claim_scope_and_analysis_boundary(self):
        value = valid_brief()
        value["claim_scope"] = "data-source"
        with self.assertRaises(evidence_brief.EvidenceBriefError):
            evidence_brief.validate_brief(value)
        value = valid_brief()
        value["analysis_effect"] = "refit"
        with self.assertRaises(evidence_brief.EvidenceBriefError):
            evidence_brief.validate_brief(value)


if __name__ == "__main__":
    unittest.main()
