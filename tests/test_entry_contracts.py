import ast
from pathlib import Path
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

    def test_stable_external_entries_exist_and_parse(self):
        for name in STABLE_ENTRIES:
            path = SCRIPTS / name
            self.assertTrue(path.is_file(), name)
            ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

    def test_flat_feature_cohorts_remain_available_to_the_bundle(self):
        expected = {
            "conversion_settings.py", "conversion_jobs.py", "conversion_storage.py",
            "conversion_worker.py", "conversion_reports.py", "interval_core.py",
            "interval_result.py", "interval_takes.py", "interval_sessions.py",
        }
        self.assertEqual({path.name for path in SCRIPTS.iterdir()} & expected, expected)


if __name__ == "__main__":
    unittest.main()
