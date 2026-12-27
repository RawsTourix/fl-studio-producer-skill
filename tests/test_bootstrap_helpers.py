"""Deterministic tests for the bootstrap helpers; no Windows/FL/plugin dependency."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


preflight = load("preflight")
checker = load("check_run_report")


def report():
    return json.loads((ROOT / "templates/run-report.json").read_text(encoding="utf-8"))


def pass_gate(value, key):
    value["gates"][key] = {"status": "pass", "evidence": ["test fixture evidence"], "reason": ""}


def base_report():
    value = report()
    value.update(run_id="test-run", repository_revision="fixture", workstation="fixture")
    value["model"] = {"name": "GPT-6.3 Astra", "codex_version": "fixture", "astra_selected": True}
    return value


class PreflightTests(unittest.TestCase):
    def test_bounded_candidates(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "Serum_x64.dll").touch()
            (root / "Serum.vst3").mkdir()
            (root / "Other.dll").touch()
            (root / "FabFilter").mkdir()
            (root / "FabFilter" / "Pro-Q.vst3").touch()
            (root / "Vendor" / "nested").mkdir(parents=True)
            (root / "Vendor" / "nested" / "Serum.dll").touch()  # deeper than supported
            found = preflight.plugin_candidates([root, root])
            self.assertEqual({Path(x["path"]).name for x in found}, {"Serum_x64.dll", "Serum.vst3", "Pro-Q.vst3"})

    def test_fl_candidate_filter(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            folder = root / "Image-Line" / "FL Studio 2025"
            folder.mkdir(parents=True)
            (folder / "FL64.exe").touch()
            other = root / "Image-Line" / "Other"
            other.mkdir()
            (other / "FL.exe").touch()
            self.assertEqual(preflight.fl_candidates([root]), [str(folder / "FL64.exe")])

    def test_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = Path(tmp) / "inventory.json"
            cmd = [sys.executable, str(ROOT / "scripts/preflight.py"), "--out", str(file)]
            first = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            self.assertEqual(first.returncode, 0, first.stderr)
            initial = file.read_bytes()
            data = json.loads(initial)
            self.assertEqual(data["kind"], "private_read_only_candidate_inventory")
            second = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
            self.assertNotEqual(second.returncode, 0)
            self.assertEqual(file.read_bytes(), initial)


class ReportTests(unittest.TestCase):
    def test_empty_template_valid_not_ready(self):
        errors, readiness = checker.validate(report())
        self.assertFalse(errors)
        self.assertFalse(readiness["daw_ready"])
        self.assertFalse(readiness["native_audio_feedback_ready"])

    def test_daw_can_be_ready_without_audio(self):
        value = base_report()
        for key in checker.DAW_REQUIRED | {"A0", "C3"}:
            pass_gate(value, key)
        errors, readiness = checker.validate(value)
        self.assertFalse(errors)
        self.assertTrue(readiness["serum1_ready"])
        self.assertTrue(readiness["codex_daw_ready"])
        self.assertFalse(readiness["complete_bootstrap_ready"])

    def test_a2_requires_actual_trials(self):
        value = base_report()
        pass_gate(value, "A0")
        pass_gate(value, "A2")
        value["audio"]["protocol_probe"] = "pass"
        errors, _ = checker.validate(value)
        self.assertTrue(any("A2:" in error for error in errors))

    def test_successful_blind_audio_evidence(self):
        value = base_report()
        for key in ("A0", "A1", "A2"):
            pass_gate(value, key)
        value["audio"].update(protocol_probe="pass", attachment_transport="native_user_attachment",
                              mcp_return_transport="native_mcp_audio")
        for i, event in enumerate((["low", "low", "high"], ["high", "high", "low"], ["high", "low", "low", "high"])):
            value["audio"]["mcp_trials"].append({"id": str(i), "answer": event, "expected": event,
                                                 "truth_revealed_after_answer": True})
        errors, readiness = checker.validate(value)
        self.assertFalse(errors)
        self.assertTrue(readiness["astra_native_audio_feedback_ready"])
        corrupted = copy.deepcopy(value)
        corrupted["audio"]["mcp_trials"][1]["truth_revealed_after_answer"] = False
        self.assertTrue(checker.validate(corrupted)[0])
        corrupted = copy.deepcopy(value)
        corrupted["audio"]["mcp_trials"][1]["answer"] = ["low"]
        self.assertTrue(checker.validate(corrupted)[0])

    def test_gate_dependency_and_evidence(self):
        value = base_report()
        pass_gate(value, "B2")
        self.assertTrue(any("B1" in e for e in checker.validate(value)[0]))
        pass_gate(value, "B1")
        value["gates"]["B2"]["evidence"] = []
        self.assertTrue(any("evidence" in e for e in checker.validate(value)[0]))

    def test_skipped_reason_required(self):
        value = report()
        value["gates"]["C4"]["status"] = "skipped"
        self.assertTrue(checker.validate(value)[0])


if __name__ == "__main__":
    unittest.main()
