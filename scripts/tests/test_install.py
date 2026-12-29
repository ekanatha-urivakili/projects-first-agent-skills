import io
import json
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import install as installer


class InstallTests(unittest.TestCase):
    def test_dry_run_makes_no_changes_to_target(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            out = io.StringIO()
            with mock.patch("sys.stdout", out):
                rc = installer.main(["--target", str(target), "--dry-run"])
            self.assertEqual(rc, 0)
            self.assertIn("[dry-run] CREATE AGENTS.md", out.getvalue())
            self.assertEqual(list(target.iterdir()), [])

    def test_install_preserves_existing_agents_md_and_claude_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            (target / "AGENTS.md").write_text("# My Repo Rules\nKeep it fast.\n", encoding="utf-8")
            (target / ".claude").mkdir()
            (target / ".claude/settings.json").write_text(
                json.dumps(
                    {
                        "customKey": True,
                        "permissions": {"deny": ["Read(./secrets.txt)"]},
                    },
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
            (target / "requirements").mkdir()
            (target / "requirements/01-discovery.md").write_text("# Existing\n", encoding="utf-8")

            actions = installer.install(target)
            self.assertIn("MERGE AGENTS.md", actions)
            self.assertIn("MERGE .claude/settings.json", actions)
            self.assertIn("CREATE requirements/open-questions.md", actions)
            self.assertTrue((target / "requirements/open-questions.md").exists())

            agents_text = (target / "AGENTS.md").read_text(encoding="utf-8")
            self.assertTrue(agents_text.startswith("# My Repo Rules\nKeep it fast."))
            self.assertIn(installer.START_MARKER, agents_text)
            self.assertIn(installer.END_MARKER, agents_text)

            settings = json.loads((target / ".claude/settings.json").read_text(encoding="utf-8"))
            self.assertTrue(settings["customKey"])
            self.assertIn("Read(./secrets.txt)", settings["permissions"]["deny"])
            self.assertIn("Edit(/requirements/confirmation.json)", settings["permissions"]["deny"])

            # Existing user requirement file untouched
            self.assertEqual(
                (target / "requirements/01-discovery.md").read_text(encoding="utf-8"),
                "# Existing\n",
            )

            # Second run is idempotent
            actions2 = installer.install(target)
            self.assertNotIn("MERGE AGENTS.md", actions2)
            self.assertNotIn("MERGE .claude/settings.json", actions2)

    def test_invalid_claude_settings_json_fails_cleanly_without_overwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            (target / ".claude").mkdir()
            (target / ".claude/settings.json").write_text("{not valid json", encoding="utf-8")
            err = io.StringIO()
            with mock.patch("sys.stderr", err):
                rc = installer.main(["--target", str(target)])
            self.assertEqual(rc, 1)
            self.assertIn("invalid JSON", err.getvalue())
            self.assertEqual(
                (target / ".claude/settings.json").read_text(encoding="utf-8"),
                "{not valid json",
            )

    def test_refuses_installing_into_kit_repo_itself_or_subdir(self):
        for target in (installer.ROOT, installer.ROOT / "scripts"):
            with self.subTest(target=target):
                err = io.StringIO()
                with mock.patch("sys.stderr", err):
                    rc = installer.main(["--target", str(target)])
                self.assertEqual(rc, 1)
                self.assertIn("cannot be inside the kit repository", err.getvalue())


if __name__ == "__main__":
    unittest.main()
