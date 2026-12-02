"""Version-specific coverage and portable bindings, with disposable Skills."""
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import check_routes
import skill_index
import skill_inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / 'drawing/SKILL.md'
        self.path.parent.mkdir()
        self.path.write_text('---\nname: drawing\ndescription: publication figure renderer\n---\n# Source\n')
        self.sha = hashlib.sha256(self.path.read_bytes()).hexdigest()
        self.card = {'id': 'drawing', 'name': 'drawing', 'relative_paths': ['.old/skills/drawing/SKILL.md'],
                     'source_hashes': {'.old/skills/drawing/SKILL.md': self.sha},
                     'portable_paths': {'drawing/SKILL.md': [self.sha]},
                     'role': 'primary', 'backends': ['Python'], 'intents': ['create']}

    def report(self, cards=None, scope=None):
        return skill_inventory.inventory([self.root], {'entries': cards if cards is not None else [self.card]},
                                         {'decisions': scope or []})

    def test_exact_reviewed_source_moves_to_new_root(self):
        result = self.report()
        self.assertEqual(result['counts']['reviewed_route'], 1)
        self.assertTrue(result['scope_complete_for_discovered_candidates'])
        self.assertEqual(result['rows'][0]['backends'], ['Python'])
        self.assertEqual(result['rows'][0]['runtime'], 'untested')

    def test_same_name_changed_source_remains_unreviewed(self):
        self.path.write_text(self.path.read_text() + 'changed source\n')
        result = self.report()
        self.assertEqual(result['counts']['source_changed_review_required'], 1)
        self.assertFalse(result['rows'][0]['backends'])
        self.assertFalse(result['scope_complete_for_discovered_candidates'])

    def test_unrelated_copy_of_same_hash_not_promoted_by_hash_alone(self):
        other = self.root / 'unrelated/SKILL.md'
        other.parent.mkdir()
        self.path.rename(other)
        result = self.report()
        self.assertEqual(result['counts']['unclassified_review_required'], 1)
        self.assertFalse(result['rows'][0]['catalog_ids'])

    def test_scope_exclusion_never_grants_renderer_capability(self):
        decision = {'skill_sha256': self.sha, 'decision': 'excluded', 'reason': 'paper writing with figure mentions'}
        result = self.report(cards=[], scope=[decision])
        self.assertEqual(result['counts']['scope_excluded'], 1)
        self.assertEqual(result['counts']['reviewed_route'], 0)
        self.assertFalse(result['rows'][0]['roles'])
        self.path.write_text(self.path.read_text() + 'new version\n')
        self.assertEqual(self.report(cards=[], scope=[decision])['counts']['unclassified_review_required'], 1)

    def test_catalog_rejects_nonportable_paths_and_missing_hashes(self):
        for path, hashes in [('../drawing/SKILL.md', [self.sha]), ('/drawing/SKILL.md', [self.sha]),
                             ('drawing\\SKILL.md', [self.sha]), ('C:/drawing/SKILL.md', [self.sha]),
                             ('drawing/SKILL.md', []), ('drawing/SKILL.md', ['no-hash'])]:
            card = dict(self.card, portable_paths={path: hashes})
            self.assertTrue(check_routes.validate_catalog({'entries': [card]}), path)
        self.assertFalse(check_routes.validate_catalog({'entries': [self.card]}))

    def test_scope_validation_rejects_duplicate_and_unknown_decisions(self):
        decision = {'skill_sha256': self.sha, 'decision': 'excluded', 'reason': 'metadata scope'}
        path = self.root / 'scope.json'
        for decisions in [[decision, decision], [dict(decision, decision='primary')], [dict(decision, skill_sha256='bad')]]:
            path.write_text(json.dumps({'schema_version': 1, 'decisions': decisions}))
            with self.assertRaises(ValueError):
                skill_inventory.load_scope(path)

    def test_changed_source_does_not_inherit_historical_resource_defects(self):
        self.card['resource_checks'] = [{'path': 'old-only-template.py', 'required': True}]
        self.assertTrue(self.report()['rows'][0]['missing_required_resources'])
        self.path.write_text(self.path.read_text() + 'different upstream layout\n')
        self.assertFalse(self.report()['rows'][0]['missing_required_resources'])

    def test_setup_emits_exact_review_queue_for_changed_and_unknown_sources(self):
        import bootstrap
        self.path.write_text(self.path.read_text() + 'new public revision\n')
        self.card['resource_checks'] = [{'path': 'old-template.py', 'required': True}]
        result = bootstrap.capabilities([self.root], {'entries': [self.card]})
        self.assertEqual(result['source_review_required'], 1)
        self.assertEqual(result['review_queue'][0]['paths'], [str(self.path)])
        self.assertFalse(result['resources_missing'])
        unknown = bootstrap.capabilities([self.root], {'entries': []})
        self.assertEqual(unknown['source_review_required'], 1)


if __name__ == '__main__':
    unittest.main()
