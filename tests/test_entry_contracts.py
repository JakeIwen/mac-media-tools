from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
STABLE_ENTRIES = (
    "performance_audio.py",
    "convert_video.py",
    "conversion_editor.py",
    "bpm_over_time.py",
    "rhythm_practice.py",
    "interval_analysis.py",
    "temp_card_printer.py",
    "build_performance_audio_app.py",
)
BUILD_ONLY_MODULES = {"build_performance_audio_app", "setup_bpm_analysis"}


class EntryContractTests(unittest.TestCase):
    def test_contract_table_covers_every_stable_entry_and_real_owner(self):
        text = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
        table = text.split("## Contracts", 1)[1].strip().split("\n\n", 1)[0]
        rows = {}
        for line in table.splitlines():
            cells = [cell.strip().strip("`") for cell in line.strip().strip("|").split("|")]
            if len(cells) == 3 and cells[0] not in {"Path", "---"}:
                rows[cells[0]] = (cells[1], cells[2])
        expected = {f"scripts/{name}" for name in STABLE_ENTRIES}
        self.assertEqual(set(rows), expected)
        for contract, (caller, owners) in rows.items():
            self.assertTrue(caller, contract)
            self.assertTrue((ROOT / contract).is_file(), contract)
            owner_patterns = [item.strip().strip("`") for item in owners.split(",")]
            for pattern in owner_patterns:
                matches = list(ROOT.glob(pattern))
                self.assertTrue(matches, f"{contract}: {pattern}")

    def test_built_bundle_imports_every_module_from_its_own_resources(self):
        # The builder copies an explicit allowlist, and several imports are lazy:
        # an omitted module would otherwise fail only when its feature is used.
        expected = {path.stem for path in SCRIPTS.glob("*.py")} - BUILD_ONLY_MODULES
        with tempfile.TemporaryDirectory() as directory:
            app = Path(directory) / "Performance Audio.test.app"
            built = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "build_performance_audio_app.py"), "--output", str(app)],
                capture_output=True, text=True)
            self.assertEqual(built.returncode, 0, built.stdout + built.stderr)
            resources = app / "Contents/Resources"
            self.assertEqual({path.stem for path in resources.glob("*.py")}, expected)
            imported = subprocess.run(
                [sys.executable, "-I", "-B", "-c",
                 "import importlib, sys; sys.path.insert(0, sys.argv[1]); "
                 "[importlib.import_module(name) for name in sys.argv[2:]]",
                 str(resources), *sorted(expected)],
                cwd=directory, capture_output=True, text=True)
            self.assertEqual(imported.returncode, 0, imported.stderr)


if __name__ == "__main__":
    unittest.main()
