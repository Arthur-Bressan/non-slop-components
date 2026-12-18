import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class ReleaseNotesTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.manifest = self.root / ".claude-plugin" / "plugin.json"
        self.manifest.parent.mkdir()
        self.script = self.root / ".github" / "scripts" / "release_notes.py"
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(Path(__file__).with_name("release_notes.py"), self.script)
        self.set_version("0.1.0")
        self.changelog("## [Unreleased]\n\nNope\n\n## [0.1.0] - 2026-12-18\n\n- Tested notes.\n")

    def set_version(self, version):
        self.manifest.write_text(json.dumps({"version": version}), encoding="utf-8")

    def changelog(self, text):
        (self.root / "CHANGELOG.md").write_text(text, encoding="utf-8")

    def run_notes(self, tag):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(self.script), tag],
            capture_output=True, text=True, encoding="utf-8", cwd=self.root,
            timeout=10,
        )

    def assert_rejected(self, result, message):
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(message, result.stderr)
        self.assertEqual(result.stdout, "")

    def test_matching_tag_outputs_only_its_notes(self):
        result = self.run_notes("v0.1.0")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "- Tested notes.\n")

    def test_tag_different_from_plugin_version_fails(self):
        self.set_version("0.2.0")
        self.assert_rejected(self.run_notes("v0.1.0"), "does not match")

    def test_missing_manifest_fails(self):
        self.manifest.unlink()
        self.assert_rejected(self.run_notes("v0.1.0"), "plugin.json")

    def test_invalid_manifest_fails(self):
        self.manifest.write_text("{ invalid", encoding="utf-8")
        self.assert_rejected(self.run_notes("v0.1.0"), "plugin.json")

    def test_missing_release_notes_fails(self):
        self.changelog("## [Unreleased]\n\n- Work in progress.\n")
        self.assert_rejected(self.run_notes("v0.1.0"), "has no")

    def test_empty_release_notes_fail(self):
        self.changelog("## [0.1.0]\n\n## [0.0.1]\n\n- Not these notes.\n")
        self.assert_rejected(self.run_notes("v0.1.0"), "is empty")

    def test_non_semver_tags_fail(self):
        for tag in ("0.1.0", "v01.1.0", "v0.1.0-01", "v0.1.0-rc..1", "v0.1.0+build."):
            with self.subTest(tag=tag):
                self.assert_rejected(self.run_notes(tag), "not strict SemVer")

    def test_prerelease_can_have_its_own_notes(self):
        self.set_version("0.1.0-rc.1")
        self.changelog("## [0.1.0-rc.1]\n\n- Candidate only.\n")
        result = self.run_notes("v0.1.0-rc.1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, "- Candidate only.\n")


if __name__ == "__main__":
    unittest.main()
