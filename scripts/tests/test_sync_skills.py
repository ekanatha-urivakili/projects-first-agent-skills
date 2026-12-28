import pathlib
import sys
import tempfile
import unittest

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import sync_skills


class SyncSkillsTests(unittest.TestCase):
    def test_repo_canonical_skills_have_valid_frontmatter(self):
        self.assertEqual(sync_skills.validate_skills(sync_skills.SOURCE), [])

    def test_validate_skills_catches_bad_frontmatter(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = pathlib.Path(tmp)
            (src / "missing-file").mkdir()
            (src / "bad-name").mkdir()
            (src / "bad-name" / "SKILL.md").write_text(
                "---\nname: wrong-name\ndescription: Some desc\n---\n# Body\n",
                encoding="utf-8",
            )
            (src / "no-desc").mkdir()
            (src / "no-desc" / "SKILL.md").write_text(
                "---\nname: no-desc\ndescription:\n---\n# Body\n",
                encoding="utf-8",
            )
            errors = sync_skills.validate_skills(src)
            joined = "\n".join(errors)
            self.assertIn("missing-file: missing SKILL.md", joined)
            self.assertIn("does not match directory 'bad-name'", joined)
            self.assertIn("no-desc/SKILL.md: missing description", joined)

    def test_sync_and_check_ignore_ds_store_and_detect_drift(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            src = root / "src"
            dst = root / "dst"
            skill_dir = src / "demo-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: demo-skill\ndescription: Demo skill.\n---\n# Demo\n",
                encoding="utf-8",
            )
            (skill_dir / ".DS_Store").write_bytes(b"junk")

            self.assertEqual(sync_skills.main([], source=src, target=dst), 0)
            self.assertFalse((dst / "demo-skill" / ".DS_Store").exists())
            self.assertEqual(sync_skills.main(["--check"], source=src, target=dst), 0)

            # Mutate target and verify --check detects drift
            (dst / "demo-skill" / "SKILL.md").write_text("drifted\n", encoding="utf-8")
            self.assertEqual(sync_skills.main(["--check"], source=src, target=dst), 1)


if __name__ == "__main__":
    unittest.main()
