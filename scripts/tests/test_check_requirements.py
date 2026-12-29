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

import check_requirements as cr
import confirm_requirements as confirm


def write_valid_requirements(folder: pathlib.Path) -> None:
    files = {
        "01-discovery.md": "# Discovery\nProblem and users.\n",
        "02-market.md": "# Market\nAlternatives.\n",
        "03-brd.md": (
            "# BRD\n"
            "- [BR-1] Must: Reduce invoice errors by 50% by 2027-06-01 (source: owner)\n"
        ),
        "04-compliance.md": (
            "# Compliance\n"
            "- [CR-1] Must: Disclose AI assistance to users (source: EU AI Act, trace: BR-1)\n"
        ),
        "04-integrations.md": (
            "# Integrations\n"
            "- [IR-1] Must: No outside API used in release 1 (source: owner, trace: BR-1)\n"
        ),
        "05-logic.md": (
            "# Logic\n"
            "- [LR-1] Must: Cite source document for every extracted amount (source: owner, trace: BR-1)\n"
        ),
        "05-risk.md": (
            "# Risk and security\n"
            "- [RR-1] Must: Require human approval before sending any payment (source: owner, trace: BR-1)\n"
            "- [SR-1] Must: Enforce server-side object authorisation on all invoices (source: OWASP, trace: RR-1)\n"
        ),
        "05-nfr.md": (
            "# NFR\n"
            "- [NF-1] Must: Respond within 2 seconds at p95 during office hours (source: owner, trace: BR-1)\n"
        ),
        "06-prd.md": (
            "# PRD\n"
            "- [US-1] Must: Review extracted invoice before approval (source: owner, trace: BR-1)\n"
            "  AC: Given an uploaded invoice, when extraction completes, then amounts and source lines are shown.\n"
        ),
        "07-readiness-review.md": "# Readiness review\nNo blocking findings.\n\nGATE: PASS\n",
        "open-questions.md": (
            "# Open questions\n"
            "- [Q-1] answered: Who is it for? -> My team (Alex, 2026-12-28)\n"
            "- [Q-2] non-blocking: Dark mode preference?\n"
        ),
    }
    for name, content in files.items():
        (folder / name).write_text(content, encoding="utf-8")


