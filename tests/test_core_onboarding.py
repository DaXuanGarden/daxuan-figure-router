"""Priority setup is separate from the full routing catalog and runtime QA."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import bootstrap
import skill_bundle
import test_skill_bundle as fixtures

PUBLIC = ['raw', 'general', 'academic', 'clinical', 'ggplot', 'qa']
MANUAL = ['licensed-book', 'author-templates']


class CoreSetupTests(unittest.TestCase):
    def setUp(self):
        self.f = fixtures.SkillBundleTests('runTest')
        self.f.setUp()
        self.addCleanup(self.f.doCleanups)
        for name in PUBLIC + ['extra']:
            self.f.public(name)
        for name in MANUAL:
            self.f.unavailable(name, manual_install={'method': 'licensed_local_copy', 'instructions': 'Provide your own legitimate copy.', 'source_url': None})
        self.f.write_manifest({'default': {'description': 'no files', 'skills': []},
                               'core_figures': {'description': 'priority', 'skills': PUBLIC + MANUAL},
                               'all_public': {'description': 'optional expansion', 'skills': PUBLIC + ['extra']}})
        data = json.loads(self.f.manifest.read_text())
        data['onboarding'] = {'default_profile': 'core_figures', 'priority_skills': PUBLIC + MANUAL,
                              'automatic_skills': PUBLIC, 'manual_skills': MANUAL}
        self.f.manifest.write_text(json.dumps(data))
        self.catalog = self.f.base / 'catalog.json'
        self.catalog.write_text('{"entries": []}')
        self.state = self.f.base / 'state'
        patcher = mock.patch.object(bootstrap.subprocess, 'run', side_effect=AssertionError('Do not execute setup hooks or plotting'))
        self.process = patcher.start()
        self.addCleanup(patcher.stop)

    def execute(self, command='install', **options):
        return bootstrap.execute(command, manifest=self.f.manifest, catalog=self.catalog,
                                 target=self.f.target, roots=[self.f.scan], state_dir=self.state,
                                 transport=fixtures.FixtureTransport(self.f.files), **options)

    def test_default_plan_requests_priority_set_only_and_stays_read_only(self):
        before = self.f.snapshot()
        result = self.execute('plan')
        self.assertEqual(result['skill_files']['requested'], PUBLIC + MANUAL)
        self.assertEqual(result['skill_files']['summary'], {'missing': 6, 'unavailable': 2})
        self.assertFalse(result['ok'])
        self.assertEqual(result['onboarding']['installed_count'], 0)
        self.assertFalse(result['onboarding']['installation_complete'])
        self.assertEqual(before, self.f.snapshot())
        self.assertFalse(self.state.exists())
        self.assertIn('0/8', bootstrap.summary(result))
        self.process.assert_not_called()

    def test_public_core_is_installed_before_manual_gaps_and_repeat_never_downloads(self):
        first = self.execute()
        self.assertEqual(first['skill_files']['summary'], {'installed': 6, 'unavailable': 2})
        self.assertEqual(first['onboarding']['installed_count'], 6)
        self.assertFalse(first['ok'])
        self.assertFalse(first['onboarding']['runtime_verified'])
        self.assertFalse((self.f.target / 'extra').exists())
        self.assertIn('Provide your own legitimate copy', bootstrap.summary(first))
        before = {p.relative_to(self.f.target): p.read_bytes() for p in self.f.target.rglob('*') if p.is_file()}
        repeat = self.execute()
        self.assertEqual(repeat['skill_files']['download_attempts'], 0)
        self.assertEqual(before, {p.relative_to(self.f.target): p.read_bytes() for p in self.f.target.rglob('*') if p.is_file()})
        self.assertFalse(repeat['onboarding']['installation_complete'])
        self.process.assert_not_called()

    def test_existing_licensed_identities_complete_setup_without_redistribution(self):
        for name in MANUAL:
            folder = self.f.scan / name
            folder.mkdir(parents=True)
            (folder / 'SKILL.md').write_bytes(fixtures.source_text(name))
        before = [(self.f.scan / name / 'SKILL.md').read_bytes() for name in MANUAL]
        result = self.execute()
        self.assertTrue(result['ok'])
        self.assertTrue(result['onboarding']['installation_complete'])
        self.assertEqual(result['onboarding']['installed_count'], 8)
        self.assertEqual(before, [(self.f.scan / name / 'SKILL.md').read_bytes() for name in MANUAL])
        self.assertTrue(all(not (self.f.target / name).exists() for name in MANUAL))
        self.assertFalse(result['drawing_execution_verified'])

    def test_explicit_expansion_installs_other_public_sources_after_core(self):
        result = self.execute(profile='all_public')
        self.assertEqual([r['id'] for r in result['skill_files']['skills']], PUBLIC + ['extra'])
        self.assertTrue(result['ok'])
        self.assertEqual(result['onboarding']['installed_count'], 6)
        self.assertFalse(result['onboarding']['installation_complete'])

    def test_individual_skill_request_does_not_expand_to_priority_set(self):
        result = self.execute(skill_ids=['extra'])
        self.assertEqual(result['skill_files']['requested'], ['extra'])
        self.assertTrue(result['ok'])
        self.assertEqual(result['onboarding']['installed_count'], 0)
        self.assertEqual(result['skill_files']['summary'], {'installed': 1})

    def test_invalid_onboarding_metadata_fails_before_download_or_write(self):
        original = json.loads(self.f.manifest.read_text())
        for change in [{'automatic_skills': PUBLIC + [MANUAL[0]]},
                       {'priority_skills': PUBLIC + MANUAL + ['unknown']},
                       {'default_profile': 'no-such-profile'},
                       {'priority_skills': list(reversed(PUBLIC + MANUAL))}]:
            data = copy.deepcopy(original)
            data['onboarding'].update(change)
            self.f.manifest.write_text(json.dumps(data))
            with self.assertRaises(skill_bundle.BundleError):
                self.execute()
            self.assertFalse(self.f.target.exists())


if __name__ == '__main__':
    unittest.main()
