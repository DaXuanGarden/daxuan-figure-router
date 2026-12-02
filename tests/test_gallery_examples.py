"""Check meaningful record/contract failures without requiring plotting runtimes."""
import copy
import csv
import importlib.util
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import gallery_examples as gallery

spec = importlib.util.spec_from_file_location('gallery_data_contract', ROOT/'examples/gallery/data_contract.py')
contract = importlib.util.module_from_spec(spec)
spec.loader.exec_module(contract)


class GalleryTests(unittest.TestCase):
    def test_published_gallery_has_real_assets_and_complete_record_coverage(self):
        result = gallery.check()
        self.assertTrue(result['ok'])
        counts = {e['id']: e['records'] for e in result['examples']}
        self.assertEqual(counts, {'forest': 6, 'enrichment': 9, 'circular': 30, 'heatmap': 60, 'manhattan': 1540, 'paired': 20})
        self.assertEqual(sum(e['data_kind']=='public_observations' for e in result['examples']), 1)

    def test_only_appropriate_example_tags_match_without_executing_renderers(self):
        _, value = gallery.load()
        entries = [e['id'] for e in value['examples'] if 'paired' in e['tags']]
        self.assertEqual(entries, ['paired'])
        self.assertTrue(all(e['route_claim']=='illustration_only' for e in value['examples']))

    def test_reversed_intervals_and_silent_zero_p_caps_are_rejected(self):
        rows = copy.deepcopy(contract.read('forest'))
        rows[0]['lower'] = '100'
        with self.assertRaises(ValueError):contract.validate('forest', rows)
        rows = copy.deepcopy(contract.read('manhattan'))
        for value in ['0', 'NaN', '-0.1', '1.1']:
            rows[0]['p'] = value
            with self.assertRaises(ValueError):contract.validate('manhattan', rows)

    def test_matrix_missingness_duplicates_and_nonbinary_evidence_are_rejected(self):
        for kind in ['heatmap', 'circular']:
            rows = contract.read(kind)
            with self.assertRaises(ValueError):contract.validate(kind, rows[:-1])
            bad = copy.deepcopy(rows);bad[-1] = dict(bad[0], record='different-record-id')
            with self.assertRaises(ValueError):contract.validate(kind, bad)
        bad = contract.read('circular');bad[0]['support'] = '2'
        with self.assertRaises(ValueError):contract.validate('circular', bad)

    def test_displayed_record_omission_or_changed_q_fails_even_with_the_same_count(self):
        rows = contract.read('enrichment')
        entry = {'id_columns':['record'], 'value_columns':['term','q','genes']}
        with self.assertRaises(ValueError):gallery.displayed_records(entry, rows, rows[:-1])
        changed = copy.deepcopy(rows);changed[0]['q'] = '0.5'
        with self.assertRaises(ValueError):gallery.displayed_records(entry, rows, changed)

    def test_pairing_not_only_distribution_is_preserved(self):
        root = ROOT/'examples/gallery'
        rows = gallery.read_table(root/'data/sleep.csv')
        actual = gallery.read_table(root/'figures/paired-values.csv')
        entry = {'display_layout':'paired_wide', 'id_columns':['ID','group'], 'value_columns':['extra']}
        self.assertEqual(gallery.displayed_records(entry, rows, actual), 20)
        changed = copy.deepcopy(actual)
        changed[0]['condition_2_extra'],changed[1]['condition_2_extra'] = changed[1]['condition_2_extra'],changed[0]['condition_2_extra']
        with self.assertRaises(ValueError):gallery.displayed_records(entry, rows, changed)

    def test_resources_cannot_escape_the_project(self):
        for value in ['../README.md', '/etc/passwd', 'C:\\private\\file']:
            with self.assertRaises(ValueError):gallery.local(ROOT/'examples/gallery', value)


if __name__ == '__main__':unittest.main()
