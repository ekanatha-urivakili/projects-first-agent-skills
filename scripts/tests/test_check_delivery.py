import contextlib
import io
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

import check_delivery as cd
from test_check_requirements import write_valid_requirements

SKILLS = SCRIPTS_DIR.parent / ".agents/skills"
STORY = (SKILLS / "req-jira-story/template.md").read_text(encoding="utf-8")
API_ROW = (
    "| `POST /v1/signup` | web app | public | Content-Type | email, password "
    "| 202 | 422, 429 |"
)


def ready_story():
    text = re.sub(r"\] Gap: .*", "] Covered: agreed (source: ABC-123)", STORY)
    text = text.replace("<fill: YYYY-MM-DD>", "2026-12-29")
    text = text.replace("<fill: US-1, SR-1, NF-1>", "US-1, SR-1, NF-1")
    text = re.sub(r"\| <fill: POST.*", API_ROW, text)
    text = text.replace("STORY: NOT READY", "STORY: READY")
    return re.sub(r"<fill:[^>]*>", "filled", text)


def plan(stage, signed=False):
    text = (SKILLS / f"ops-release/{stage}-template.md").read_text(encoding="utf-8")
    text = re.sub(r"^Build: .*", "Build: sha256:abc", text, flags=re.M)
    text = re.sub(r"<fill: (ABC-\d+)>", r"\1", text)
    text = text.replace("<fill: pending, passed or failed, with link>", "passed")
    text = re.sub(r"<fill:[^>]*>", "filled", text)
    if signed:
        text = text.replace(
            "|  | pending |  |  |",
            "| Alex | accepted | 2026-12-29 | https://example.com/approval |",
        )
    return text


