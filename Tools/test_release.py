"""Release gates and archives must keep publishing inputs separate from user files."""
import hashlib
from pathlib import Path
import sys
import tarfile
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prepare_release


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.dist = self.root / "dist"
        self.dist.mkdir(parents=True, exist_ok=True)

        source = self.root / prepare_release.CLI_SOURCE
        source.parent.mkdir(parents=True, exist_ok=True)
        source.write_text('let toolVersion = "0.3.3"\n')
        (self.root / "LICENSE").write_text("license fixture")
        for name in prepare_release.CLI_FILES:
            (self.dist / name).write_text("license fixture" if name == "LICENSE" else "fixture")
        (self.dist / "resign-ipa").chmod(0o755)

    def test_only_matching_stable_version_tags_are_accepted(self):
        for tag in ("main", "v0.3.4", "v0.3.3-beta.1", "v01.3.3", "v0.3.3/other"):
            with self.subTest(tag=tag), self.assertRaises(ValueError):
                prepare_release.package(tag, self.root)
        self.assertFalse((self.root / "dist/release").exists())

    def test_archive_excludes_unexpected_files_and_matches_formula_checksum(self):
        (self.root / "private.p12").write_text("private input")
        (self.dist / "unexpected.p12").write_text("private input")
        output = prepare_release.package("v0.3.3", self.root)
        archive = output / "resign-ipa-0.3.3-macos-universal.tar.gz"
        with tarfile.open(archive) as packaged:
            self.assertFalse(any(".p12" in name for name in packaged.getnames()))
            self.assertTrue(packaged.getmember("resign-ipa").mode & 0o111)
            self.assertEqual(sorted(packaged.getnames()), sorted(prepare_release.CLI_FILES))
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        self.assertIn(digest, (output / "SHA256SUMS").read_text())
        formula_text = (output / "resign-ipa.rb").read_text()
        self.assertIn(digest, formula_text)
        self.assertIn(
            f"https://github.com/{prepare_release.REPO}/releases/download/v0.3.3/resign-ipa-0.3.3-macos-universal.tar.gz",
            formula_text,
        )
        self.assertNotIn("depends_on arch:", formula_text)

    def test_stale_license_in_dist_is_rejected(self):
        (self.dist / "LICENSE").write_text("stale license")
        with self.assertRaisesRegex(ValueError, "current license"):
            prepare_release.package("v0.3.3", self.root)
