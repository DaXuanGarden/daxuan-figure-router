"""Offline regression tests for environment isolation and setup recovery."""

from __future__ import annotations

import copy
import hashlib
import importlib
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest import mock


HERE = Path(__file__).resolve().parent
with mock.patch.object(sys, "path", [str(HERE.parent / "scripts"), str(HERE), *sys.path]):
    bootstrap = importlib.import_module("bootstrap")
    fixtures = importlib.import_module("test_skill_bundle")

bundle = bootstrap.bundle
DEFINITIONS = {
    "schema_version": 1,
    "python": {"plot": {"requirements": ["numpy>=1.24"], "modules": ["numpy"]}},
    "r": {"plot": {"packages": ["ggplot2"]}},
}


def start_patch(case, patcher):
    result = patcher.start()
    case.addCleanup(patcher.stop)
    return result


class BootstrapRecoveryTests(unittest.TestCase):
    def setUp(self):
        self.fixture = fixtures.SkillBundleTests("runTest")
        self.fixture.setUp()
        self.addCleanup(self.fixture.doCleanups)
        self.fixture.public()
        self.fixture.write_manifest({"all_public": {"description": "fixture", "skills": ["alpha"]}})
        self.base = self.fixture.base
        self.state = self.base / "host-state"
        self.catalog = self.base / "catalog.json"
        self.catalog.write_text('{"entries": []}')
        self.network = start_patch(self, mock.patch("urllib.request.OpenerDirector.open", side_effect=AssertionError("network forbidden")))
        self.subprocess = start_patch(self, mock.patch.object(bootstrap.subprocess, "run", side_effect=AssertionError("subprocess forbidden")))
        self.builder = start_patch(self, mock.patch.object(bootstrap.venv, "EnvBuilder", side_effect=AssertionError("real venv creation forbidden")))
        start_patch(self, mock.patch.object(bootstrap.shutil, "which", return_value=None))

    def execute(self, command="install", **overrides):
        options = dict(manifest=self.fixture.manifest, catalog=self.catalog,
                       target=self.fixture.target, roots=[self.fixture.scan], state_dir=self.state,
                       transport=fixtures.FixtureTransport(self.fixture.files),
                       runtime_definitions=copy.deepcopy(DEFINITIONS))
        options.update(overrides)
        return bootstrap.execute(command, **options)

    def snapshot(self):
        return {str(p.relative_to(self.base)): (p.read_bytes(), p.stat().st_mtime_ns)
                for p in self.base.rglob("*") if p.is_file()}

    def probe(self, distributions=None):
        directory = self.state / "python"
        executable = directory / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        return {"executable": str(executable), "prefix": str(directory), "version": "3.11.0",
                "modules": {"numpy": True}, "distributions": distributions or {"numpy": "1.26.4"}}

    def receipt(self, kind="python"):
        directory = self.state / ("python" if kind == "python" else "R-library")
        directory.mkdir(parents=True, exist_ok=True)
        if kind == "python":
            (directory / "pyvenv.cfg").write_text("home = fixture\n")
            value = {"profile": "plot", "profile_sha256": hashlib.sha256(json.dumps(DEFINITIONS["python"]["plot"], sort_keys=True).encode()).hexdigest(),
                     "distributions": self.probe()["distributions"], "modules": {"numpy": True},
                     "executable": "/untrusted/receipt/must-not-select-this-python"}
        else:
            value = {"profile": "plot", "library": str(directory), "packages": {"ggplot2": "3.5.0"}, "all_packages_present": True}
        value.update(state="prepared", actual_drawing_executed=False)
        path = directory / "figure-router-runtime.json"
        path.write_text(json.dumps(value))
        return path, value

    def test_pip_install_scrubs_destination_and_python_pollution_without_mutating_parent(self):
        directory = self.state / "python"
        directory.mkdir(parents=True)
        (directory / "pyvenv.cfg").write_text("home = fixture\n")
        pollution = {"PIP_TARGET": str(self.base / "outside"), "PIP_PREFIX": "/outside-prefix",
                     "PIP_USER": "1", "PIP_CONFIG_FILE": str(self.base / "unsafe-pip.conf"),
                     "PIP_INDEX_URL": "https://fixture.invalid/simple", "PYTHONPATH": "/untrusted/modules",
                     "PYTHONHOME": "/untrusted/python", "PYTHONUSERBASE": "/untrusted/userbase"}
        with mock.patch.dict(os.environ, pollution), mock.patch.object(bootstrap, "python_probe", return_value=self.probe()), mock.patch.object(bootstrap, "run", return_value="") as run:
            before = dict(os.environ)
            result = bootstrap.prepare_python(directory, "plot", DEFINITIONS["python"]["plot"])
            self.assertEqual(dict(os.environ), before)
        command = run.call_args.args[0]
        self.assertEqual(command[:5], [self.probe()["executable"], "-I", "-m", "pip", "install"])
        env = run.call_args.kwargs["env"]
        self.assertEqual({key: value for key, value in env.items() if key.startswith("PIP_")}, {"PIP_CONFIG_FILE": os.devnull})
        for key in ("PYTHONPATH", "PYTHONHOME", "PYTHONUSERBASE"):
            self.assertNotIn(key, env)
        self.assertEqual(result["state"], "prepared")
        self.assertFalse((self.base / "outside").exists())
        self.subprocess.assert_not_called()

    def test_python_probe_itself_uses_isolated_interpreter(self):
        executable = self.base / "selected-python"
        payload = self.probe()
        with mock.patch.object(bootstrap, "run", return_value=json.dumps(payload)) as run:
            self.assertEqual(bootstrap.python_probe(executable), payload)
        self.assertEqual(run.call_args.args[0][:3], [str(executable), "-I", "-c"])
        self.assertEqual(run.call_args.kwargs["timeout"], 30)

    def test_status_reads_python_receipt_and_probes_controlled_path_without_writes(self):
        _, old = self.receipt()
        before = self.snapshot()
        with mock.patch.object(bootstrap, "python_probe", return_value=self.probe()) as probe, mock.patch.object(bootstrap, "prepare_python") as prepare:
            result = self.execute("status")
        self.assertEqual(result["runtime"]["python"]["state"], "available")
        self.assertEqual(result["runtime"]["python"]["profile"], old["profile"])
        probe.assert_called_once_with(Path(self.probe()["executable"]))
        prepare.assert_not_called()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse((self.state / "setup-report.json").exists())
        self.assertFalse(self.fixture.target.exists())
        self.network.assert_not_called()
        self.subprocess.assert_not_called()

    def test_file_only_install_keeps_prior_python_and_r_receipts_and_state(self):
        python_receipt, _ = self.receipt()
        r_receipt, _ = self.receipt("r")
        before = {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in (python_receipt, r_receipt)}
        r_current = {"state": "present", "packages": {"ggplot2": "3.5.0"}, "all_packages_present": True}
        with mock.patch.object(bootstrap, "python_probe", return_value=self.probe()), mock.patch.object(bootstrap, "r_probe", return_value=r_current) as r_probe, mock.patch.object(bootstrap, "prepare_python") as python, mock.patch.object(bootstrap, "prepare_r") as r:
            first = self.execute()
            second = self.execute()
        for result in (first, second):
            self.assertEqual(result["runtime"]["python"]["state"], "available")
            self.assertEqual(result["runtime"]["r"]["state"], "available")
            self.assertFalse(result["drawing_execution_verified"])
        self.assertEqual(second["skill_files"]["summary"], {"present": 1})
        self.assertEqual(json.loads((self.state / "setup-report.json").read_text())["runtime"], second["runtime"])
        self.assertEqual(before, {p: (p.read_bytes(), p.stat().st_mtime_ns) for p in before})
        python.assert_not_called()
        r.assert_not_called()
        self.assertEqual(r_probe.call_count, 2)
        self.subprocess.assert_not_called()

    def test_changed_distribution_does_not_inherit_available_status(self):
        self.receipt()
        before = self.snapshot()
        with mock.patch.object(bootstrap, "python_probe", return_value=self.probe({"numpy": "2.0.0"})), mock.patch.object(bootstrap, "prepare_python") as prepare:
            result = self.execute("status")
        self.assertEqual(result["runtime"]["python"]["state"], "existing_environment_changed")
        self.assertEqual(result["runtime"]["python"]["current_probe"]["distributions"], {"numpy": "2.0.0"})
        self.assertEqual(self.snapshot(), before)
        prepare.assert_not_called()

    def test_invalid_or_symlinked_runtime_receipt_is_not_executed(self):
        receipt, _ = self.receipt()
        receipt.write_text("{broken JSON")
        with mock.patch.object(bootstrap, "python_probe") as probe:
            result = self.execute("status")
        self.assertEqual(result["runtime"]["python"]["state"], "existing_environment_unverified")
        probe.assert_not_called()
        external = self.base / "external-receipt.json"
        external.write_text('{"profile": "plot"}')
        receipt.unlink()
        receipt.symlink_to(external)
        with mock.patch.object(bootstrap, "python_probe") as probe:
            result = self.execute("status")
        self.assertEqual(result["runtime"]["python"]["state"], "existing_environment_unverified")
        probe.assert_not_called()
        self.subprocess.assert_not_called()

    def test_ensurepip_failure_records_blocked_and_preserves_installed_skill_result(self):
        with mock.patch.object(bootstrap.venv, "EnvBuilder") as builder:
            builder.return_value.create.side_effect = subprocess.CalledProcessError(1, ["fixture-python", "-m", "ensurepip"])
            result = self.execute(python_profile="plot")
        self.assertFalse(result["ok"])
        self.assertEqual(result["runtime"]["python"]["state"], "blocked_environment")
        self.assertEqual(result["runtime"]["python"]["reason"], "runtime_creation_failed")
        self.assertEqual(result["skill_files"]["summary"], {"installed": 1})
        self.assertEqual((self.fixture.target / "alpha/SKILL.md").read_bytes(), self.fixture.files["skills/alpha/SKILL.md"])
        saved = json.loads((self.state / "setup-report.json").read_text())
        self.assertFalse(saved["ok"])
        self.assertEqual(saved["skill_files"]["summary"], {"installed": 1})
        self.assertEqual(saved["runtime"]["python"]["reason"], "runtime_creation_failed")
        self.subprocess.assert_not_called()

    def test_runtime_budget_and_wheelhouse_are_forwarded_to_selected_preparers(self):
        wheels = self.base / "wheels"
        wheels.mkdir()
        with mock.patch.object(bootstrap, "prepare_python", return_value={"state": "prepared"}) as python, mock.patch.object(bootstrap, "prepare_r", return_value={"state": "prepared", "profile": "plot"}) as r:
            result = self.execute(python_profile="plot", r_profile="plot", runtime_timeout=900, wheelhouse=wheels)
        python.assert_called_once_with(self.state / "python", "plot", DEFINITIONS["python"]["plot"], timeout=900, wheelhouse=wheels)
        r.assert_called_once_with(self.state / "R-library", "plot", DEFINITIONS["r"]["plot"], timeout=900)
        self.assertEqual(result["runtime_plan"]["timeout_override"], 900)
        self.assertEqual(result["runtime_plan"]["wheelhouse"], str(wheels))
        self.assertEqual(result["runtime_plan"]["python_install_mode"], "offline_wheels_only")

    def test_offline_python_command_disables_indexes_and_source_builds(self):
        directory = self.state / "python"
        directory.mkdir(parents=True)
        (directory / "pyvenv.cfg").write_text("home = fixture\n")
        wheels = self.base / "wheels"
        wheels.mkdir()
        with mock.patch.object(bootstrap, "python_probe", return_value=self.probe()), mock.patch.object(bootstrap, "run", return_value="") as run:
            bootstrap.prepare_python(directory, "plot", DEFINITIONS["python"]["plot"], timeout=900, wheelhouse=wheels)
        command = run.call_args.args[0]
        self.assertIn("--no-index", command)
        self.assertIn("--only-binary=:all:", command)
        self.assertEqual(command[command.index("--find-links") + 1], str(wheels))
        self.assertEqual(run.call_args.kwargs["timeout"], 900)
        self.assertEqual(run.call_args.kwargs["env"]["PIP_CONFIG_FILE"], os.devnull)
        self.network.assert_not_called()

    def test_valid_plan_budget_and_wheel_directory_do_not_prepare_or_write(self):
        wheels = self.base / "wheels"
        wheels.mkdir()
        before = self.snapshot()
        with mock.patch.object(bootstrap, "prepare_python") as prepare:
            for budget in (30, 900, 3600):
                with self.subTest(budget=budget):
                    result = self.execute("plan", python_profile="plot", runtime_timeout=budget, wheelhouse=wheels)
                    self.assertTrue(result["read_only"])
                    self.assertEqual(result["runtime_plan"]["timeout_override"], budget)
            prepare.assert_not_called()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.state.exists())
        self.network.assert_not_called()

    def test_invalid_budgets_fail_before_any_source_install_or_writes(self):
        before = self.snapshot()
        with mock.patch.object(bootstrap.bundle, "execute") as install:
            for budget in (True, False, 0, 29, 3601, -1, 120.5, "900"):
                with self.subTest(budget=budget), self.assertRaises(bundle.BundleError) as error:
                    self.execute(python_profile="plot", runtime_timeout=budget)
                self.assertEqual(error.exception.code, "invalid_runtime_budget")
            install.assert_not_called()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.state.exists())
        self.network.assert_not_called()

    def test_invalid_wheelhouse_fails_before_downloads_or_runtime_creation(self):
        wheel_file = self.base / "file.whl"
        wheel_file.write_bytes(b"not an installed package")
        wheels = self.base / "wheels"
        wheels.mkdir()
        alias = self.base / "wheel-alias"
        alias.symlink_to(wheels, target_is_directory=True)
        before = self.snapshot()
        cases = [(self.base / "missing", "plot"), (wheel_file, "plot"), (alias, "plot"), (wheels, None)]
        with mock.patch.object(bootstrap.bundle, "execute") as install:
            for path, profile in cases:
                with self.subTest(path=path, profile=profile), self.assertRaises(bundle.BundleError) as error:
                    self.execute(python_profile=profile, wheelhouse=path)
                self.assertEqual(error.exception.code, "invalid_wheelhouse")
            install.assert_not_called()
        self.assertEqual(self.snapshot(), before)
        self.assertFalse(self.state.exists())
        self.builder.assert_not_called()
        self.network.assert_not_called()

    def test_non_plotting_and_explicitly_excluded_skills_stay_out_of_review_queue(self):
        names = ("abstract-editor", "new-plot", "excluded-plot")
        for name in names:
            path = self.fixture.scan / name / "SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_bytes(fixtures.source_text(name))
        excluded = hashlib.sha256(fixtures.source_text("excluded-plot")).hexdigest()
        scope = {"schema_version": 1, "decisions": [{"skill_sha256": excluded, "decision": "excluded", "reason": "not an independent plotting entry"}]}
        before = self.snapshot()
        with mock.patch.object(bootstrap.skill_inventory, "load_scope", return_value=scope):
            result = bootstrap.capabilities([self.fixture.scan], {"entries": []})
        self.assertEqual(result["installed_unique_contents"], 3)
        self.assertEqual(result["source_review_required"], 1)
        self.assertEqual([row["name"] for row in result["review_queue"]], ["new-plot"])
        self.assertEqual(self.snapshot(), before)
        self.subprocess.assert_not_called()


if __name__ == "__main__":
    unittest.main()
