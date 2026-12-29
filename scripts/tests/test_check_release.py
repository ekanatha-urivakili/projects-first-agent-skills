import contextlib
import datetime
import io
import json
import pathlib
import re
import sys
import tempfile
import unittest

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
TESTS_DIR = pathlib.Path(__file__).resolve().parent
for directory in (SCRIPTS_DIR, TESTS_DIR):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

import check_release as cr
import check_requirements as requirements
from test_check_delivery import plan
from test_check_requirements import write_valid_requirements

SKILLS = SCRIPTS_DIR.parent / ".agents/skills"
TODAY = datetime.date(2026, 12, 29)
TEMPLATES = {
    "environments.md": "ops-environments/template.md",
    "supply-chain.md": "ops-supply-chain/template.md",
    "infrastructure.md": "ops-infrastructure/template.md",
    "slo.md": "ops-slo/template.md",
    "incident-plan.md": "ops-incident/plan-template.md",
    "resilience.md": "ops-resilience/template.md",
    "releases/r1.md": "ops-release/record-template.md",
}
REVIEW = "ops-incident/review-template.md"
SIGNED = "| Alex | accepted | 2026-12-29 | https://example.com/approval |"


def template(name):
    return (SKILLS / name).read_text(encoding="utf-8")


def filled(text):
    text = re.sub(r"<fill: ((?:PH|US|NF|RR)-1)>", r"\1", text)
    text = re.sub(r"<fill: YYYY-MM-DD[^>]*>", "2026-12-01", text)
    text = text.replace("<fill: passed or failed>", "passed")
    text = re.sub(r"<fill: (?:link|link to the test run)>", "https://example.com/run", text)
    text = re.sub(r"<fill: (90|180)>", r"\1", text)
    text = text.replace("|  | pending |  |  |", SIGNED)
    return re.sub(r"<fill:[^>]*>", "filled", text)


