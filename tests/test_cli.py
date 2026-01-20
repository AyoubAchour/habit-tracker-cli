# pyright: reportMissingImports=false, reportUnknownMemberType=false, reportUnknownVariableType=false, reportUnknownArgumentType=false

import tempfile
import unittest
from pathlib import Path
import sys

from typer.testing import CliRunner

SRC_PATH = Path(__file__).resolve().parents[1] / "src"
if str(SRC_PATH) not in sys.path:
    sys.path.insert(0, str(SRC_PATH))

from habit_tracker import cli, interactive  # noqa: E402


class CliTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "cli.db"
        self.runner = CliRunner()

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    def test_help_output(self) -> None:
        result = self.runner.invoke(cli.app, ["--help"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Track habits from the terminal", result.output)

    def test_add_log_list_stats_export(self) -> None:
        result = self.runner.invoke(cli.app, ["--db", str(self.db_path), "add", "Stretch"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Added habit", result.output)

        result = self.runner.invoke(
            cli.app,
            ["--db", str(self.db_path), "log", "Stretch", "--date", "2026-01-20"]
        )
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Logged", result.output)

        result = self.runner.invoke(cli.app, ["--db", str(self.db_path), "list"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Stretch", result.output)

        result = self.runner.invoke(cli.app, ["--db", str(self.db_path), "stats"])
        self.assertEqual(result.exit_code, 0)
        self.assertIn("Total habits", result.output)

        export_path = Path(self.temp_dir.name) / "out.csv"
        result = self.runner.invoke(
            cli.app, ["--db", str(self.db_path), "export", str(export_path)]
        )
        self.assertEqual(result.exit_code, 0)
        self.assertTrue(export_path.exists())

    def test_interactive_scripted_input(self) -> None:
        export_path = str(Path(self.temp_dir.name) / "out.csv")
        lines = [
            "add Stretch",
            "log Stretch --date 2026-01-20",
            "list",
            "stats",
            f"export \"{export_path}\"",
            "exit",
        ]
        interactive.run_interactive(str(self.db_path), input_lines=lines)


if __name__ == "__main__":
    unittest.main()
