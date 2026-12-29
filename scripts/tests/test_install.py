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

    def _run(self, target, *extra):
        out = io.StringIO()
        with mock.patch("sys.stdout", out), mock.patch("sys.stderr", out):
            rc = installer.main(["--target", str(target), *extra])
        return rc, out.getvalue()

    def test_local_edits_stop_the_upgrade_before_anything_is_written(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            self.assertEqual(self._run(target)[0], 0)
            workflow = target / installer.WORKFLOW_FILE
            workflow.write_text(workflow.read_text(encoding="utf-8") + "# ours\n", encoding="utf-8")
            deleted = target / "policies/owasp.md"
            deleted.unlink()
            for extra in ((), ("--dry-run",)):
                rc, out = self._run(target, *extra)
                self.assertEqual(rc, 1)
                self.assertIn(f"CONFLICT {installer.WORKFLOW_FILE}", out)
                self.assertFalse(deleted.exists())

            rc, out = self._run(target, "--keep-local")
            self.assertEqual(rc, 0)
            self.assertTrue(deleted.exists())
            self.assertIn("# ours", workflow.read_text(encoding="utf-8"))
            # Still known to be a local edit next time.
            self.assertEqual(self._run(target)[0], 1)

            self.assertEqual(self._run(target, "--overwrite-local")[0], 0)
            self.assertNotIn("# ours", workflow.read_text(encoding="utf-8"))
            self.assertEqual(self._run(target)[0], 0)

    def test_edits_inside_the_kits_block_are_local_edits_too(self):
        # CLAUDE.md only imports AGENTS.md, so an upgrade never rewrites it.
        for name in ("AGENTS.md", ".github/copilot-instructions.md"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as tmp:
                target = pathlib.Path(tmp)
                rules = target / name
                rules.parent.mkdir(exist_ok=True)
                rules.write_text("# Our rules\n", encoding="utf-8")
                self.assertEqual(self._run(target)[0], 0)
                original = rules.read_text(encoding="utf-8")
                edited = original.replace(
                    installer.END_MARKER, "Never touch production.\n" + installer.END_MARKER)
                rules.write_text(edited, encoding="utf-8")

                rc, out = self._run(target)
                self.assertEqual(rc, 1)
                self.assertIn(f"CONFLICT {name}", out)
                self.assertEqual(rules.read_text(encoding="utf-8"), edited)

                rc, out = self._run(target, "--keep-local")
                self.assertEqual(rc, 0)
                self.assertIn(f"KEEP {name}", out)
                self.assertEqual(rules.read_text(encoding="utf-8"), edited)
                self.assertEqual(self._run(target)[0], 1)  # still a local edit next time

                self.assertEqual(self._run(target, "--overwrite-local")[0], 0)
                text = rules.read_text(encoding="utf-8")
                self.assertNotIn("Never touch production.", text)
                self.assertIn("# Our rules", text)
                self.assertEqual(self._run(target)[0], 0)

    def test_untouched_old_block_is_upgraded_and_outside_edits_are_kept(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            rules = target / "AGENTS.md"
            rules.write_text("# Our rules\n", encoding="utf-8")
            self._run(target)
            old = f"{installer.START_MARKER}\nold kit rules\n{installer.END_MARKER}"
            rules.write_text(f"# Our rules\n\n{old}\n\nOurs too.\n", encoding="utf-8")
            manifest = target / installer.MANIFEST
            data = json.loads(manifest.read_text(encoding="utf-8"))
            data["files"]["AGENTS.md"] = installer.digest(old.encode())
            manifest.write_text(json.dumps(data), encoding="utf-8")
            rc, out = self._run(target)
            self.assertEqual(rc, 0, out)
            text = rules.read_text(encoding="utf-8")
            self.assertNotIn("old kit rules", text)
            self.assertIn("Ours too.", text)
            self.assertEqual(self._run(target)[0], 0)

    def test_untouched_old_kit_files_are_upgraded(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            self._run(target)
            old = target / "policies/owasp.md"
            old.write_bytes(b"old kit text\n")
            manifest = target / installer.MANIFEST
            data = json.loads(manifest.read_text(encoding="utf-8"))
            data["files"]["policies/owasp.md"] = installer.digest(b"old kit text\n")
            manifest.write_text(json.dumps(data), encoding="utf-8")
            old.write_bytes(b"old kit text\r\n")  # Git on Windows may change line ends
            rc, out = self._run(target)
            self.assertEqual(rc, 0, out)
            self.assertIn("UPDATE policies/owasp.md", out)

    def test_same_named_file_that_the_kit_did_not_install_is_a_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            (target / "scripts").mkdir()
            (target / "scripts/install.py").write_text("print('mine')\n", encoding="utf-8")
            rc, out = self._run(target)
            self.assertEqual(rc, 1)
            self.assertIn("CONFLICT scripts/install.py", out)
            self.assertFalse((target / "AGENTS.md").exists())

    def test_damaged_manifest_and_conflicting_options_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            self.assertEqual(self._run(target, "--keep-local", "--overwrite-local")[0], 2)
            (target / ".agents").mkdir()
            (target / installer.MANIFEST).write_text("[]", encoding="utf-8")
            rc, out = self._run(target)
            self.assertEqual(rc, 1)
            self.assertIn("kit-manifest.json", out)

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
