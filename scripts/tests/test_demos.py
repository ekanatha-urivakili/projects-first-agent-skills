"""Keep docs/demos/ valid and honest. Only for this repository: the installer skips this file."""
import datetime
import io
import pathlib
import re
import struct
import sys
import tempfile
import unittest
import urllib.parse
import zlib
from unittest import mock

SCRIPTS_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import check_delivery as delivery
import check_design as design
import check_release as release
import check_requirements as requirements
import install as installer

ROOT = SCRIPTS_DIR.parent
DEMOS = ROOT / "docs" / "demos"
TODAY = datetime.date(2026, 12, 29)
RELEASES = {"lite": "1.0.0", "standard": "2027.01", "strict": "2027.02"}
LINK = re.compile(r"\]\(([^)\s]+)\)|(?:src|href)=\"([^\"]+)\"")
# What only people and real test runs can supply. Any other message is a mistake in a demo.
PENDING = re.compile(
    r"is 'pending', not accepted$"
    r"|must be passed, or failed with a Jira key"
    r"|^resilience\.md drill \w+ has (not passed|no link to evidence|no past YYYY-MM-DD date)"
    r"|test evidence PH-\d+ has (not passed|no link to the test run)$"
)

EVIDENCE = (
    "Sign-offs", "Test evidence", "Regression tests", "Edge cases", "Drills", "Manual results",
)


def drawio_source(png):
    """The draw.io XML that draw.io stores in a compressed text chunk of the PNG."""
    at = 8
    while at < len(png):
        size, kind = struct.unpack(">I4s", png[at:at + 8])
        key, _, value = png[at + 8:at + 8 + size].partition(b"\0")
        if kind == b"zTXt" and key in (b"mxGraphModel", b"mxfile"):
            text = zlib.decompress(value[1:]).decode("utf-8")
            return urllib.parse.unquote(text)
        at += size + 12
    return ""


@unittest.skipUnless(DEMOS.exists(), "no demos in this repository")
class DemoTests(unittest.TestCase):
    def each(self):
        for profile, name in RELEASES.items():
            folder = DEMOS / profile
            required, errors = requirements.structure(folder / "requirements")
            self.assertEqual(errors, [], profile)
            yield profile, name, folder, required

    def test_requirements_and_design_are_ready_for_a_person(self):
        for profile, _, folder, required in self.each():
            needed = folder / "requirements"
            self.assertEqual(
                requirements.before_confirmation(required, needed, profile=profile), [])
            items, skipped, errors = design.structure(folder / "design", required)
            errors += design.ready(
                folder / "design", items, skipped, required, needed, profile=profile)
            self.assertEqual(errors, [])

    def test_no_demo_contains_a_confirmation(self):
        self.assertEqual(list(DEMOS.rglob("confirmation.json")), [])

    def test_stories_are_ready(self):
        for _, _, folder, required in self.each():
            stories = list((folder / "delivery" / "stories").glob("*.md"))
            self.assertTrue(stories)
            for path in stories:
                with mock.patch("sys.stdout", io.StringIO()):
                    result = delivery.main(
                        ["--story", path.stem], folder / "delivery", folder / "requirements")
                self.assertEqual(result, 0)

    def test_staging_plans_are_complete(self):
        for profile, name, folder, required in self.each():
            if profile != "lite":
                self.assertEqual(
                    delivery.check_release(folder / "delivery", name, "staging", required), [])

    def test_production_waits_only_for_people(self):
        for profile, name, folder, required in self.each():
            ops, errors = folder / "ops", []
            self.assertEqual(release.always_errors(ops, required), [])
            for wanted in release.PROFILE_FILES[profile]:
                errors += release.file_errors(ops, wanted, required, TODAY)
            if profile == "lite":
                errors += release.record_errors(
                    ops / "releases" / f"{name}.md", profile, required, TODAY)
            else:
                errors += delivery.check_release(
                    folder / "delivery", name, "production", required)
            self.assertTrue(errors, "a demo must not claim that a release was approved")
            self.assertEqual([e for e in errors if not PENDING.search(e)], [])

    def test_no_result_or_decision_is_invented(self):
        for path in DEMOS.rglob("*.md"):
            for section, lines in delivery.sections(path).items():
                for _, row in delivery.tables(lines):
                    if section in EVIDENCE:
                        found = row.get("decision", row.get("result"))
                        with self.subTest(file=str(path.relative_to(ROOT)), section=section):
                            self.assertEqual(found, "pending")

    def test_links_to_files_work(self):
        for path in [ROOT / "README.md", *DEMOS.rglob("*.md")]:
            for match in LINK.finditer(path.read_text(encoding="utf-8")):
                target = (match[1] or match[2]).split("#")[0]
                if target and not re.match(r"[a-z]+:", target):
                    with self.subTest(file=str(path.relative_to(ROOT)), link=target):
                        self.assertTrue((path.parent / target).exists())

    def test_a_copied_demo_keeps_its_links(self):
        for profile in RELEASES:
            for path in (DEMOS / profile).rglob("*.md"):
                for match in LINK.finditer(path.read_text(encoding="utf-8")):
                    target = (match[1] or match[2]).split("#")[0]
                    if target and not re.match(r"[a-z]+:", target):
                        with self.subTest(file=str(path.relative_to(ROOT)), link=target):
                            self.assertIn(
                                DEMOS / profile, (path.parent / target).resolve().parents)

    def test_the_installer_skips_this_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = pathlib.Path(tmp)
            with mock.patch("sys.stdout", io.StringIO()):
                self.assertEqual(installer.main(["--target", tmp]), 0)
            self.assertTrue((target / "scripts/tests/test_install.py").exists())
            for name in installer.KIT_ONLY:
                self.assertTrue((ROOT / name).exists())
                self.assertFalse((target / name).exists())
                self.assertNotIn(name, (target / installer.MANIFEST).read_text(encoding="utf-8"))

    def test_diagrams_can_be_edited(self):
        diagrams = list(DEMOS.rglob("*.drawio.png"))
        self.assertTrue(diagrams)
        for path in diagrams:
            with self.subTest(diagram=path.name):
                self.assertIn("mxCell", drawio_source(path.read_bytes()))


if __name__ == "__main__":
    unittest.main()
