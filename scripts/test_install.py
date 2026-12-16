"""Exercise installation in temporary projects, never in a live project."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

INSTALLER = Path(__file__).with_name("install.py")


class InstallationTests(unittest.TestCase):
    def run_install(self, target, *args):
        return subprocess.run([sys.executable, str(INSTALLER), "--project", str(target), *args], capture_output=True, text=True)

    def snapshot(self, target):
        return {str(p.relative_to(target)): p.read_bytes() for p in target.rglob("*") if p.is_file()}

    def test_install_preserves_existing_files_and_is_idempotent(self):
        with tempfile.TemporaryDirectory(prefix="enhanced-convention-") as tmp:
            target = Path(tmp) / "Project with spaces"
            target.mkdir()
            original = "# Existing rules\r\nKeep these.\r\n".encode()
            (target / "AGENTS.md").write_bytes(original)
            (target / "CONTRIBUTING.md").write_text("Existing policy", encoding="utf-8")
            before = self.snapshot(target)
            self.assertEqual(self.run_install(target, "--dry-run").returncode, 0)
            self.assertEqual(self.snapshot(target), before)
            result = self.run_install(target)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((target / "AGENTS.md").read_bytes().startswith(original))
            self.assertEqual((target / "CONTRIBUTING.md").read_text(), "Existing policy")
            self.assertTrue((target / ".agents/skills/enhanced-convention/SKILL.md").exists())
            self.assertTrue((target / "docs/enhanced-convention.md").exists())
            installed = self.snapshot(target)
            self.assertEqual(self.run_install(target).returncode, 0)
            self.assertEqual(self.snapshot(target), installed)

    def test_conflict_leaves_everything_untouched(self):
        with tempfile.TemporaryDirectory(prefix="enhanced-convention-") as tmp:
            target = Path(tmp)
            (target / "docs").mkdir()
            (target / "docs/enhanced-convention.md").write_text("Customized policy")
            before = self.snapshot(target)
            self.assertNotEqual(self.run_install(target).returncode, 0)
            self.assertEqual(self.snapshot(target), before)

    def test_empty_project_and_modified_agent_block(self):
        with tempfile.TemporaryDirectory(prefix="enhanced-convention-") as tmp:
            target = Path(tmp)
            self.assertEqual(self.run_install(target).returncode, 0)
            agents = target / "AGENTS.md"
            agents.write_text(agents.read_text(encoding="utf-8").replace("## Enhanced Convention", "## Customized"), encoding="utf-8")
            before = self.snapshot(target)
            self.assertNotEqual(self.run_install(target).returncode, 0)
            self.assertEqual(self.snapshot(target), before)


if __name__ == "__main__":
    unittest.main()
