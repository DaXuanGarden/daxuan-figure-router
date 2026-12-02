"""Result inventory boundaries upstream of the renderer coverage audit."""
import gzip
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts' / 'result_inventory.py'
spec = importlib.util.spec_from_file_location('result_inventory', SCRIPT)
inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inventory)


class ResultInventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        data = ('pair\tdb\tannotation\tq\tbeta\tvalid\n'
                'AF\tGTEx\tHeart\t0.001\t1\ttrue\n'
                'AF\tGTEx\tLiver\t0.2\t1\ttrue\n'
                'AF\tHPA\tNeuron\t0.3\t1\ttrue\n')
        (self.base / 'results.tsv').write_text(data)
        self.threshold = {'field': 'q', 'op': '<', 'value': 0.05}

    def source(self, name='GTEx', **changes):
        source = {
            'id': name, 'method': 'MAGMA', 'database': name, 'species': 'human',
            'input_kind': 'mtag_pair', 'evidence_kind': 'enrichment',
            'unit': 'annotation_pair', 'fdr_family': 'BH across database and all pairs',
            'threshold': self.threshold, 'completion': 'completed_significant',
            'tested_count': 2, 'significant_count': 1, 'separate_display_group': 'pair_enrichment',
            'table': {'path': 'results.tsv', 'filters': {'db': [name]},
                      'id_columns': ['pair', 'annotation'],
                      'significance_predicates': [self.threshold, {'field': 'beta', 'op': '>', 'value': 0}]},
        }
        source.update(changes)
        return source

    def manifest(self, *sources, expected=None):
        return {'schema_version': 1, 'expected_scopes': expected or [s['id'] for s in sources],
                'sources': list(sources)}

    def test_all_sources_and_true_zero_retained(self):
        hpa = self.source('HPA', completion='completed_zero_significant', tested_count=1, significant_count=0)
        report = inventory.audit(self.manifest(self.source(), hpa), self.base)
        self.assertEqual(report['verified_scopes'], 2)
        self.assertEqual(report['sources'][1]['observed_significant_count'], 0)
        self.assertFalse(report['FDR_recomputed'])

    def test_expected_scopes_detect_whole_database_omission(self):
        with self.assertRaisesRegex(ValueError, 'missing=.*HPA'):
            inventory.audit(self.manifest(self.source(), expected=['GTEx', 'HPA']), self.base)

    def test_false_zero_status_rejected(self):
        source = self.source(completion='completed_zero_significant', significant_count=0)
        with self.assertRaisesRegex(ValueError, 'significant_count mismatch'):
            inventory.audit(self.manifest(source), self.base)

    def test_single_trait_and_mtag_not_silently_combined(self):
        hpa = self.source('HPA', input_kind='single_trait', completion='completed_zero_significant', tested_count=1, significant_count=0)
        with self.assertRaisesRegex(ValueError, 'mixed input_kind'):
            inventory.audit(self.manifest(self.source(), hpa), self.base)
        hpa['separate_display_group'] = 'single_trait'
        inventory.audit(self.manifest(self.source(), hpa), self.base)

    def test_human_mouse_and_support_enrichment_need_separate_groups(self):
        for field, value in [('species', 'mouse'), ('evidence_kind', 'gene_support'), ('analysis_role', 'exploratory_gain')]:
            with self.subTest(field=field):
                hpa = self.source('HPA', completion='completed_zero_significant', tested_count=1, significant_count=0)
                hpa[field] = value
                with self.assertRaisesRegex(ValueError, 'separate_display_group'):
                    inventory.audit(self.manifest(self.source(), hpa), self.base)

    def test_threshold_cannot_change_between_metadata_and_rule(self):
        source = self.source()
        source['table']['significance_predicates'] = [{'field': 'q', 'op': '<', 'value': 0.2}]
        with self.assertRaisesRegex(ValueError, 'threshold unchanged'):
            inventory.audit(self.manifest(source), self.base)


    def test_duplicate_record_is_not_double_counted(self):
        path = self.base / 'results.tsv'
        path.write_text(path.read_text() + 'AF\tGTEx\tHeart\t0.001\t1\ttrue\n')
        with self.assertRaisesRegex(ValueError, 'duplicate record ID'):
            inventory.audit(self.manifest(self.source()), self.base)

    def test_gzip_and_missing_values_preserved(self):
        data = (self.base / 'results.tsv').read_text().replace('0.2', 'NA')
        with gzip.open(self.base / 'results.tsv.gz', 'wt') as handle:
            handle.write(data)
        source = self.source()
        source['table']['path'] += '.gz'
        report = inventory.audit(self.manifest(source), self.base)
        self.assertEqual(report['sources'][0]['missing_predicate_cells']['q'], 1)

    def test_not_run_does_not_become_zero_significant(self):
        plan = self.source('plan', evidence_kind='plan', completion='not_run',
                           tested_count=0, significant_count=0, table=None, threshold=None,
                           status_note='Only a proposed analysis exists', threshold_note='Not specified in the plan')
        report = inventory.audit(self.manifest(plan), self.base)
        self.assertEqual(report['sources'][0]['completion'], 'not_run')
        plan['completion'] = 'completed_zero_significant'
        with self.assertRaisesRegex(ValueError, 'plan cannot'):
            inventory.audit(self.manifest(plan), self.base)

    def test_all_invalid_models_are_not_a_null_finding(self):
        path = self.base / 'results.tsv'
        path.write_text(path.read_text().replace('\ttrue', '\tfalse'))
        source = self.source(completion='completed_invalid_models', significant_count=0,
                             valid_model_count=0, invalid_model_count=2,
                             status_note='GLM did not converge')
        source['table']['model_valid_predicates'] = [{'field': 'valid', 'op': '==', 'value': True}]
        report = inventory.audit(self.manifest(source), self.base)
        self.assertTrue(report['sources'][0]['model_validity_count_verified'])
        source['completion'] = 'completed_zero_significant'
        with self.assertRaisesRegex(ValueError, 'no valid model'):
            inventory.audit(self.manifest(source), self.base)

    def test_declared_model_counts_are_not_claimed_verified(self):
        source = self.source(valid_model_count=2, invalid_model_count=0, status_note='Validity counts from upstream summary only')
        report = inventory.audit(self.manifest(source), self.base)
        self.assertFalse(report['sources'][0]['model_validity_count_verified'])

    def test_cli_failure_cannot_leave_a_stale_pass_report(self):
        manifest = self.base / 'inventory.json'
        report = self.base / 'report.json'
        data = self.manifest(self.source())
        manifest.write_text(json.dumps(data))
        args = [sys.executable, '-B', str(SCRIPT), '--manifest', str(manifest), '--out', str(report)]
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 0)
        data['expected_scopes'].append('omitted_database')
        manifest.write_text(json.dumps(data))
        self.assertEqual(subprocess.run(args, capture_output=True).returncode, 1)
        self.assertEqual(json.loads(report.read_text())['status'], 'fail')

    def test_cli_report_cannot_overwrite_source_or_manifest(self):
        manifest = self.base / 'inventory.json'
        manifest.write_text(json.dumps(self.manifest(self.source())))
        for path in (manifest, self.base / 'results.tsv'):
            original = path.read_bytes()
            result = subprocess.run([sys.executable, '-B', str(SCRIPT), '--manifest', str(manifest),
                                     '--out', str(path)], capture_output=True)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(path.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
