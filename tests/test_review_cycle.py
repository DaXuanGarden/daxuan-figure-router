"""Exercise the new feedback boundary with real, tiny stdlib PNG fixtures."""
import copy
import importlib.util
import json
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import test_comparison as fixtures

spec = importlib.util.spec_from_file_location('figure_review', HERE.parent / 'scripts/review_cycle.py')
rv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rv)


class ReviewCycleTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.ComparisonTests('runTest')
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.ready()
        self.base = self.fixture.base
        self.run = self.base / 'review'
        rv.init(self.fixture.run, 'interval', self.run, ['scientific', 'layout'])

    def packet(self, role='layout', status='pass', findings=None, resolves=None):
        current = rv.load(self.run)['revisions'][-1]
        return {'revision_id': current['id'], 'preview_sha256': current['preview']['sha256'],
                'reviewer': 'explicit test reviewer, not an actual Skill execution',
                'role': role, 'status': status, 'notes': 'Fixture inspection declaration',
                'viewed_assets': [] if status == 'blocked_environment' else ['preview', 'analysis_file'],
                'at_target_size': status != 'blocked_environment', 'findings': findings or [], 'resolves': resolves or []}

    def issue(self, role='layout', severity='major', fid='label-1'):
        return rv.review(self.run, self.packet(role, 'issues_found', [
            {'id': fid, 'severity': severity, 'location': 'panel A, legend', 'problem': 'Label collision',
             'proposed_change': 'Separate label baselines', 'verification': 'Inspect the new preview and vector export'}]))

    def decide(self, decision='accepted', fid='label-1'):
        return rv.decide(self.run, [{'id': fid, 'decision': decision, 'reason': 'Explicit coordinator decision'}])

    def revise(self, seed=80, analysis=None, metadata=b''):
        state = rv.load(self.run)
        p = self.base / f'revision-{len(state["revisions"])}.png'
        p.write_bytes(fixtures.png_bytes(seed, metadata=metadata))
        a = self.base / 'revision-analysis.json'
        a.write_text(json.dumps(self.fixture.analysis if analysis is None else analysis))
        code = self.base / 'renderer.py'; code.write_text('# fixture renderer only\n')
        receipt = {k: state[k] for k in ('language', 'canvas_mm', 'data_sha256', 'science_sha256')}
        receipt.update(preview=p.name, analysis_file=a.name, code=code.name, note='Separate labels, preserve results')
        return rv.revise(self.run, receipt, self.base)

    def passes(self):
        rv.review(self.run, self.packet('scientific'))
        return rv.review(self.run, self.packet('layout'))

    def test_initial_state_is_not_signoff(self):
        r = rv.check(self.run)
        self.assertFalse(r['ready_for_delivery'])
        self.assertEqual(r['roles'], {'scientific': 'unreviewed', 'layout': 'unreviewed'})

    def test_all_current_roles_can_pass_without_inventing_author_choice(self):
        result = self.passes()
        self.assertTrue(result['ready_for_delivery'])
        self.assertEqual(result['author_decision'], 'not_recorded')
        self.assertIn('not publication acceptance', result['scope'])

    def test_accepted_finding_is_not_closed_by_decision(self):
        self.issue(); self.decide(); result = self.passes()
        self.assertFalse(result['ready_for_delivery'])
        self.assertTrue(result['open_findings'][0]['blocks_delivery'])

    def test_accept_requires_rerender_and_same_role_reinspection(self):
        self.issue(); self.decide()
        close = [{'id': 'label-1', 'reason': 'Label clearance checked in current PNG'}]
        with self.assertRaises(rv.cm.ComparisonError):
            rv.review(self.run, self.packet(resolves=close))
        self.revise()
        with self.assertRaises(rv.cm.ComparisonError):
            rv.review(self.run, self.packet('scientific', resolves=close))
        rv.review(self.run, self.packet('scientific'))
        self.assertTrue(rv.review(self.run, self.packet(resolves=close))['ready_for_delivery'])

    def test_old_review_does_not_transfer_to_new_preview(self):
        old = self.packet()
        self.passes(); self.revise()
        self.assertFalse(rv.check(self.run)['ready_for_delivery'])
        with self.assertRaises(rv.cm.ComparisonError):rv.review(self.run, old)

    def test_scientific_record_change_is_rejected(self):
        with self.assertRaises(rv.cm.ComparisonError):self.revise(analysis={'fake': 1})
        self.assertEqual(len(rv.load(self.run)['revisions']), 1)

    def test_same_pixels_with_different_metadata_is_not_revision(self):
        with self.assertRaises(rv.cm.ComparisonError):self.revise(seed=10, metadata=b'new wrapper')

    def test_scientific_rejection_needs_explicit_reassessment(self):
        self.issue('scientific', severity='minor'); self.decide('rejected')
        self.assertFalse(self.passes()['ready_for_delivery'])
        self.assertTrue(rv.review(self.run, self.packet('scientific', resolves=[
            {'id': 'label-1', 'reason': 'Original report incorrect; source and current figure agree'}]))['ready_for_delivery'])

    def test_scientific_deferred_minor_still_blocks_delivery(self):
        self.issue('scientific', 'minor'); self.decide('deferred')
        self.assertFalse(self.passes()['ready_for_delivery'])

    def test_rejected_blocking_visual_finding_needs_reinspection(self):
        self.issue(severity='blocking');self.decide('rejected')
        self.assertFalse(self.passes()['ready_for_delivery'])
        self.assertTrue(rv.review(self.run, self.packet(resolves=[
            {'id': 'label-1', 'reason': 'Explicitly checked the suspected collision; not present'}]))['ready_for_delivery'])

    def test_invalid_export_does_not_leave_revision_destination(self):
        state = rv.load(self.run)
        preview = self.base / 'new.png';preview.write_bytes(fixtures.png_bytes(90))
        svg = self.base / 'bad.svg';svg.write_text('not an SVG')
        receipt = {k: state[k] for k in ('language', 'canvas_mm', 'data_sha256', 'science_sha256')}
        receipt.update(preview=preview.name, svg=svg.name,
                       analysis_file=str(self.run / state['revisions'][0]['analysis_file']['path']),
                       code=str(self.run / state['revisions'][0]['code']['path']), note='Revised layout')
        with self.assertRaises(Exception):rv.revise(self.run, receipt, self.base)
        self.assertFalse((self.run / 'revisions/r001').exists())
        svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        self.assertEqual(rv.revise(self.run, receipt, self.base)['revision_id'], 'r001')

    def test_minor_visual_limitation_can_be_disclosed(self):
        self.issue(severity='minor'); self.decide('deferred')
        result = self.passes()
        self.assertTrue(result['ready_for_delivery'])
        self.assertEqual(len(result['open_findings']), 1)

    def test_blocked_runtime_is_not_author_rejection(self):
        result = rv.review(self.run, self.packet(status='blocked_environment'))
        self.assertEqual(result['stage'], 'blocked_environment')
        self.assertEqual(result['author_decision'], 'not_recorded')
        self.assertEqual(result['open_findings'], [])

    def test_author_feedback_is_explicit_and_version_bound(self):
        packet = {'revision_id': 'r000', 'source': 'author', 'decision': 'rejected_by_author', 'reason': 'Author prefers another form'}
        self.passes()
        self.assertEqual(rv.author_feedback(self.run, packet)['stage'], 'rejected_by_author')
        packet['source'] = 'agent recommendation'
        with self.assertRaises(rv.cm.ComparisonError):rv.author_feedback(self.run, packet)

    def test_changed_collected_input_or_code_is_detected(self):
        state = rv.load(self.run)
        (self.run / state['revisions'][0]['code']['path']).write_text('changed')
        with self.assertRaises(rv.cm.ComparisonError):rv.check(self.run)

    def test_cached_png_observation_is_bound_to_identical_file_bytes(self):
        state = rv.load(self.run)
        path = self.run / state['revisions'][0]['preview']['path']
        path.write_bytes(fixtures.png_bytes(10, metadata=b'changed after collection'))
        with self.assertRaises(rv.cm.ComparisonError):rv.check(self.run)

    def test_export_pass_requires_actual_supplied_vector_inspection(self):
        self.run = self.base / 'with-export'
        rv.init(self.fixture.run, 'interval', self.run)
        svg = self.base / 'native.svg';svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"/>')
        state = rv.load(self.run);state['revisions'][0]['svg'] = rv.collect(svg, self.run, 'svg');rv.save(self.run,state)
        packet = self.packet('export')
        with self.assertRaises(rv.cm.ComparisonError):rv.review(self.run, packet)
        packet['viewed_assets'].append('svg')
        self.assertEqual(rv.review(self.run,packet)['roles']['export'], 'pass')

    def test_duplicate_finding_ids_are_rejected(self):
        self.issue()
        with self.assertRaises(rv.cm.ComparisonError):self.issue()

    def test_round_budget_is_enforced(self):
        self.revise(80); self.revise(100)
        with self.assertRaises(rv.cm.ComparisonError):self.revise(120)

    def test_scientific_pass_needs_source_record_inspection(self):
        p = self.packet('scientific');p['viewed_assets'] = ['preview']
        with self.assertRaises(rv.cm.ComparisonError):rv.review(self.run, p)

    def test_failed_or_uninspected_reviews_cannot_claim_pass(self):
        p = self.packet();p['at_target_size'] = False
        with self.assertRaises(rv.cm.ComparisonError):rv.review(self.run, p)
        p = self.packet();p['status'] = 'automatic_high_quality'
        with self.assertRaises(rv.cm.ComparisonError):rv.review(self.run, p)

    def test_report_contains_before_after_and_is_escaped(self):
        self.issue();self.decide();self.revise()
        r = rv.report(self.run)
        page = Path(r['report']).read_text()
        self.assertIn('r000', page);self.assertIn('r001', page)
        self.assertIn('Explicit coordinator decision', page)
        self.assertIn('not reinspected', page)


if __name__ == '__main__':unittest.main()
