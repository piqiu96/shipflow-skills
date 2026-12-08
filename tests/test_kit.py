#!/usr/bin/env python3
"""Unit tests for shipflow-skills verification and installer scripts."""

from __future__ import annotations

import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import install, verify_kit


class VerifyKitTests(unittest.TestCase):
    def test_repository_passes_verification(self) -> None:
        errors, count = verify_kit.verify_repository(ROOT)
        self.assertEqual(errors, [])
        self.assertEqual(count, 8)

    def test_detects_missing_reference_and_local_path_leak(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            fake_root = Path(tmp)
            skill_dir = fake_root / "skills" / "flow-demo"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\n"
                "name: flow-demo\n"
                "description: demo skill\n"
                "---\n\n"
                "See [missing](references/not-there.md) and /Users/alice/secret/repo.\n",
                encoding="utf-8",
            )
            errors, count = verify_kit.verify_repository(fake_root)
            self.assertEqual(count, 1)
            self.assertTrue(any("missing skill package resource" in e for e in errors))
            self.assertTrue(any("hardcoded local user path" in e for e in errors))


class InstallerTests(unittest.TestCase):
    def test_symlink_install_check_uninstall_preserves_custom_skill(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "skills"
            custom = dest / "my-custom-skill"
            custom.mkdir(parents=True)
            (custom / "SKILL.md").write_text("---\nname: my-custom-skill\ndescription: custom\n---\n", encoding="utf-8")

            errs = install.install_to_dest(ROOT, dest, mode="symlink", force=False, prune=True, dry_run=False)
            self.assertEqual(errs, [])
            self.assertEqual(install.check_dest(ROOT, dest), [])
            self.assertTrue((dest / "flow-init").is_symlink())

            removed = install.uninstall_from_dest(ROOT, dest, dry_run=False)
            self.assertEqual(removed, 8)
            self.assertFalse((dest / "flow-init").exists())
            self.assertTrue(custom.is_dir())

    def test_copy_install_detects_drift_and_blocks_unmanaged_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "skills"
            unmanaged = dest / "flow-init"
            unmanaged.mkdir(parents=True)
            (unmanaged / "SKILL.md").write_text("custom unmanaged content", encoding="utf-8")

            errs = install.install_to_dest(ROOT, dest, mode="copy", force=False, prune=False, dry_run=False)
            self.assertTrue(any("not managed by shipflow-skills" in e for e in errs))

            errs = install.install_to_dest(ROOT, dest, mode="copy", force=True, prune=False, dry_run=False)
            self.assertEqual(errs, [])
            self.assertEqual(install.check_dest(ROOT, dest), [])

            # Introduce drift in copied file and confirm check catches it.
            (dest / "flow-init" / "SKILL.md").write_text("drifted", encoding="utf-8")
            drift_errors = install.check_dest(ROOT, dest)
            self.assertTrue(any("drifted" in e for e in drift_errors))

            # Clean uninstall removes managed copied directories.
            shutil.rmtree(dest / "flow-debug")
            removed = install.uninstall_from_dest(ROOT, dest, dry_run=False)
            self.assertEqual(removed, 7)


if __name__ == "__main__":
    unittest.main()
