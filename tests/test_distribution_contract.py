"""Repository-level distribution invariants, independent of installed skills."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import skill_bundle


class DistributionContractTests(unittest.TestCase):
    def test_sources_cover_every_curated_identity_and_default_is_bounded(self):
        manifest = skill_bundle.load_manifest(ROOT / 'references/skill-sources.json')
        catalog = json.loads((ROOT / 'references/capabilities.json').read_text())
        entries = {entry['id']: entry for entry in manifest['skills']}
        self.assertTrue({card['id'] for card in catalog['entries']} <= set(entries))
        self.assertEqual(manifest['profiles']['default']['skills'], [])
        for profile in ['python_starter','r_starter','all_public']:
            self.assertTrue(manifest['profiles'][profile]['skills'])
            self.assertTrue(all(entries[sid]['status']=='verified_public' for sid in manifest['profiles'][profile]['skills']))
        for source in manifest['skills']:
            if source['status']=='verified_public':
                self.assertEqual(len(source['ref']),40)
                self.assertIn('license',source)
            else:
                self.assertTrue(source['reason'])

    def test_examples_are_results_not_silent_fitting_workflows(self):
        import csv
        with (ROOT/'examples/comparison/accepted-results.csv').open() as stream:
            rows=list(csv.DictReader(stream))
        self.assertGreaterEqual(len(rows),3)
        self.assertEqual(set(rows[0]),{'term','estimate','lower','upper','group'})
        for row in rows:
            self.assertLessEqual(float(row['lower']),float(row['estimate']))
            self.assertLessEqual(float(row['estimate']),float(row['upper']))
            self.assertTrue(row['group'])

    def test_complete_profile_and_portable_catalog_do_not_lose_local_identities(self):
        catalog = json.loads((ROOT / 'references/capabilities.json').read_text())
        manifest = skill_bundle.load_manifest(ROOT / 'references/skill-sources.json')
        self.assertEqual(set(manifest['profiles']['current_complete']['skills']), {c['id'] for c in catalog['entries']})
        for card in catalog['entries']:
            self.assertTrue(card['portable_paths'], card['id'])
            reviewed = set(card['source_hashes'].values())
            for hashes in card['portable_paths'].values():
                self.assertTrue(set(hashes) <= reviewed)
        import skill_inventory
        skill_inventory.load_scope(ROOT / 'references/figure-scope.json')

    def test_new_user_core_set_precedes_optional_expansion(self):
        manifest = skill_bundle.load_manifest(ROOT / 'references/skill-sources.json')
        required = {'make-sci-data-figures', 'easyplot', 'academic-figure-skill',
                    'StatsVisual-Skill', 'ggplot2-pub', 'journal-ggplot-stylebook',
                    'r-topjournal-plotting', 'polish-sci-figures'}
        onboarding = manifest['onboarding']
        self.assertEqual(set(onboarding['priority_skills']), required)
        self.assertEqual(onboarding['default_profile'], 'core_figures')
        self.assertEqual(manifest['profiles']['core_figures']['skills'], onboarding['priority_skills'])
        automatic = onboarding['automatic_skills']
        self.assertEqual(manifest['profiles']['all_public']['skills'][:len(automatic)], automatic)
        self.assertEqual(set(onboarding['manual_skills']), {'journal-ggplot-stylebook', 'r-topjournal-plotting'})


if __name__=='__main__':
    unittest.main()
