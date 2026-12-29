import contextlib
import io
import pathlib
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_changes as cc
import install as installer

KIT, DESIGN, PRODUCT = "kit", "design", "product"


class ClassifyTests(unittest.TestCase):
    def test_only_the_kits_own_files_are_exempt(self):
        cases = {
            "README.md": KIT,
            ".agents/skills/req-start/SKILL.md": KIT,
            ".agents/skills/dev-e2e-playwright/example.spec.ts": KIT,
            ".agents/kit-manifest.json": KIT,
            ".claude/settings.json": KIT,
            ".github/workflows/requirements.yml": KIT,
            ".github/prompts/design.prompt.md": KIT,
            "docs/architecture.md": KIT,
            "docs/banner.png": KIT,
            "policies/owasp.md": KIT,
            "domains/trading/README.md": KIT,
            "requirements/06-prd.md": KIT,
            "delivery/stories/ABC-1.md": KIT,
            "ops/releases/1.0.md": KIT,
            "scripts/check_design.py": KIT,
            "scripts/tests/test_check_design.py": KIT,
            "design/02-architecture.md": DESIGN,
            "src/app.py": PRODUCT,
            "infra/main.tf": PRODUCT,
            "scripts/deploy_prod.sh": PRODUCT,
            "scripts/migrate.py": PRODUCT,
            "scripts/tests/test_app.py": PRODUCT,
            ".github/workflows/deploy.yml": PRODUCT,
            ".github/actions/deploy/action.yml": PRODUCT,
            ".claude/hooks/run.sh": PRODUCT,
            ".agents/skills/foo/deploy.sh": PRODUCT,
            ".claude/skills/foo/app.py": PRODUCT,
            "docs/site/server.js": PRODUCT,
            "docs/index.html": PRODUCT,
            "policies/opa/allow.rego": PRODUCT,
            "requirements/app.py": PRODUCT,
            "delivery/run.sh": PRODUCT,
            "ops/main.tf": PRODUCT,
            "design/tokens.ts": PRODUCT,
        }
        for path, expected in cases.items():
            with self.subTest(path):
                self.assertEqual(cc.classify(path), expected)

    def test_every_shipped_script_is_listed(self):
        for path in SCRIPTS_DIR.rglob("*.py"):
            name = "scripts/" + path.relative_to(SCRIPTS_DIR).as_posix()
            if name in installer.KIT_ONLY:
                continue
            with self.subTest(name):
                self.assertEqual(cc.classify(name), KIT)

    def test_kit_repository_may_add_scripts_and_workflows(self):
        for path in ("scripts/new_check.py", ".github/workflows/new.yml"):
            self.assertEqual(cc.classify(path), PRODUCT)
            self.assertEqual(cc.classify(path, kit_repository=True), KIT)
        self.assertEqual(cc.classify("src/app.py", kit_repository=True), PRODUCT)


class GateTests(unittest.TestCase):
    """Which gates run, with the gates themselves replaced."""

    def run_gates(self, paths, req=0, des=0, **options):
        out = io.StringIO()
        with mock.patch.object(cc.requirements, "main", return_value=req) as r, \
                mock.patch.object(cc.design, "main", return_value=des) as d, \
                contextlib.redirect_stdout(out):
            code = cc.gates(paths, pathlib.Path("."), **options)
        return code, r.called, d.called, out.getvalue()

    def test_kit_changes_need_no_gate(self):
        self.assertEqual(self.run_gates(["README.md"])[:3], (0, False, False))

    def test_design_changes_need_the_requirements_gate(self):
        self.assertEqual(self.run_gates(["design/01-impact.md"])[:3], (0, True, False))

    def test_product_changes_need_both_gates_even_without_a_design_folder(self):
        self.assertEqual(self.run_gates(["src/a.py"])[:3], (0, True, True))
        self.assertEqual(self.run_gates(["src/a.py"], req=1)[0], 1)
        self.assertEqual(self.run_gates(["src/a.py"], des=1)[0], 1)

    def test_exemption_skips_only_the_design_gate_and_is_reported(self):
        code, r, d, out = self.run_gates(["src/a.py"], no_design=True)
        self.assertEqual((code, r, d), (0, True, False))
        self.assertIn("no-design-needed", out)

    def test_exemption_does_not_cover_a_change_to_the_design(self):
        paths = ["src/a.py", "design/02-architecture.md"]
        self.assertTrue(self.run_gates(paths, no_design=True)[2])

    def test_code_cannot_arrive_with_its_own_confirmation(self):
        for name in ("requirements/confirmation.json", "design/confirmation.json"):
            with self.subTest(name):
                code, _, _, out = self.run_gates([name, "src/a.py"])
                self.assertEqual(code, 1)
                self.assertIn("own pull request first", out)
                self.assertEqual(self.run_gates([name])[0], 0)

    def test_changes_to_gate_files_are_pointed_out(self):
        for name in (".github/workflows/requirements.yml", "scripts/check_design.py",
                     ".claude/settings.json", "requirements/confirmation.json"):
            with self.subTest(name):
                self.assertIn(f"REVIEW {name}", self.run_gates([name])[3])

    def test_min_profile_is_passed_to_both_gates(self):
        with mock.patch.object(cc.requirements, "main", return_value=0) as r, \
                mock.patch.object(cc.design, "main", return_value=0) as d, \
                contextlib.redirect_stdout(io.StringIO()):
            cc.gates(["src/a.py"], pathlib.Path("."), min_profile="standard")
        self.assertEqual(r.call_args[0][0], ["--gate", "--min-profile", "standard"])
        self.assertEqual(d.call_args[0][0], ["--gate", "--min-profile", "standard"])


class GitTests(unittest.TestCase):
    def test_reads_every_changed_path_from_git(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)

            def git(*args):
                return subprocess.run(
                    ["git", "-c", "user.name=T", "-c", "user.email=t@example.com",
                     "-c", "commit.gpgsign=false", *args],
                    cwd=root, check=True, capture_output=True, text=True).stdout.strip()

            git("init", "-q")
            (root / "old.py").write_text("x = 1\n" * 20)
            git("add", "."), git("commit", "-qm", "one")
            base = git("rev-parse", "HEAD")
            (root / "docs").mkdir()
            git("mv", "old.py", "docs/moved.md")
            (root / "odd\nname é.py").write_text("y")
            git("add", "."), git("commit", "-qm", "two")
            self.assertEqual(
                sorted(cc.changed_paths(base, "HEAD", root)),
                ["docs/moved.md", "odd\nname é.py", "old.py"])

    def test_bad_arguments_and_unknown_commit_fail(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(cc.main([]), 2)
            self.assertEqual(cc.main(["--nope"]), 2)
            self.assertEqual(cc.main(["--base", "--output=x"]), 2)
            self.assertEqual(cc.main(["--base", "main..other"]), 2)
            self.assertEqual(cc.main(["--base", "0" * 40, "--min-profile", "tiny"]), 2)
            self.assertEqual(cc.main(["--base", "0" * 40]), 1)


if __name__ == "__main__":
    unittest.main()
