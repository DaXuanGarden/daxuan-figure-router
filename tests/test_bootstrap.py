"""Offline setup boundaries; never create a real venv, install, or run R."""

from __future__ import annotations

import copy
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


HERE = Path(__file__).resolve().parent
with mock.patch.object(sys, "path", [str(HERE.parent / "scripts"), str(HERE), *sys.path]):
    bootstrap = importlib.import_module("bootstrap")
    fixtures = importlib.import_module("test_skill_bundle")

bundle = bootstrap.bundle
RUNNER = bootstrap.run
DEFINITIONS = {
    "schema_version": 1,
    "python": {"plot": {"requirements": ["numpy>=1.24"], "modules": ["numpy"]}},
    "r": {"plot": {"packages": ["ggplot2"]}},
}


def start_patch(case, patcher):
    value = patcher.start()
    case.addCleanup(patcher.stop)
    return value


class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.SkillBundleTests("runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.public()
        self.fixture.write_manifest({"all_public": {"description": "fixture", "skills": ["alpha"]}})
        self.base = self.fixture.base
        self.catalog = self.base / "catalog.json"
        self.catalog.write_text(json.dumps({"entries": []}))
        self.state = self.base / "host-state"
        self.network = start_patch(self, mock.patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("network forbidden")))
        self.process = start_patch(self, mock.patch.object(bootstrap.subprocess, "run", side_effect=AssertionError("subprocess forbidden")))
        start_patch(self, mock.patch.object(bootstrap.shutil, "which", return_value=None))

    def execute(self, command="install", **overrides):
        options = dict(manifest=self.fixture.manifest, catalog=self.catalog,
                       target=self.fixture.target, roots=[self.fixture.scan], state_dir=self.state,
                       runtime_definitions=copy.deepcopy(DEFINITIONS),
                       transport=fixtures.FixtureTransport(self.fixture.files))
        options.update(overrides)
        return bootstrap.execute(command, **options)

    def test_plan_and_status_are_offline_and_write_nothing_even_with_runtime_flags(self):
        before = self.fixture.snapshot()
        transport = mock.Mock(spec=["fetch"])
        transport.fetch.side_effect = AssertionError("plan/status must be offline")
        with mock.patch.object(bootstrap, "prepare_python") as python, mock.patch.object(bootstrap, "prepare_r") as r:
            for command in ("plan", "status"):
                with self.subTest(command=command):
                    result = self.execute(command, transport=transport, python_profile="plot", r_profile="plot")
                    self.assertTrue(result["read_only"])
                    self.assertTrue(result["ok"])
                    self.assertEqual(result["skill_files"]["summary"], {"missing": 1})
                    self.assertEqual(result["runtime"], {"python": "not_prepared", "r": "not_prepared"})
            python.assert_not_called()
            r.assert_not_called()
        self.assertEqual(before, self.fixture.snapshot())
        self.assertFalse(self.fixture.target.parent.exists())
        self.assertFalse(self.state.exists())
        transport.fetch.assert_not_called()
        self.network.assert_not_called()
        self.process.assert_not_called()

    def test_default_install_prepares_skill_files_but_no_runtime_or_drawing(self):
        with mock.patch.object(bootstrap, "prepare_python") as python, mock.patch.object(bootstrap, "prepare_r") as r:
            result = self.execute()
        self.assertTrue(result["ok"])
        self.assertEqual(result["skill_files"]["summary"], {"installed": 1})
        self.assertEqual(result["runtime_plan"]["python"], None)
        self.assertEqual(result["runtime"], {"python": "not_prepared", "r": "not_prepared"})
        self.assertFalse(result["drawing_execution_verified"])
        self.assertFalse(result["routing"]["runtime_certified_by_catalog"])
        self.assertEqual(result["host_services"]["image_generation"], "requires_actual_host_tool_check")
        python.assert_not_called()
        r.assert_not_called()
        self.process.assert_not_called()
        self.assertEqual(json.loads((self.state / "setup-report.json").read_text()), result)
        self.assertEqual((self.fixture.target / "alpha/scripts/draw.py").read_bytes(), self.fixture.files["skills/alpha/scripts/draw.py"])

    def test_unavailable_source_blocks_dependents_without_false_success(self):
        self.fixture.entries[0]["requires"] = ["private"]
        self.fixture.unavailable("private")
        transport = mock.Mock(spec=["fetch"], fetch=mock.Mock(side_effect=AssertionError("unavailable sources stay offline")))
        result = self.execute(skill_ids=["alpha"], transport=transport)
        self.assertFalse(result["ok"])
        self.assertEqual([row["state"] for row in result["skill_files"]["skills"]], ["unavailable", "dependency_blocked"])
        self.assertFalse((self.fixture.target / "alpha").exists())
        self.assertFalse(json.loads((self.state / "setup-report.json").read_text())["ok"])
        transport.fetch.assert_not_called()

    def test_public_source_without_license_metadata_fails_before_download_or_write(self):
        self.fixture.entries[0].pop("license")
        self.fixture.write_manifest()
        before = self.fixture.snapshot()
        transport = mock.Mock(spec=["fetch"])
        with self.assertRaises(bundle.BundleError) as error:
            self.execute(transport=transport)
        self.assertEqual(error.exception.code, "invalid_manifest")
        self.assertEqual(before, self.fixture.snapshot())
        self.assertFalse(self.state.exists())
        transport.fetch.assert_not_called()

    def test_existing_custom_identity_is_skipped_without_touching_its_files(self):
        root = self.fixture.scan / "custom-name"
        root.mkdir(parents=True)
        skill = root / "SKILL.md"
        skill.write_bytes(fixtures.source_text("alpha") + b"Local accepted changes\n")
        before = skill.read_bytes(), skill.stat().st_mtime_ns
        transport = mock.Mock(spec=["fetch"], fetch=mock.Mock(side_effect=AssertionError("existing identity must not download")))
        result = self.execute(transport=transport)
        self.assertTrue(result["ok"])
        self.assertEqual(result["skill_files"]["summary"], {"present": 1})
        self.assertEqual(result["skill_files"]["skills"][0]["action"], "skip")
        self.assertEqual(before, (skill.read_bytes(), skill.stat().st_mtime_ns))
        self.assertFalse(self.fixture.target.exists())
        transport.fetch.assert_not_called()

    def test_explicit_host_only_source_is_blocked_not_installed_as_a_file(self):
        self.fixture.unavailable("host-only", status="system")
        transport = mock.Mock(spec=["fetch"])
        result = self.execute(skill_ids=["host-only"], transport=transport)
        self.assertFalse(result["ok"])
        self.assertEqual(result["skill_files"]["summary"], {"system": 1})
        self.assertFalse(self.fixture.target.exists())
        self.assertEqual(result["source_registry"]["other"][0]["status"], "system")
        transport.fetch.assert_not_called()

    def test_runtime_preparation_requires_each_explicit_flag(self):
        for requested in ("python", "r", "both"):
            with self.subTest(requested=requested):
                state = self.base / ("state-" + requested)
                options = {"state_dir": state}
                if requested in {"python", "both"}:
                    options["python_profile"] = "plot"
                if requested in {"r", "both"}:
                    options["r_profile"] = "plot"
                with mock.patch.object(bootstrap, "prepare_python", return_value={"state": "prepared", "actual_drawing_executed": False}) as python, mock.patch.object(bootstrap, "prepare_r", return_value={"state": "prepared", "actual_drawing_executed": False}) as r:
                    result = self.execute(**options)
                self.assertTrue(result["ok"])
                if "python_profile" in options:
                    python.assert_called_once_with(state / "python", "plot", DEFINITIONS["python"]["plot"])
                else:
                    python.assert_not_called()
                if "r_profile" in options:
                    r.assert_called_once_with(state / "R-library", "plot", DEFINITIONS["r"]["plot"])
                else:
                    r.assert_not_called()
        self.process.assert_not_called()

    def test_runtime_failure_is_blocked_environment_even_when_skill_install_succeeds(self):
        failure = bundle.BundleError("missing_Rscript", "fixture missing runtime")
        with mock.patch.object(bootstrap, "prepare_r", side_effect=failure):
            result = self.execute(r_profile="plot")
        self.assertEqual(result["skill_files"]["summary"], {"installed": 1})
        self.assertFalse(result["ok"])
        self.assertEqual(result["runtime"]["r"]["state"], "blocked_environment")
        self.assertEqual(result["runtime"]["r"]["reason"], "missing_Rscript")
        self.assertFalse(result["drawing_execution_verified"])
        self.assertFalse(json.loads((self.state / "setup-report.json").read_text())["ok"])

    def test_unknown_skill_and_runtime_profiles_are_offline_errors(self):
        for options, code in (({"python_profile": "unknown"}, "unknown_runtime_profile"),
                              ({"r_profile": "unknown"}, "unknown_runtime_profile"),
                              ({"profile": "unknown"}, "unknown_profile")):
            with self.subTest(options=options):
                before = self.fixture.snapshot()
                transport = mock.Mock(spec=["fetch"])
                with self.assertRaises(bundle.BundleError) as error:
                    self.execute(transport=transport, **options)
                self.assertEqual(error.exception.code, code)
                self.assertEqual(before, self.fixture.snapshot())
                transport.fetch.assert_not_called()
        self.assertFalse(self.state.exists())
        self.process.assert_not_called()


class RuntimeIsolationTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.base = Path(self.temporary.name)
        self.directory = self.base / "isolated-python"
        self.definition = copy.deepcopy(DEFINITIONS["python"]["plot"])
        self.command = start_patch(self, mock.patch.object(bootstrap, "run", side_effect=AssertionError("unmocked runtime command")))
        self.builder = start_patch(self, mock.patch.object(bootstrap.venv, "EnvBuilder"))

    def fake_probe(self, *, prefix=None, available=True):
        return {"executable": str(self.directory / "bin/python"), "prefix": str(prefix or self.directory),
                "version": "3.11.0", "modules": {"numpy": available}, "distributions": {"numpy": "1.26.4"}}

    def existing_venv(self):
        self.directory.mkdir()
        (self.directory / "pyvenv.cfg").write_text("home = fixture\n")

    def test_python_creation_and_pip_are_confined_to_selected_venv(self):
        def create(path):
            path.mkdir()
            (path / "pyvenv.cfg").write_text("home = fixture\n")
        self.builder.return_value.create.side_effect = create
        self.command.side_effect = None
        with mock.patch.object(bootstrap, "python_probe", side_effect=[self.fake_probe(available=False), self.fake_probe()]):
            result = bootstrap.prepare_python(self.directory, "plot", self.definition)
        self.builder.assert_called_once_with(with_pip=True)
        self.builder.return_value.create.assert_called_once_with(self.directory)
        args = self.command.call_args.args[0]
        executable = self.directory / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        self.assertEqual(args[:5], [str(executable), "-I", "-m", "pip", "install"])
        self.assertIn("--only-binary=:all:", args)
        self.assertEqual(args[-1], "numpy>=1.24")
        self.assertNotEqual(args[0], sys.executable)
        self.assertEqual(result["state"], "prepared")
        self.assertFalse(result["actual_drawing_executed"])
        self.assertTrue((self.directory / "figure-router-runtime.json").is_file())

    def test_non_venv_destination_conflict_preserves_existing_content(self):
        self.directory.mkdir()
        sentinel = self.directory / "important.txt"
        sentinel.write_text("keep")
        with mock.patch.object(bootstrap, "python_probe") as probe, self.assertRaises(bundle.BundleError) as error:
            bootstrap.prepare_python(self.directory, "plot", self.definition)
        self.assertEqual(error.exception.code, "runtime_destination_conflict")
        self.assertEqual(sentinel.read_text(), "keep")
        self.builder.assert_not_called()
        probe.assert_not_called()
        self.command.assert_not_called()

    def test_python_prefix_mismatch_refuses_global_install(self):
        self.existing_venv()
        with mock.patch.object(bootstrap, "python_probe", return_value=self.fake_probe(prefix=self.base / "global-prefix")), self.assertRaises(bundle.BundleError) as error:
            bootstrap.prepare_python(self.directory, "plot", self.definition)
        self.assertEqual(error.exception.code, "unsafe_runtime_path")
        self.command.assert_not_called()
        self.assertFalse((self.directory / "figure-router-runtime.json").exists())

    def test_python_runtime_rejects_directory_or_parent_symlinks(self):
        real = self.base / "real"
        real.mkdir()
        alias = self.base / "alias"
        alias.symlink_to(real, target_is_directory=True)
        for destination in (alias, alias / "new-venv"):
            with self.subTest(destination=destination), mock.patch.object(bootstrap, "python_probe") as probe, self.assertRaises(bundle.BundleError) as error:
                bootstrap.prepare_python(destination, "plot", self.definition)
            self.assertEqual(error.exception.code, "unsafe_runtime_path")
            probe.assert_not_called()
        self.assertEqual(list(real.iterdir()), [])
        self.builder.assert_not_called()
        self.command.assert_not_called()

    def test_matching_runtime_receipt_skips_pip_and_preserves_receipt_mtime(self):
        self.existing_venv()
        probe = self.fake_probe()
        key = hashlib.sha256(json.dumps(self.definition, sort_keys=True).encode()).hexdigest()
        receipt = self.directory / "figure-router-runtime.json"
        receipt.write_text(json.dumps({"profile_sha256": key, "distributions": probe["distributions"]}))
        before = receipt.read_bytes(), receipt.stat().st_mtime_ns
        with mock.patch.object(bootstrap, "python_probe", return_value=probe):
            result = bootstrap.prepare_python(self.directory, "plot", self.definition)
        self.assertEqual(result["state"], "already_satisfied")
        self.assertEqual(before, (receipt.read_bytes(), receipt.stat().st_mtime_ns))
        self.command.assert_not_called()

    def test_unsatisfied_python_after_install_does_not_write_success_receipt(self):
        self.existing_venv()
        self.command.side_effect = None
        with mock.patch.object(bootstrap, "python_probe", return_value=self.fake_probe(available=False)), self.assertRaises(bundle.BundleError) as error:
            bootstrap.prepare_python(self.directory, "plot", self.definition)
        self.assertEqual(error.exception.code, "runtime_incomplete")
        self.assertFalse((self.directory / "figure-router-runtime.json").exists())

    def test_r_install_uses_selected_library_and_no_global_install_command(self):
        local = self.base / "R-library"
        self.command.side_effect = None
        with mock.patch.object(bootstrap.shutil, "which", return_value="/fixture/Rscript"), mock.patch.object(bootstrap, "r_probe", side_effect=[{"all_packages_present": False}, {"all_packages_present": True, "packages": {"ggplot2": "3.5.0"}}]):
            result = bootstrap.prepare_r(local, "plot", DEFINITIONS["r"]["plot"])
        args, kwargs = self.command.call_args
        self.assertEqual(args[0][:3], ["/fixture/Rscript", "--vanilla", "-e"])
        self.assertIn("lib=local", args[0][3])
        self.assertEqual(kwargs["env"]["FIGURE_ROUTER_R_LIBRARY"], str(local))
        self.assertEqual(kwargs["env"]["FIGURE_ROUTER_R_PACKAGES"], "ggplot2")
        self.assertEqual(result["library"], str(local))
        self.assertFalse(result["actual_drawing_executed"])

    def test_missing_r_and_symlinked_r_library_do_not_launch_commands(self):
        with mock.patch.object(bootstrap.shutil, "which", return_value=None), self.assertRaises(bundle.BundleError) as error:
            bootstrap.prepare_r(self.base / "R-library", "plot", DEFINITIONS["r"]["plot"])
        self.assertEqual(error.exception.code, "missing_Rscript")
        real = self.base / "real"
        real.mkdir()
        alias = self.base / "alias"
        alias.symlink_to(real, target_is_directory=True)
        with mock.patch.object(bootstrap.shutil, "which", return_value="/fixture/Rscript"), mock.patch.object(bootstrap, "r_probe") as probe, self.assertRaises(bundle.BundleError) as error:
            bootstrap.prepare_r(alias / "library", "plot", DEFINITIONS["r"]["plot"])
        self.assertEqual(error.exception.code, "unsafe_runtime_path")
        probe.assert_not_called()
        self.command.assert_not_called()

    def test_incomplete_r_post_install_probe_cannot_report_prepared(self):
        self.command.side_effect = None
        incomplete = {"all_packages_present": False, "packages": {"ggplot2": "missing"}}
        with mock.patch.object(bootstrap.shutil, "which", return_value="/fixture/Rscript"), mock.patch.object(bootstrap, "r_probe", return_value=incomplete), self.assertRaises(bundle.BundleError) as error:
            bootstrap.prepare_r(self.base / "R-library", "plot", DEFINITIONS["r"]["plot"])
        self.assertEqual(error.exception.code, "runtime_incomplete")

    def test_profiles_reject_commands_urls_and_invalid_r_names(self):
        path = self.base / "profiles.json"
        for language, key, value in (("python", "requirements", ["https://example.test/evil.whl"]),
                                     ("python", "requirements", ["numpy; touch owned"]),
                                     ("r", "packages", ["ggplot2);system('bad')"])):
            with self.subTest(language=language, value=value):
                definition = copy.deepcopy(DEFINITIONS)
                definition[language]["plot"][key] = value
                path.write_text(json.dumps(definition))
                with self.assertRaises(bundle.BundleError) as error:
                    bootstrap.profiles(path)
                self.assertEqual(error.exception.code, "invalid_runtime_profile")
        self.command.assert_not_called()

    def test_runtime_command_failure_and_timeout_are_structured(self):
        # Exercise only the local runner wrapper, with subprocess itself mocked.
        with mock.patch.object(bootstrap.subprocess, "run", return_value=mock.Mock(returncode=1)):
            with self.assertRaises(bundle.BundleError) as error:
                # The setUp patch replaces run; call its original implementation.
                RUNNER(["fixture-python", "-m", "pip"], timeout=1)
        self.assertEqual(error.exception.code, "runtime_command_failed")
        with mock.patch.object(bootstrap.subprocess, "run", side_effect=subprocess.TimeoutExpired("fixture", 1)), self.assertRaises(bundle.BundleError) as error:
            RUNNER(["fixture-python"], timeout=1)
        self.assertEqual(error.exception.code, "runtime_command_failed")

if __name__ == "__main__":
    unittest.main()