class CheckReleaseTests(unittest.TestCase):
    """Uses the shipped templates, filled in, as the valid files."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.ops = self.root / "ops"
        self.required = self.root / "requirements"
        self.required.mkdir()
        write_valid_requirements(self.required)
        self.confirm("strict")
        for name, source in TEMPLATES.items():
            self.write(name, filled(template(source)))

    def confirm(self, profile):
        (self.required / "confirmation.json").write_text(json.dumps({
            "confirmed_by": "Alex", "date": "2026-12-28", "profile": profile,
            "files": {n: requirements.digest(self.required / n)
                      for n in requirements.tracked_files(self.required, profile)
                      if (self.required / n).exists()},
        }), encoding="utf-8")

    def write(self, name, text, folder="ops"):
        path = self.root / folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_check(self, *args, gate=True):
        if gate:
            args = ("--gate", "--release", "r1", "--no-design-needed", *args)
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = cr.main(list(args), self.ops, self.required, self.root / "design",
                           self.root / "delivery", TODAY)
        return code, out.getvalue()

    def assert_each_fails(self, cases):
        for message, (name, old, new) in cases.items():
            with self.subTest(message):
                path = self.ops / name
                text = path.read_text(encoding="utf-8")
                self.assertIn(old, text)
                path.write_text(text.replace(old, new, 1), encoding="utf-8")
                code, out = self.run_check()
                path.write_text(text, encoding="utf-8")
                self.assertEqual(code, 1, out)
                self.assertIn(message, out)

    def test_filled_templates_pass(self):
        code, out = self.run_check()
        self.assertEqual((code, out), (0, "OK: r1 is ready for a person to decide\n"))

    def test_unfilled_templates_are_well_formed_but_fail_the_gate(self):
        for name, source in TEMPLATES.items():
            self.write(name, template(source))
        self.write("incidents/2026-12-01-outage.md", template(REVIEW))
        code, out = self.run_check(gate=False)
        self.assertEqual(code, 0, out)
        code, out = self.run_check()
        self.assertEqual(code, 1)
        for name in TEMPLATES:
            self.assertIn(f"{pathlib.Path(name).name}:", out)

    def test_record_problems_block_a_release(self):
        record = "releases/r1.md"
        self.assert_each_fails({
            "needs one line: Build": (record, "Build: filled", ""),
            "test evidence PH-1 has not passed": (record, "| passed |", "| failed |"),
            "no link to the test run": (record, "https://example.com/run", "trust me"),
            "needs one line: Trigger": (record, "Trigger: filled", ""),
            "Rehearsed on: YYYY-MM-DD": (record, "Rehearsed on: 2026-12-01", "Rehearsed on: soon"),
            "sign-off Release approver is 'pending'": (record, "accepted", "pending"),
            "no link to the person's approval": (record, "https://example.com/approval", "chat"),
            "has no Release approver sign-off": (record, "| Release approver |", "| Agent |"),
            "'Rollout' has no table row": (
                record, "| 1 | filled | filled | filled |", ""),
            "names US-9, which is not in requirements/": (record, "| US-1 |", "| US-9 |"),
        })

    def test_operations_file_problems_block_a_release(self):
        self.assert_each_fails({
            "never have write access to production": (
                "environments.md", "| none |", "| write |"),
            "Agent access must be one of": ("environments.md", "| none |", "| sometimes |"),
            "'Checks' has no container scan row": (
                "supply-chain.md", "| container scan |", "| other |"),
            "N/A container scan has no reason": (
                "supply-chain.md", "| container scan | filled | filled | yes | filled |\n",
                "\nN/A container scan:\n\n"),
            "'Checks' has no secret scan row": (
                "supply-chain.md", "| secret scan | filled | filled | yes | filled |",
                "\nN/A secret scan: we are careful\n"),
            "dependency scan must block a release": (
                "supply-chain.md", "| dependency scan | filled | filled | yes",
                "| dependency scan | filled | filled | no"),
            "least privilege has an empty owner": (
                "infrastructure.md", "| least privilege | filled | filled |",
                "| least privilege | filled | |"),
            "needs one of NF-, found US-1": ("slo.md", "| NF-1 |", "| US-1 |"),
            "'Error budget' is missing or empty": ("slo.md", "## Error budget", "## Budget"),
            "drill restore has not passed": ("resilience.md", "| passed |", "| failed |"),
            "drill restore is overdue": ("resilience.md", "2026-12-01", "2026-01-01"),
            "no past YYYY-MM-DD date": ("resilience.md", "2026-12-01", "2027-01-01"),
            "needs a number of days": ("resilience.md", "| 90 |", "| often |"),
            "'Roles' has no table row": (
                "incident-plan.md", "## Roles\n", "## Roles\nLater.\n\n## Old roles\n"),
        })

    def test_a_check_that_does_not_apply_needs_only_a_reason(self):
        text = (self.ops / "supply-chain.md").read_text(encoding="utf-8")
        row = "| container scan | filled | filled | yes | filled |\n"
        self.write("supply-chain.md", text.replace(row, ""))
        self.assertEqual(self.run_check()[0], 1)
        self.write("supply-chain.md", text.replace(row, "").replace(
            "## Handling", "N/A container scan: we ship no container\n\n## Handling"))
        code, out = self.run_check()
        self.assertEqual(code, 0, out)

    def test_profile_decides_which_files_are_needed(self):
        for name in TEMPLATES:
            if not name.startswith("releases/"):
                (self.ops / name).unlink()
        self.assertIn("missing ops/slo.md", self.run_check()[1])
        self.confirm("standard")
        out = self.run_check()[1]
        self.assertIn("missing ops/environments.md", out)
        self.assertNotIn("missing ops/slo.md", out)
        # lite: only evidence, rollback and an approver. The rest (including Rehearsed on) may stay unfilled.
        self.confirm("lite")
        text = filled(template(TEMPLATES["releases/r1.md"]).split("\n---\n")[0])
        text_with_unfilled_rehearsed = text.replace(
            "Rehearsed on: 2026-12-01", "Rehearsed on: <fill: YYYY-MM-DD, in staging>"
        )
        self.write("releases/r1.md", text_with_unfilled_rehearsed + "\n---\n" + template(
            TEMPLATES["releases/r1.md"]).split("\n---\n")[1])
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.assertIn("below required minimum", self.run_check("--min-profile", "standard")[1])
        self.write("releases/r1.md", text.replace("Trigger: filled", "Trigger: <fill: x>"))
        self.assertIn("'Rollback' still has a <fill", self.run_check()[1])
        self.write("releases/r1.md", text.replace("Build: filled", "Build: UNVERIFIED"))
        self.assertIn("'Build' has an UNVERIFIED fact", self.run_check()[1])
        self.write("releases/r1.md", text.replace("| Alex |", "| <fill: name> |"))
        self.assertIn("'Sign-offs' still has a <fill", self.run_check()[1])
        self.write("releases/r1.md", text.replace(SIGNED, "| Alex | not needed | 2026-12-29 | small |"))
        self.assertIn("is 'not needed', not accepted", self.run_check()[1])

    def test_needs_the_earlier_gates(self):
        (self.required / "confirmation.json").unlink()
        self.assertIn("not confirmed by a person", self.run_check()[1])
        self.confirm("strict")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = cr.main(["--gate", "--release", "r1"], self.ops, self.required,
                           self.root / "design", self.root / "delivery", TODAY)
        self.assertEqual(code, 1)
        self.assertIn("design not agreed by a person", out.getvalue())

    def test_jira_plan_can_replace_the_record(self):
        for stage in ("staging", "production"):
            self.write(f"releases/r1-{stage}.md", plan(stage, signed=True), "delivery")
        self.assertIn("keep one record for r1", self.run_check()[1])
        (self.ops / "releases/r1.md").unlink()
        code, out = self.run_check()
        self.assertEqual(code, 0, out)
        self.write("releases/r1-production.md", plan("production"), "delivery")
        self.assertIn("sign-off Stakeholder is 'pending'", self.run_check()[1])

    def test_missing_record_fails(self):
        (self.ops / "releases/r1.md").unlink()
        self.assertIn("missing ops/releases/r1.md", self.run_check()[1])

    def test_safety_rules_hold_without_the_gate(self):
        self.assertEqual(self.run_check(gate=False)[0], 0)
        text = template(TEMPLATES["environments.md"])
        for name, code in (("production", 1), ("prod-eu", 1), ("prod_eu", 1), ("prod1", 1),
                           ("pre-production", 0), ("non_prod", 0)):
            with self.subTest(name):
                self.write("environments.md", text.replace("| staging | synthetic |",
                                                           f"| {name} | synthetic |").replace(
                    "| read-only |", "| write |"))
                self.assertEqual(self.run_check(gate=False)[0], code)
        self.write("environments.md", text)
        self.write("slo.md", "ask someone@company.com\n")
        self.assertIn("has an email address", self.run_check(gate=False)[1])

    def test_incident_review(self):
        name, good = "incidents/2026-12-01-outage.md", filled(template(REVIEW))
        self.write(name, good)
        code, out = self.run_check(gate=False)
        self.assertEqual(code, 0, out)
        for message, (old, new) in {
            "names RR-9": ("| RR-1 |", "| RR-9 |"),
            "names no requirement id": ("| RR-1 |", "| none |"),
            "status must be open or done": ("| open |", "| maybe |"),
            "date under Due": ("| 2026-12-01 | open", "| soon | open"),
            "'Causes' is missing or empty": ("## Causes", "## Blame"),
            "needs one line: Severity": ("Severity: ", "Level: "),
            "UNVERIFIED": ("filled", "UNVERIFIED"),
        }.items():
            with self.subTest(message):
                self.assertIn(old, good)
                self.write(name, good.replace(old, new))
                code, out = self.run_check(gate=False)
                self.assertEqual(code, 1)
                self.assertIn(message, out)
        (self.ops / name).unlink()
        self.write("incidents/outage.md", good)
        self.assertIn("must be named YYYY-MM-DD-name.md", self.run_check(gate=False)[1])

    def test_arguments(self):
        for args in (("--gate",), ("--release", "r1"), ("--release",), ("--nope",),
                     ("--gate", "--release", "../x"), ("--min-profile", "lite"),
                     ("--gate", "--release", "r1", "--min-profile", "none")):
            with self.subTest(args):
                self.assertEqual(self.run_check(*args, gate=False)[0], 2)

    def test_release_record_rejects_not_needed_approver_and_bad_rehearsed(self):
        self.assert_each_fails({
            "is 'not needed', not accepted": (
                "releases/r1.md", SIGNED, "| Alex | not needed | 2026-12-29 | small fix |",
            ),
            "needs one line: Rehearsed on": (
                "releases/r1.md", "Rehearsed on: 2026-12-01",
                "Rehearsed on: 2026-12-01\nRehearsed on: 2026-12-02",
            ),
            "Rehearsed on: YYYY-MM-DD": (
                "releases/r1.md", "Rehearsed on: 2026-12-01", "Rehearsed on: 2026-12-01garbage",
            ),
        })

    def test_no_operations_folder_is_fine_until_the_gate(self):
        self.ops = self.root / "none"
        self.assertEqual(self.run_check(gate=False), (0, "OK: no operations files yet\n"))
        self.assertEqual(self.run_check()[0], 1)


if __name__ == "__main__":
    unittest.main()