class CheckRequirementsTests(unittest.TestCase):
    def test_valid_set_passes_structure_and_pre_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)
            items, errors = cr.structure(folder)
            self.assertEqual(errors, [])
            self.assertIn("SR-1", items)
            self.assertEqual(cr.before_confirmation(items, folder), [])

    def test_rejects_duplicate_id_missing_source_self_trace_and_empty_ac(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            (folder / "03-brd.md").write_text(
                "- [BR-1] Must: Valid business goal (source: owner)\n"
                "- [BR-1] Must: Duplicate ID (source: owner)\n"
                "- [BR-2] Must: Empty source (source: )\n",
                encoding="utf-8",
            )
            (folder / "05-risk.md").write_text(
                "- [RR-1] Must: Self-referencing risk (source: owner, trace: RR-1)\n",
                encoding="utf-8",
            )
            (folder / "06-prd.md").write_text(
                "- [US-1] Must: Story with empty AC (source: owner, trace: BR-1)\n"
                "  AC:\n",
                encoding="utf-8",
            )
            _, errors = cr.structure(folder)
            joined = "\n".join(errors)
            self.assertIn("duplicate BR-1", joined)
            self.assertIn("BR-2 has no source", joined)
            self.assertIn("RR-1 cannot trace to itself", joined)
            self.assertIn("US-1 has an empty AC: line", joined)
            self.assertIn("US-1 has no acceptance criteria", joined)

    def test_badly_written_requirements_are_not_silently_ignored(self):
        first = "- [BR-1] Must: Known (source: owner)\n"
        for line in (
            "* [BR-2] Must: Lost (source: owner)",
            "1. [BR-2] Must: Lost (source: owner)",
            "  - [BR-2] Must: Lost (source: owner)",
        ):
            with self.subTest(line=line), tempfile.TemporaryDirectory() as tmp:
                folder = pathlib.Path(tmp)
                (folder / "03-brd.md").write_text(first + line + "\n", encoding="utf-8")
                _, errors = cr.structure(folder)
                self.assertEqual(errors, ["03-brd.md:2 not a valid requirement line"])

    def test_rejects_unverified_must_and_blocking_questions_and_bad_verdict(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)
            (folder / "04-compliance.md").write_text(
                "- [CR-1] Must: Follow local rule UNVERIFIED (source: draft, trace: BR-1)\n",
                encoding="utf-8",
            )
            (folder / "open-questions.md").write_text(
                "- [Q-1] blocking: Which countries?\n", encoding="utf-8"
            )
            (folder / "07-readiness-review.md").write_text(
                "GATE: FAIL\n", encoding="utf-8"
            )
            items, struct_errors = cr.structure(folder)
            self.assertEqual(struct_errors, [])
            errors = cr.before_confirmation(items, folder)
            joined = "\n".join(errors)
            self.assertIn("CR-1 is a Must with UNVERIFIED fact", joined)
            self.assertIn("open question Q-1", joined)
            self.assertIn("GATE: PASS", joined)

    def test_badly_written_questions_are_not_silently_ignored(self):
        bad = (
            "- [Q-1] Blocking: who pays?",
            "* [Q-1] blocking: who pays?",
            "  - [Q-1] blocking: who pays?",
            "- [Q-1] **blocking**: who pays?",
            "- **[Q-1]** blocking: who pays?",
            "- [Q1] blocking: who pays?",
            "- [q-1] blocking: who pays?",
            "- Q-1 blocking: who pays?",
            "- [ ] Q-1 who pays?",
            "1. [Q-1] blocking: who pays?",
            "### Q-1 who pays?",
            "| Q-1 | blocking | who pays? |",
            "[Q-1] blocking: who pays?",
            "- blocking: who pays?",
            "- [Q-1] blocking:",
            "- [Q-1] answered: who pays?",
            "- [ Q-1] blocking: who pays?",
            "- (Q-1) blocking: who pays?",
            "Q-1 blocking: who pays?",
            "Q-1: who pays?",
            "**Q-1** (blocking) who pays?",
            "\u2022 [Q-1] blocking: who pays?",
            "\u2013 [Q-1] blocking: who pays?",
            "a) [Q-1] blocking: who pays?",
            "| 1 | Q-1 | blocking | who pays? |",
            "- Question 1 blocking: who pays?",
            "Blocking: who pays?",
        )
        good = (
            "# Open questions",
            "Questions about cost come first.",
            "- [Q-1] answered: Who pays? -> The team (Ada, 2026-12-29)",
            "- [Q-2] non-blocking: Dark mode?",
            "  It depends on Q-1.",
            "Blocking questions stop the gate.",
            "See FAQ 1 for the answered ones.",
        )
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            questions = folder / "open-questions.md"
            for line in bad:
                with self.subTest(line=line):
                    questions.write_text("# Open\n" + line + "\n", encoding="utf-8")
                    self.assertEqual(
                        cr.structure(folder)[1],
                        ["open-questions.md:2 not a valid question line"])
            questions.write_text("\n".join(good) + "\n", encoding="utf-8")
            self.assertEqual(cr.structure(folder)[1], [])

    def test_blocking_question_is_found_after_a_byte_order_mark_or_odd_line_break(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)
            items, _ = cr.structure(folder)
            for before in ("\ufeff", "# Open\x0c", "# Open\x0b", "# Open\u2028"):
                with self.subTest(before=before):
                    (folder / "open-questions.md").write_text(
                        before + "- [Q-1] blocking: who pays?\n", encoding="utf-8")
                    self.assertEqual(cr.question_errors(folder), [])
                    self.assertEqual(
                        cr.before_confirmation(items, folder), ["open question Q-1"])

    def test_must_checks_acceptance_criteria_for_unverified_facts(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)
            prd = folder / "06-prd.md"
            prd.write_text(
                prd.read_text(encoding="utf-8")
                + "  AC: Verify the threshold marked UNVERIFIED.\n"
                + "- [US-2] Should: Review records (source: owner, trace: BR-1)\n"
                + "  AC: Verify the optional threshold marked UNVERIFIED.\n",
                encoding="utf-8",
            )

            items, errors = cr.structure(folder)
            self.assertEqual(errors, [])
            self.assertEqual(
                cr.before_confirmation(items, folder),
                ["06-prd.md:4 US-1 has an AC: line with an UNVERIFIED fact"],
            )

    def test_security_requirements_trace_to_business_compliance_or_risk(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)
            risk = folder / "05-risk.md"
            original = risk.read_text(encoding="utf-8")
            for target in ("BR-1", "CR-1", "RR-1", "US-1"):
                with self.subTest(target=target):
                    risk.write_text(
                        original.replace("trace: RR-1", f"trace: {target}"),
                        encoding="utf-8",
                    )
                    _, errors = cr.structure(folder)
                    expected = (
                        ["05-risk.md:3 SR-1 must trace to BR, CR, or RR; found US-1"]
                        if target == "US-1"
                        else []
                    )
                    self.assertEqual(errors, expected)

    def test_confirmation_validates_schema_and_file_digests(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)

            # Missing confirmation.json
            self.assertEqual(len(cr.confirmation(folder)), 1)

            # Malformed files map (list instead of dict) must not crash
            (folder / "confirmation.json").write_text(
                json.dumps(
                    {
                        "confirmed_by": "Alex",
                        "date": "2026-12-28",
                        "files": ["not-a-dict"],
                    }
                ),
                encoding="utf-8",
            )
            self.assertIn("files map is not readable", cr.confirmation(folder)[0])

            # Missing confirmed_by
            (folder / "confirmation.json").write_text(
                json.dumps({"confirmed_by": "   ", "date": "2026-12-28", "files": {}}),
                encoding="utf-8",
            )
            self.assertIn("missing confirmed_by", cr.confirmation(folder)[0])

            # Valid confirmation passes
            (folder / "confirmation.json").write_text(
                json.dumps(
                    {
                        "confirmed_by": "Alex",
                        "date": "2026-12-28",
                        "files": {n: cr.digest(folder / n) for n in cr.CONFIRMED},
                    }
                ),
                encoding="utf-8",
            )
            self.assertEqual(cr.confirmation(folder), [])

            # Editing a confirmed file invalidates confirmation
            (folder / "03-brd.md").write_text(
                "- [BR-1] Must: Changed scope (source: owner)\n", encoding="utf-8"
            )
            self.assertEqual(
                cr.confirmation(folder), ["03-brd.md changed since it was confirmed"]
            )

    def test_confirm_script_refuses_non_tty(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)
            fake_stdin = io.StringIO("Alex\n")
            with mock.patch.object(sys, "stdin", fake_stdin):
                rc = confirm.main(folder)
            self.assertEqual(rc, 1)
            self.assertFalse((folder / "confirmation.json").exists())

    def test_lite_profile_passes_with_minimal_files_and_locks_profile(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            files = {
                "01-discovery.md": (
                    "# Discovery\n"
                    "- [BR-1] Must: Cut manual triage time by 50% (source: owner)\n"
                ),
                "05-risk.md": (
                    "# Risk and security\n"
                    "- [RR-1] Must: Require confirmation before deleting tickets (source: owner, trace: BR-1)\n"
                    "- [SR-1] Must: Enforce RBAC on admin endpoints (source: OWASP, trace: RR-1)\n"
                ),
                "06-prd.md": (
                    "# PRD\n"
                    "- [US-1] Must: Triage incoming tickets (source: owner, trace: BR-1)\n"
                    "  AC: Given a new ticket, when triaged, then priority is saved.\n"
                ),
                "07-readiness-review.md": "# Review\n\nGATE: PASS\n",
                "open-questions.md": "# Open questions\n",
            }
            for name, content in files.items():
                (folder / name).write_text(content, encoding="utf-8")

            items, errors = cr.structure(folder)
            self.assertEqual(errors, [])
            self.assertEqual(cr.before_confirmation(items, folder, profile="lite"), [])
            # Strict profile fails because 02-market..05-nfr are absent
            self.assertTrue(cr.before_confirmation(items, folder, profile="strict"))

            # Confirm with lite profile via mocked TTY
            fake_stdin = mock.MagicMock()
            fake_stdin.isatty.return_value = True
            with mock.patch.object(sys, "stdin", fake_stdin), mock.patch(
                "builtins.input", return_value="Ada"
            ):
                rc = confirm.main(folder, argv=["--profile", "lite"])
            self.assertEqual(rc, 0)

            saved = json.loads((folder / "confirmation.json").read_text(encoding="utf-8"))
            self.assertEqual(saved["profile"], "lite")
            self.assertIn("US-1", saved["items"])

            # Gate passes with locked lite profile
            self.assertEqual(cr.main(["--gate"], folder=folder), 0)
            # --min-profile standard rejects lite
            self.assertEqual(
                cr.main(["--gate", "--min-profile", "standard"], folder=folder), 1
            )
            # Attempting to override confirmed profile fails
            self.assertEqual(
                cr.main(["--gate", "--profile", "strict"], folder=folder), 1
            )

            # Adding an extra requirement file after confirmation invalidates the gate
            (folder / "04-compliance.md").write_text(
                "- [CR-1] Must: Added after confirmation (source: owner, trace: BR-1)\n",
                encoding="utf-8",
            )
            self.assertEqual(cr.main(["--gate"], folder=folder), 1)

    def test_strict_profile_cannot_be_downgraded_via_cli_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)
            items, _ = cr.structure(folder)
            (folder / "confirmation.json").write_text(
                json.dumps(
                    {
                        "profile": "strict",
                        "confirmed_by": "Ada",
                        "date": "2026-12-28",
                        "files": {n: cr.digest(folder / n) for n in cr.CONFIRMED},
                        "items": cr.item_digests(items),
                    }
                ),
                encoding="utf-8",
            )
            out = io.StringIO()
            with mock.patch("sys.stdout", out):
                rc = cr.main(["--gate", "--profile", "lite"], folder=folder)
            self.assertEqual(rc, 1)
            self.assertIn("cannot override confirmed profile 'strict'", out.getvalue())

    def test_item_diff_and_delta_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = pathlib.Path(tmp)
            write_valid_requirements(folder)
            fake_stdin = mock.MagicMock()
            fake_stdin.isatty.return_value = True
            with mock.patch.object(sys, "stdin", fake_stdin), mock.patch(
                "builtins.input", return_value="Ada"
            ):
                self.assertEqual(confirm.main(folder), 0)

            # Edit US-1 and add SR-2
            prd = folder / "06-prd.md"
            prd.write_text(
                prd.read_text(encoding="utf-8").replace(
                    "Review extracted invoice", "Review extracted invoice totals"
                ),
                encoding="utf-8",
            )
            risk = folder / "05-risk.md"
            risk.write_text(
                risk.read_text(encoding="utf-8")
                + "- [SR-2] Should: Rate-limit upload endpoint (source: OWASP, trace: RR-1)\n",
                encoding="utf-8",
            )

            errors = cr.confirmation(folder)
            joined = "\n".join(errors)
            self.assertIn("06-prd.md changed since it was confirmed", joined)
            self.assertIn("changed: US-1", joined)
            self.assertIn("added: SR-2", joined)

            # Re-confirm via --delta
            out = io.StringIO()
            with mock.patch.object(sys, "stdin", fake_stdin), mock.patch(
                "builtins.input", return_value="Ada"
            ), mock.patch("sys.stdout", out):
                rc = confirm.main(folder, argv=["--delta"])
            self.assertEqual(rc, 0)
            self.assertIn("Changed requirements:", out.getvalue())
            self.assertIn("US-1", out.getvalue())
            self.assertIn("SR-2", out.getvalue())
            self.assertEqual(cr.confirmation(folder), [])


if __name__ == "__main__":
    unittest.main()