class CheckDeliveryTests(unittest.TestCase):
    """Uses the shipped templates, filled in, as the valid files."""

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.required = pathlib.Path(tmp.name) / "requirements"
        self.folder = pathlib.Path(tmp.name) / "delivery"
        self.required.mkdir()
        write_valid_requirements(self.required)

    def write(self, name, text):
        path = self.folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    def run_check(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            code = cd.main(list(args), self.folder, self.required)
        return code, out.getvalue()

    def assert_fails(self, message, *args):
        code, out = self.run_check(*args)
        self.assertEqual(code, 1, out)
        self.assertIn(message, out)

    def story(self, old="", new=""):
        text = ready_story()
        self.assertIn(old, text)
        self.write("stories/ABC-123.md", text.replace(old, new, 1) if old else text)

    def release(self, stage, old="", new="", signed=True):
        text = plan(stage, signed)
        self.assertIn(old, text)
        self.write(f"releases/r1-{stage}.md", text.replace(old, new, 1) if old else text)

    def test_optional_when_folder_is_missing(self):
        self.assertEqual(self.run_check()[0], 0)
        self.assert_fails("missing stories/ABC-123.md", "--story", "ABC-123")
        self.assert_fails("missing releases/r1-staging.md", "--release", "r1", "--to", "staging")

    def test_template_has_every_topic_and_is_not_ready(self):
        topics = re.findall(r"^- \[([a-z-]+)\]", STORY, re.M)
        self.assertEqual(sorted(topics), sorted(cd.TOPICS + cd.OPTIONAL_TOPICS))
        self.write("stories/ABC-123.md", STORY)
        self.assertEqual(self.run_check()[0], 0, self.run_check()[1])
        self.assert_fails("ABC-123 is not READY", "--story", "ABC-123")

    def test_example_is_well_formed_and_not_ready(self):
        example = (SKILLS / "req-jira-story/example.md").read_text(encoding="utf-8")
        self.write("stories/ONB-42.md", example)
        self.assertEqual(self.run_check()[0], 0, self.run_check()[1])
        self.write("stories/ONB-42.md", example.replace("STORY: NOT READY", "STORY: READY"))
        self.assert_fails("ONB-42.md is READY with a Gap in mfa")

    def test_ready_story_passes(self):
        self.story()
        code, out = self.run_check("--story", "ABC-123")
        self.assertEqual(code, 0, out)

    def test_ready_story_is_checked_without_options(self):
        cases = {
            "READY with a Gap in mfa": (
                "- [mfa] Covered: agreed (source: ABC-123)", "- [mfa] Gap: which? (Q-1)"),
            "READY without topic mfa": ("- [mfa] Covered: agreed (source: ABC-123)\n", ""),
            "roles is Covered with no source": (
                "- [roles] Covered: agreed (source: ABC-123)", "- [roles] Covered: agreed"),
            "security always applies": (
                "- [security] Covered: agreed (source: ABC-123)", "- [security] N/A: internal"),
            "headers can't be Planned": (
                "- [headers] Covered: agreed (source: ABC-123)", "- [headers] Planned: later"),
            "duplicate topic mfa": ("- [mfa]", "- [mfa] N/A: x\n- [mfa]"),
            "not a valid topic line": ("- [mfa] Covered:", "- [mfa] covered:"),
            "unknown topic colour": ("- [mfa]", "- [colour]"),
            "names US-9": ("US-1, SR-1", "US-1, US-9"),
            "no US id": ("US-1, SR-1", "SR-1"),
            "UNVERIFIED fact": ("agreed", "UNVERIFIED"),
            "needs one line: Jira: ABC-123": ("Jira: ABC-123", "Jira: ABC-999"),
            "exactly one line: STORY": ("STORY: READY", "Ready!"),
            "has no row in the API table": (API_ROW, ""),
            "has no success status code": ("| 202 |", "| ok |"),
            "has no 4xx status code": ("422, 429", "500"),
            "has an empty headers": ("| Content-Type |", "|  |"),
            "HTTP method and a path": ("`POST /v1/signup`", "signup"),
        }
        for message, (old, new) in cases.items():
            with self.subTest(message):
                self.story(old, new)
                self.assert_fails(message)

    def test_no_endpoints_needs_no_api_table(self):
        text = ready_story().replace(API_ROW, "").replace(
            "- [endpoints] Covered: agreed (source: ABC-123)", "- [endpoints] N/A: screen only")
        self.write("stories/ABC-123.md", text)
        self.assertEqual(self.run_check("--story", "ABC-123")[0], 0)

    def test_real_email_address_is_refused_and_not_printed(self):
        self.story("agreed", "ask jo@company.co.uk")
        self.assert_fails("has an email address")
        self.assertNotIn("jo@", self.run_check()[1])
        self.story("agreed", "send user@example.com")
        self.assertEqual(self.run_check()[0], 0)

    def test_staging_plan_passes_before_sign_off(self):
        self.release("staging", signed=False)
        code, out = self.run_check("--release", "r1", "--to", "staging")
        self.assertEqual(code, 0, out)

    def test_staging_plan_problems(self):
        cases = {
            "'Rollback' is missing or empty": ("## Rollback\nfilled", "## Rollback\n"),
            "still has a <fill:": ("## Rollback\nfilled", "## Rollback\n<fill: x>"),
            "is not a Jira key": ("| ABC-123 |", "| todo |"),
            "is Major": ("| Low |", "| Major |"),
            "severity must be": ("| Low |", "| minor |"),
            "write 'stored in <place>' only": ("| no | filled |", "| yes | hunter2 |"),
            "yes or no under Secret": ("| no | filled |", "| maybe | filled |"),
            "has an email address": ("## Rollback\nfilled", "## Rollback\nme@corp.io"),
            "needs one line: Build": ("Build: sha256:abc", ""),
        }
        for message, (old, new) in cases.items():
            with self.subTest(message):
                self.release("staging", old, new)
                self.assert_fails(message, "--release", "r1", "--to", "staging")
                self.assertNotIn(
                    "hunter2", self.run_check("--release", "r1", "--to", "staging")[1])

    def test_no_known_issues_needs_a_reason(self):
        text = plan("staging")
        start = text.index("## Known issues")
        end = text.index("## Sign-offs")
        args = ("--release", "r1", "--to", "staging")
        self.write("releases/r1-staging.md",
                   text[:start] + "## Known issues\nNone: checked with QA\n\n" + text[end:])
        self.assertEqual(self.run_check(*args)[0], 0, self.run_check(*args)[1])
        self.write("releases/r1-staging.md",
                   text[:start] + "## Known issues\nnothing\n\n" + text[end:])
        self.assert_fails("no 'None: reason' line", *args)

    def test_regression_tests_cannot_be_skipped_with_a_reason(self):
        table = "| Test | Expected | Result |\n|---|---|---|\n| filled | filled | passed |"
        self.release("staging", f"## Regression tests\n{table}", "## Regression tests\nNone: no time")
        self.assert_fails(
            "'Regression tests' has no table row", "--release", "r1", "--to", "staging")

    def test_release_with_unready_story_fails(self):
        self.write("stories/ABC-123.md", STORY)
        self.release("staging")
        self.assert_fails("whose story is not READY", "--release", "r1", "--to", "staging")
        # Multiple keys in one Tickets cell are all validated.
        self.story()
        self.write("stories/ABC-999.md", STORY.replace("ABC-123", "ABC-999"))
        self.release("staging", "| ABC-123 |", "| ABC-123, ABC-999 |")
        self.assert_fails("includes ABC-999, whose story is not READY", "--release", "r1", "--to", "staging")

    def test_production_passes_when_everyone_accepted(self):
        self.release("staging")
        self.release("production")
        code, out = self.run_check("--release", "r1", "--to", "production")
        self.assertEqual(code, 0, out)

    def test_production_problems(self):
        args = ("--release", "r1", "--to", "production")
        accepted = "| Alex | accepted | 2026-12-29 | https://example.com/approval |"
        self.release("staging")
        self.assert_fails("missing releases/r1-production.md", *args)
        cases = {
            "Customer success is 'pending'": (
                f"| Customer success {accepted}", "| Customer success |  | pending |  |  |"),
            "no Operations sign-off": (f"| Operations {accepted}\n", ""),
            "sign-off row has no role": (
                f"| Operations {accepted}", f"| Operations {accepted}\n|  {accepted}"),
            "no link to the person's approval": ("https://example.com/approval", "yes"),
            "no YYYY-MM-DD date": ("2026-12-29", "today"),
            "has no name": ("| Alex |", "|  |"),
            "different Build": ("Build: sha256:abc", "Build: sha256:def"),
            "tickets not in staging: ABC-777": ("| ABC-123 |", "| ABC-777 |"),
        }
        for message, (old, new) in cases.items():
            with self.subTest(message):
                self.release("production", old, new)
                self.assert_fails(message, *args)
        self.release("production")
        self.release("staging", signed=False)
        self.assert_fails("r1-staging.md sign-off QA is 'pending'", *args)
        self.release("staging", "| passed |", "| pending |")
        self.assert_fails("must be passed", *args)
        self.release("staging", "| passed |", "| failed, ABC-999 |")
        self.assert_fails("listed under Known issues", *args)
        self.release("staging", "| passed |", "| failed, ABC-124 |")
        self.assertEqual(self.run_check(*args)[0], 0, self.run_check(*args)[1])

    def test_bad_arguments(self):
        for args in (["--nope"], ["--story"], ["--story", "../x"], ["--release", "r1"],
                     ["--release", "../r1", "--to", "staging"],
                     ["--release", "r1", "--to", "moon"]):
            with self.subTest(args):
                self.assertEqual(self.run_check(*args)[0], 2)


if __name__ == "__main__":
    unittest.main()
