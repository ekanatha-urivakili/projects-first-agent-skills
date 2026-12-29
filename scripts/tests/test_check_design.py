import contextlib
import io
import json
import pathlib
import re
import sys
import tempfile
import unittest
from unittest import mock

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
TESTS_DIR = pathlib.Path(__file__).resolve().parent
for directory in (SCRIPTS_DIR, TESTS_DIR):
    if str(directory) not in sys.path:
        sys.path.insert(0, str(directory))

import check_design as cd
import check_requirements as cr
import confirm_design
from test_check_requirements import write_valid_requirements

SKILLS = SCRIPTS_DIR.parent / ".agents/skills"
TEMPLATES = {
    "01-impact.md": "design-impact/template.md",
    "02-architecture.md": "design-architecture/architecture-template.md",
    "03-data-model.md": "design-architecture/data-model-template.md",
    "04-deployment.md": "design-deployment/template.md",
    "05-test-plan.md": "design-test-plan/template.md",
    "06-delivery-plan.md": "design-delivery-plan/template.md",
}


def agree(design, required, name="Ada", tty=True):
    stdin = mock.MagicMock()
    stdin.isatty.return_value = tty
    out = io.StringIO()
    with mock.patch.object(sys, "stdin", stdin), mock.patch(
        "builtins.input", return_value=name
    ), contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        return confirm_design.main(design, required), out.getvalue()


