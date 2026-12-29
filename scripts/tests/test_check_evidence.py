import contextlib
import io
import pathlib
import sys
import tempfile
import unittest

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_evidence as ce

PLAN = """# Test plan
- [TC-1] unit: Rule (trace: US-1)
  Expect: 1
- [TC-10] security: Refused (trace: SR-1)
  Expect: 403
- [TC-2] compliance: Checked by a person (trace: CR-1)
  Expect: record

## Where each test runs
| Test | Automated or manual | Runs on |
|---|---|---|
| TC-1 | automated | every change |
| TC-2 | manual | before release |

## Manual results
| Test | Date | Checked by | Result | Evidence |
|---|---|---|---|---|
| TC-2 | 2026-12-29 | Ada | passed | https://example.com/r |
"""
PHASES = """# Delivery plan
- [PH-1] Phase: One (trace: US-1, DC-1)
  Exit: TC-1, TC-2 and TC-10 pass
  Rollback: revert
- [PH-2] Phase: Two (trace: US-1)
  Exit: TC-1 passes
  Rollback: revert
"""


def case(name, inside=""):
    return f'<testcase classname="suite" name="{name}">{inside}</testcase>'


def report(*cases):
    return "<testsuites><testsuite>" + "".join(cases) + "</testsuite></testsuites>"


class CheckEvidenceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.design = self.root / "design"
        self.design.mkdir()
        self.write("design/05-test-plan.md", PLAN)
        self.write("design/06-delivery-plan.md", PHASES)

    def write(self, name, text):
        (self.root / name).write_text(text, encoding="utf-8")

    def run_check(self, xml, *args):
        self.write("report.xml", xml)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = ce.main(
                [*(args or ("--phase", "PH-1")), "--report", str(self.root / "report.xml")],
                self.design)
        return code, out.getvalue()

    def assert_fails(self, message, xml, *args):
        code, out = self.run_check(xml, *args)
        self.assertEqual(code, 1, out)
        self.assertIn(message, out)

    def test_passes_when_every_test_of_the_phase_passed(self):
        xml = report(case("TC-1 rounds"), case("test_tc_10_refused"))
        code, out = self.run_check(xml)
        self.assertEqual(code, 0, out)
        self.assertEqual(self.run_check(xml, "--all")[0], 0)
        self.assertEqual(self.run_check(report(case("TC-1")), "--phase", "PH-2")[0], 0)

    def test_missing_failed_and_skipped_tests_fail(self):
        self.assert_fails("TC-1 has no passing test", report(case("TC-10")))
        ok = case("TC-10")
        self.assert_fails("TC-1 failed", report(ok, case("TC-1", "<failure/>")))
        self.assert_fails("TC-1 failed", report(ok, case("TC-1", "<error/>")))
        self.assert_fails("TC-1 failed", report(ok, case("TC-1"), case("TC-1", "<failure/>")))
        self.assert_fails("TC-1 has no passing test", report(ok, case("TC-1", "<skipped/>")))

    def test_manual_test_needs_a_full_record(self):
        xml = report(case("TC-1"), case("TC-10"))
        for old, new in (("| Ada |", "|  |"), ("| Ada |", "| <fill: name> |"),
                         ("| passed |", "| pending |"),
                         ("2026-12-29", "soon"), ("https://example.com/r", ""),
                         ("https://example.com/r", "UNVERIFIED"),
                         ("## Manual results", "## Other results"),
                         ("| TC-2 | 2026", "| TC-9 | 2026")):
            with self.subTest(new):
                self.write("design/05-test-plan.md", PLAN.replace(old, new))
                self.assert_fails("TC-2 is manual", xml)
        self.write(
            "design/05-test-plan.md",
            PLAN + "| TC-2 | 2026-12-30 | Ada | failed | https://example.com/fail |\n",
        )
        self.assert_fails("TC-2 failed", xml)

    def test_unreadable_or_hostile_report_fails(self):
        self.assert_fails("not a readable", "<nope")
        self.assert_fails("not a readable", '<!DOCTYPE x [<!ENTITY a "b">]>' + report(case("TC-1")))
        self.assert_fails("no tests", report())
        utf16 = self.root / "utf16.xml"
        utf16.write_bytes(('<!DOCTYPE x [<!ENTITY a "b">]>' + report(case("TC-1"))).encode("utf-16"))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = ce.main(["--phase", "PH-2", "--report", str(utf16)], self.design)
        self.assertEqual(code, 1, out.getvalue())
        self.assertIn("not a readable", out.getvalue())

    def test_unknown_phase_and_arguments(self):
        self.assert_fails("PH-9", report(case("TC-1")), "--phase", "PH-9")
        with contextlib.redirect_stderr(io.StringIO()):
            for args in ([], ["--phase", "PH-1"], ["--nope"], ["--all", "--phase", "PH-1"]):
                self.assertEqual(ce.main(args, self.design), 2)


if __name__ == "__main__":
    unittest.main()
