import contextlib
import io
import pathlib
import sys
import tempfile
import unittest

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
TESTS_DIR = pathlib.Path(__file__).resolve().parent
for directory in (SCRIPTS_DIR, TESTS_DIR):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

import report_status as rs
from test_check_evidence import case, report

REQUIREMENTS = {
    "03-brd.md": "- [BR-1] Must: Earn trust (source: owner)\n",
    "05-risk.md": (
        "- [RR-1] Must: Never pay twice (source: owner, trace: BR-1)\n"
        "- [RR-2] Should: Warn on a big payment (source: owner, trace: BR-1)\n"
    ),
    "05-nfr.md": "- [NF-1] Must: Running cost stays under 100 a month (source: owner, trace: BR-1)\n",
    "06-prd.md": (
        "- [US-1] Must: Pay an invoice | by card (source: owner, trace: BR-1)\n  AC: paid once\n"
        "- [US-2] Wont: Pay in cash (source: owner, trace: BR-1)\n  AC: none\n"
    ),
    "open-questions.md": (
        "- [Q-1] blocking: Which card scheme?\n"
        "- [Q-2] answered: Who pays? -> The team (Ada, 2026-12-29)\n"
    ),
}
DESIGN = {
    "01-impact.md": "- [IM-1] High: Old receipts change (evidence: src/a.py:1, trace: US-1)\n",
    "02-architecture.md": "- [DC-1] New: Payments (trace: US-1, RR-1)\n",
    "05-test-plan.md": (
        "- [TC-1] unit: Pays (trace: US-1, DC-1)\n  Expect: paid\n"
        "- [TC-2] security: Refuses a repeat (trace: RR-1, US-1)\n  Expect: once\n"
        "- [TC-3] performance: Cost (trace: NF-1)\n  Expect: under 100\n\n"
        "| Test | Automated or manual |\n|---|---|\n| TC-3 | manual |\n\n"
        "## Manual results\n"
        "| Test | Date | Checked by | Result | Evidence |\n|---|---|---|---|---|\n"
        "| TC-3 | 2026-12-29 | Ada | passed | https://example.com/r |\n"
    ),
    "06-delivery-plan.md": (
        "- [PH-1] Phase: Pay (trace: US-1, RR-1, NF-1, DC-1)\n"
        "  Exit: TC-1, TC-2 and TC-3 pass\n  Rollback: revert\n"
    ),
}


class ReportStatusTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        for folder, files in (("requirements", REQUIREMENTS), ("design", DESIGN)):
            (self.root / folder).mkdir()
            for name, text in files.items():
                (self.root / folder / name).write_text(text, encoding="utf-8")

    def run_report(self, *args, xml=None):
        args = list(args)
        if xml is not None:
            (self.root / "r.xml").write_text(xml, encoding="utf-8")
            args += ["--report", str(self.root / "r.xml")]
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = rs.main(args, self.root / "design", self.root / "requirements")
        return code, out.getvalue()

    def row(self, text, key):
        return next(line for line in text.splitlines() if line.startswith(f"| {key} "))

    def test_matrix_joins_requirement_component_test_result_and_phase(self):
        code, out = self.run_report(
            "--matrix", xml=report(case("TC-1 pays"), case("TC-2 repeat")))
        self.assertEqual(code, 0, out)
        self.assertEqual(
            self.row(out, "US-1"),
            r"| US-1 | Must | Pay an invoice \| by card | DC-1 | TC-1 passed, TC-2 passed "
            "| PH-1 | passed |")
        self.assertIn("TC-3 passed", self.row(out, "NF-1"))
        self.assertTrue(self.row(out, "RR-2").endswith("| no test |"))
        self.assertNotIn("| US-2 ", out)  # Wont is out of scope

    def test_one_failed_or_missing_test_is_never_shown_as_passed(self):
        for xml, expected in (
            (report(case("TC-1 pays"), case("TC-2 repeat", "<failure/>")), "failed"),
            (report(case("TC-1 pays")), "not proven"),
            (report(case("TC-1 pays"), case("TC-2 repeat", "<skipped/>")), "not proven"),
            (None, "not proven"),
        ):
            with self.subTest(expected=expected, xml=xml):
                self.assertTrue(
                    self.row(self.run_report("--matrix", xml=xml)[1], "US-1").endswith(
                        f"| {expected} |"))

    def test_check_fails_until_every_must_is_proven(self):
        code, out = self.run_report("--check", xml=report(case("TC-1 a"), case("TC-2 b")))
        self.assertEqual(code, 0, out)
        code, out = self.run_report("--check", xml=report(case("TC-1 a")))
        self.assertEqual(code, 1)
        self.assertIn("RR-1 is a Must: not proven", out)
        self.assertNotIn("RR-2 is a Must", out)
        for path in (self.root / "requirements").glob("*.md"):
            path.unlink()
        self.assertEqual(self.run_report("--check", xml=report(case("TC-1 a")))[0], 1)

    def test_status_shows_scope_risks_cost_progress_and_decisions(self):
        code, out = self.run_report("--status", xml=report(case("TC-1 a")))
        self.assertEqual(code, 0, out)
        for text in (
            "US-1: Pay an invoice", "Not included", "US-2: Pay in cash",
            "PH-1: Pay: 2 of 3 tests passed", "RR-1: Never pay twice (not proven)",
            "IM-1: Old receipts change", "NF-1: Running cost", "Q-1 (blocking): Which card scheme?",
            "Requirements: not confirmed", "Design: not agreed",
        ):
            self.assertIn(text, out)
        self.assertNotIn("Q-2", out)
        self.assertNotIn("source:", out)

    def test_works_before_there_is_a_design(self):
        for path in (self.root / "design").iterdir():
            path.unlink()
        (self.root / "design").rmdir()
        code, out = self.run_report()
        self.assertEqual(code, 0, out)
        self.assertIn("no test", self.row(out, "US-1"))

    def test_status_sorts_high_impacts_numerically(self):
        (self.root / "design/01-impact.md").write_text(
            "- [IM-10] High: Tenth impact (evidence: src/a.py:10, trace: US-1)\n"
            "- [IM-2] High: Second impact (evidence: src/a.py:2, trace: US-1)\n",
            encoding="utf-8",
        )
        code, out = self.run_report("--status", xml=report(case("TC-1 a"), case("TC-2 b")))
        self.assertEqual(code, 0, out)
        self.assertLess(out.index("IM-2:"), out.index("IM-10:"))

    def test_bad_input_fails(self):
        self.assertEqual(self.run_report("--nope")[0], 2)
        self.assertEqual(self.run_report("--report")[0], 2)
        self.assertEqual(self.run_report("--check")[0], 2)
        code, out = self.run_report(xml="not xml")
        self.assertEqual(code, 1)
        self.assertIn("not a readable JUnit report", out)
        broken = self.root / "requirements/06-prd.md"
        broken.write_text("- [US-1] No priority\n", encoding="utf-8")
        code, out = self.run_report()
        self.assertEqual(code, 1)
        self.assertIn("US-1 has no priority", out)


if __name__ == "__main__":
    unittest.main()