class CheckDesignTests(unittest.TestCase):
    """Uses the shipped templates, filled in, as the valid design."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.required = pathlib.Path(tmp.name) / "requirements"
        self.design = pathlib.Path(tmp.name) / "design"
        self.required.mkdir()
        self.design.mkdir()
        write_valid_requirements(self.required)
        (self.required / "confirmation.json").write_text(
            json.dumps(
                {
                    "confirmed_by": "Alex",
                    "date": "2026-12-28",
                    "files": {n: cr.digest(self.required / n) for n in cr.CONFIRMED},
                }
            ),
            encoding="utf-8",
        )
        for name, template in TEMPLATES.items():
            text = (SKILLS / template).read_text(encoding="utf-8")
            self.write(name, re.sub(r"<fill:[^>]*>", "filled", text))
        self.write(
            "07-design-review.md",
            f"Requirements: {cd.fingerprint(self.required)}\n\nDESIGN: PASS\n",
        )
        agree(self.design, self.required)

    def write(self, name, text):
        (self.design / name).write_text(text, encoding="utf-8")

    def replace(self, name, old, new):
        text = (self.design / name).read_text(encoding="utf-8")
        self.assertIn(old, text)
        self.write(name, text.replace(old, new))

    def run_check(self, *args):
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = cd.main(list(args), self.design, self.required)
        return code, output.getvalue().strip().splitlines()

    def assert_problems(self, *expected, args=("--gate",)):
        self.assertEqual(self.run_check(*args), (1, list(expected)))

    def test_filled_templates_pass_the_gate(self):
        self.assertEqual(self.run_check("--gate"), (0, ["OK: 12 design items"]))

    def test_unfilled_templates_have_valid_lines_but_fail_the_gate(self):
        for name, template in TEMPLATES.items():
            self.write(name, (SKILLS / template).read_text(encoding="utf-8"))
        self.assertEqual(self.run_check()[0], 0)
        code, problems = self.run_check("--gate")
        self.assertEqual(code, 1)
        self.assertTrue(all("still has a <fill: ...>" in p for p in problems), problems)

    def test_missing_folder_is_fine_until_the_gate(self):
        self.design = self.design / "none"
        self.assertEqual(self.run_check(), (0, ["OK: no design files yet"]))
        code, problems = self.run_check("--gate")
        self.assertEqual(code, 1)
        self.assertIn("missing 01-impact.md", problems)

    def test_gate_needs_the_requirements_gate(self):
        (self.required / "confirmation.json").unlink()
        self.assert_problems(
            "requirements: not confirmed by a person (scripts/confirm_requirements.py)"
        )

    def test_changed_requirements_make_the_review_stale(self):
        prd = self.required / "06-prd.md"
        prd.write_text(
            prd.read_text(encoding="utf-8").replace("Review extracted", "Check extracted"),
            encoding="utf-8",
        )
        code, problems = self.run_check("--gate")
        self.assertEqual(code, 1)
        self.assertIn("requirements: 06-prd.md changed since it was confirmed", problems)
        self.assertTrue(any("not written for the current requirements" in p for p in problems))

    def test_gate_needs_a_person_to_agree_to_this_design(self):
        saved = self.design / "confirmation.json"
        saved.unlink()
        self.assert_problems("design not agreed by a person (scripts/confirm_design.py)")
        for text in ("{", "[]", '{"agreed_by": " ", "date": "2026-12-29", "files": {}}',
                     '{"agreed_by": "Ada", "date": "soon", "files": {}}',
                     '{"agreed_by": "Ada", "date": "2026-12-29", "files": []}'):
            with self.subTest(text):
                saved.write_text(text, encoding="utf-8")
                self.assert_problems("design/confirmation.json is not readable")

    def test_design_changed_after_agreement_fails(self):
        plan = "06-delivery-plan.md"
        self.write(plan, (self.design / plan).read_text(encoding="utf-8") + "\nMore scope.\n")
        self.assert_problems(f"{plan} changed since a person agreed to the design")

    def test_recording_results_keeps_the_agreement_but_new_items_do_not(self):
        plan = self.design / "06-delivery-plan.md"
        text = plan.read_text(encoding="utf-8")
        row = "| PH-1 | 2026-12-29 | abc | TC-1 passed | Ada |\n"
        self.assertTrue(text.endswith("|---|---|---|---|---|\n"))
        plan.write_text(text + row, encoding="utf-8")
        self.assertEqual(self.run_check("--gate")[0], 0)
        plan.write_text(text + row + "Also build a payments page.\n", encoding="utf-8")
        self.assertEqual(self.run_check("--gate")[0], 1)
        # A heading inside a fenced code block does not open a Results section.
        arch = self.design / "02-architecture.md"
        base_arch = arch.read_text(encoding="utf-8") + "\n```md\n## Results\n```\n| a | b |\n"
        arch.write_text(base_arch, encoding="utf-8")
        plan.write_text(text, encoding="utf-8")
        self.assertEqual(agree(self.design, self.required)[0], 0)
        arch.write_text(base_arch + "| injected | row |\n", encoding="utf-8")
        self.assertEqual(self.run_check("--gate")[0], 1)

    def test_confirm_design_refuses_agents_unready_designs_and_empty_names(self):
        saved = self.design / "confirmation.json"
        saved.unlink()
        self.assertEqual(agree(self.design, self.required, tty=False)[0], 1)
        self.assertEqual(agree(self.design, self.required, name=" ")[0], 1)
        self.write("07-design-review.md", "DESIGN: FAIL\n")
        code, out = agree(self.design, self.required)
        self.assertEqual(code, 1)
        self.assertIn("Not ready", out)
        self.assertFalse(saved.exists())
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(confirm_design.main(self.design, self.required, argv=["--nope"]), 2)

    def test_line_rules(self):
        cases = [
            ("- [DC-9] Maybe: Thing (trace: US-1)", "DC-9 must start with one of: New, Changed, Reused"),
            ("- [DC-9] New: Thing", "DC-9 has no trace"),
            ("- [DC-9] New: Thing (trace: US-77)", "DC-9 traces to missing US-77"),
            ("- [DC-9] New: Thing (trace: DC-9)", "DC-9 cannot trace to itself"),
            ("- [IM-9] Low: Effect (trace: US-1)", "IM-9 has no evidence"),
            ("- [TC-9] unit: Check (trace: US-1)", "TC-9 has no Expect: line"),
            ("- [PH-9] Phase: Goal (trace: US-1)\n  Exit: done", "PH-9 has no Rollback: line"),
            ("- [XX-9] New: Thing (trace: US-1)", "not a valid design line"),
            ("- [DC-1] New: Again (trace: US-1)", "duplicate DC-1"),
            ("N/A speed: no", "unknown N/A topic speed"),
            ("N/A erd:", "N/A erd has no reason"),
            ("N/A erd", "N/A erd has no reason"),
        ]
        original = (self.design / "02-architecture.md").read_text(encoding="utf-8")
        for line, expected in cases:
            with self.subTest(line=line):
                self.write("02-architecture.md", f"{original}\n{line}\n")
                code, problems = self.run_check()
                self.assertEqual(code, 1)
                self.assertIn(expected, "\n".join(problems))

    def test_badly_written_items_are_not_silently_ignored(self):
        original = (self.design / "01-impact.md").read_text(encoding="utf-8")
        item = "- [IM-7] Low: Known (evidence: a.py:1, trace: US-1)"
        for line in (
            "- [IM8] High: Lost",
            "- [IM 8] High: Lost",
            "- [im-8] High: Lost",
            "* [IM-8] High: Lost",
            "1. [IM-8] High: Lost",
            f"{item}\n  - [IM-8] High: Lost",
        ):
            with self.subTest(line=line):
                self.write("01-impact.md", f"{original}\n{line}\n")
                code, problems = self.run_check()
                self.assertEqual(code, 1)
                self.assertIn("not a valid design line", "\n".join(problems))

    def test_unknown_option_is_an_error(self):
        with contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(self.run_check("--gates")[0], 2)

    def test_ignores_code_blocks_links_and_checkboxes(self):
        text = (self.design / "02-architecture.md").read_text(encoding="utf-8")
        self.write(
            "02-architecture.md",
            text + "\n- [Guide](https://example.com)\n- [ ] later\n"
            "```text\n- [DC-1] example\n```\n",
        )
        self.assertEqual(self.run_check()[0], 0)

    def test_every_must_is_delivered_and_tested(self):
        self.replace("05-test-plan.md", "(trace: NF-1)", "(trace: US-1)")
        self.replace("06-delivery-plan.md", "RR-1, SR-1, NF-1, DC-1, DC-2", "RR-1, SR-1, DC-1")
        self.assert_problems(
            "NF-1 is a Must that no phase delivers",
            "NF-1 is a Must with no test case",
            "02-architecture.md:24 DC-2 is in no phase",
        )

    def test_security_and_compliance_need_their_own_kind_of_test(self):
        self.replace("05-test-plan.md", "[TC-6] security:", "[TC-6] integration:")
        self.replace("05-test-plan.md", "[TC-7] compliance:", "[TC-7] unit:")
        code, problems = self.run_check("--gate")
        self.assertEqual(code, 1)
        self.assertIn("SR-1 is a Must with no security test", problems)
        self.assertIn("CR-1 is a Must with no compliance test", problems)

    def test_high_effect_needs_a_test_that_runs(self):
        self.replace("05-test-plan.md", "(trace: IM-1)", "(trace: US-1)")
        self.replace("06-delivery-plan.md", "TC-4, ", "")
        self.assert_problems(
            "01-impact.md:17 IM-1 is High with no test case",
            "05-test-plan.md:10 TC-4 is not run at any phase exit",
        )

    def test_missing_kind_or_diagram_needs_a_reason(self):
        self.replace("05-test-plan.md", "[TC-3] e2e:", "[TC-3] integration:")
        self.replace("03-data-model.md", "erDiagram", "classDiagram")
        self.assert_problems(
            "no e2e test and no 'N/A e2e: reason' line",
            "03-data-model.md has no Mermaid erDiagram and no 'N/A erd: reason' line",
        )
        self.replace("05-test-plan.md", "# Test plan", "# Test plan\n\nN/A e2e: no screens")
        self.replace("03-data-model.md", "# Data model", "# Data model\n\nN/A erd: stores nothing")
        agree(self.design, self.required)
        self.assertEqual(self.run_check("--gate")[0], 0)

    def test_secret_default_is_refused_without_printing_it(self):
        self.replace("04-deployment.md", "| none |", "| fake-value-123 |")
        code, problems = self.run_check()
        self.assertEqual(code, 1)
        self.assertEqual(
            problems,
            ["04-deployment.md:14 SUPPLIER_API_KEY is a secret, so Default must be none"],
        )

    def test_variable_table_rules(self):
        self.write(
            "04-deployment.md",
            "| Variable | Secret | Default |\n|---|---|---|\n"
            "| `lower` | no | x |\n| A_KEY | maybe | none |\n| A_KEY | no | 1 |\n",
        )
        self.assertEqual(
            self.run_check()[1],
            [
                "04-deployment.md:3 lower is not a valid variable name",
                "04-deployment.md:4 A_KEY must say yes or no under Secret",
                "04-deployment.md:5 A_KEY is listed twice",
            ],
        )
        self.write("04-deployment.md", "# Deployment\n")
        self.assert_problems(
            "04-deployment.md has no variable table and no 'N/A env: reason' line"
        )

    def test_unverified_facts_and_failed_review_block_the_gate(self):
        self.replace("04-deployment.md", "info", "UNVERIFIED")
        self.replace("07-design-review.md", "DESIGN: PASS", "DESIGN: FAIL")
        self.assert_problems(
            "04-deployment.md:13 has an UNVERIFIED fact",
            "07-design-review.md needs exactly one verdict line: DESIGN: PASS",
        )

    def test_trace_does_not_leak_past_closing_parenthesis(self):
        self.replace(
            "06-delivery-plan.md",
            "RR-1, SR-1, NF-1, DC-1, DC-2)",
            "RR-1, SR-1, DC-1) Note: leaves NF-1 and DC-2 for later",
        )
        self.assert_problems(
            "NF-1 is a Must that no phase delivers",
            "02-architecture.md:24 DC-2 is in no phase",
        )

    def test_review_bullets_and_code_blocks_do_not_break_checks(self):
        self.write(
            "07-design-review.md",
            "# Design review\n\n"
            "- [DC-1] Checked and looks fine.\n"
            "```text\nDESIGN: FAIL\nRequirements: 0000000000000000\n```\n\n"
            f"Requirements: {cd.fingerprint(self.required)}\n\n"
            "DESIGN: PASS\n",
        )
        agree(self.design, self.required)
        self.assertEqual(self.run_check("--gate")[0], 0)

    def test_review_verdict_inside_code_block_does_not_pass(self):
        self.write(
            "07-design-review.md",
            f"```text\nRequirements: {cd.fingerprint(self.required)}\nDESIGN: PASS\n```\n",
        )
        code, problems = self.run_check("--gate")
        self.assertEqual(code, 1)
        self.assertIn(
            "07-design-review.md needs exactly one verdict line: DESIGN: PASS",
            problems,
        )
        self.assertTrue(
            any("not written for the current requirements" in p for p in problems)
        )

    def test_mermaid_supports_tilde_fences_and_comments(self):
        self.replace(
            "02-architecture.md",
            "```mermaid\nflowchart LR",
            "~~~mermaid\n%% High-level design\nflowchart LR",
        )
        self.replace(
            "02-architecture.md",
            "    worker -->|minimum data| supplier\n```",
            "    worker -->|minimum data| supplier\n~~~",
        )
        agree(self.design, self.required)
        self.assertEqual(self.run_check("--gate")[0], 0)

    def test_indented_variable_table_and_blank_name_secret_are_caught(self):
        self.write(
            "04-deployment.md",
            "  | Variable | Secret | Default |\n"
            "  |---|---|---|\n"
            "  | | yes | leaked-value |\n",
        )
        code, problems = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("04-deployment.md:3  is not a valid variable name", problems)
        self.assertIn("04-deployment.md:3  is a secret, so Default must be none", problems)
        self.assertNotIn("leaked-value", "\n".join(problems))

    def test_lite_profile_design_gate_and_min_profile_enforcement(self):
        with tempfile.TemporaryDirectory() as tmp:
            req_dir = pathlib.Path(tmp) / "requirements"
            des_dir = pathlib.Path(tmp) / "design"
            req_dir.mkdir()
            des_dir.mkdir()
            req_files = {
                "01-discovery.md": (
                    "# Discovery\n"
                    "- [BR-1] Must: Cut manual triage time by 50% (source: owner)\n"
                ),
                "05-risk.md": (
                    "# Risk\n"
                    "- [RR-1] Must: Confirm before deleting records (source: owner, trace: BR-1)\n"
                    "- [SR-1] Must: Enforce RBAC on delete endpoint (source: OWASP, trace: RR-1)\n"
                ),
                "06-prd.md": (
                    "# PRD\n"
                    "- [US-1] Must: Delete obsolete records (source: owner, trace: BR-1)\n"
                    "  AC: Given an obsolete record, when confirmed, then it is removed.\n"
                ),
                "07-readiness-review.md": "# Review\n\nGATE: PASS\n",
                "open-questions.md": "# Open questions\n",
            }
            for name, content in req_files.items():
                (req_dir / name).write_text(content, encoding="utf-8")
            items, _ = cr.structure(req_dir)
            (req_dir / "confirmation.json").write_text(
                json.dumps(
                    {
                        "profile": "lite",
                        "confirmed_by": "Ada",
                        "date": "2026-12-28",
                        "files": {
                            n: cr.digest(req_dir / n)
                            for n in cr.confirmed_files("lite")
                        },
                        "items": cr.item_digests(items),
                    }
                ),
                encoding="utf-8",
            )
            (des_dir / "02-architecture.md").write_text(
                "# Architecture\n"
                "```mermaid\nflowchart LR\n  ui --> api\n```\n"
                "- [DC-1] New: Delete service (trace: US-1, RR-1, SR-1)\n",
                encoding="utf-8",
            )
            (des_dir / "05-test-plan.md").write_text(
                "# Test plan\n"
                "- [TC-1] unit: Delete service requires confirm flag (trace: US-1, RR-1)\n"
                "  Expect: Returns 400 when confirm is false.\n"
                "- [TC-2] integration: Delete endpoint persists removal (trace: US-1)\n"
                "  Expect: Record is absent on subsequent GET.\n"
                "- [TC-3] security: Non-admin user is denied delete (trace: SR-1)\n"
                "  Expect: Returns 403 Forbidden.\n",
                encoding="utf-8",
            )
            (des_dir / "06-delivery-plan.md").write_text(
                "# Delivery plan\n"
                "- [PH-1] Phase: Implement guarded delete (trace: DC-1, US-1, RR-1, SR-1, TC-1, TC-2, TC-3)\n"
                "  Exit: TC-1, TC-2, TC-3 pass.\n"
                "  Rollback: Revert route registration.\n",
                encoding="utf-8",
            )
            fp = cd.fingerprint(req_dir)
            (des_dir / "07-design-review.md").write_text(
                f"Requirements: {fp}\n\nDESIGN: PASS\n", encoding="utf-8"
            )

            self.assertEqual(agree(des_dir, req_dir)[0], 0)
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = cd.main(["--gate"], des_dir, req_dir)
            self.assertEqual(code, 0, out.getvalue())

            # --min-profile standard rejects a lite-confirmed project
            out = io.StringIO()
            with contextlib.redirect_stdout(out):
                code = cd.main(["--gate", "--min-profile", "standard"], des_dir, req_dir)
            self.assertEqual(code, 1)
            self.assertIn("below required minimum 'standard'", out.getvalue())


if __name__ == "__main__":
    unittest.main()
