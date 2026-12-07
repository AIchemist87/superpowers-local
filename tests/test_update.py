import runpy
import shutil
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
updater = runpy.run_path(str(ROOT / "update-superpowers"))
builder = runpy.run_path(str(ROOT / "build.py"))


class PackageTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.candidate = Path(tmp.name)
        shutil.copytree(ROOT / "plugins", self.candidate / "plugins")

    def test_current_edition(self):
        updater["audit"](self.candidate, builder, previous=ROOT)

    def test_nested_skill_is_rejected(self):
        extra = self.candidate / "plugins/codex/superpowers/skills/writing-plans/examples/SKILL.md"
        extra.parent.mkdir()
        extra.write_text("---\nname: executing-plans\n---\n")
        with self.assertRaisesRegex(ValueError, "inventory"):
            updater["audit"](self.candidate, builder)

    def test_new_inline_requirement_is_rejected(self):
        guide = self.candidate / "plugins/codex/superpowers/skills/writing-plans/SKILL.md"
        with guide.open("a") as f:
            f.write("\nDispatch a fresh subagent after each task.\n")
        with self.assertRaisesRegex(ValueError, "workflow"):
            updater["audit"](self.candidate, builder, previous=ROOT)


class SimulatedClient:
    def __init__(self, name, current, fail=None):
        self.name = name
        self.tag = current
        self.fail = fail
        self.changes = []

    def pin(self):
        return self.tag

    def matches(self, tag, release):
        return self.tag == tag

    def install(self, tag):
        self.changes.append(tag)
        self.tag = None
        if tag == self.fail:
            raise RuntimeError("install failed after removing registration")
        self.tag = tag


class InstallTests(unittest.TestCase):
    def test_failure_restores_both_prior_pins_and_retry_converges(self):
        codex = SimulatedClient("codex", "old-codex")
        claude = SimulatedClient("claude", "old-claude", fail="new")
        with self.assertRaisesRegex(RuntimeError, "install failed"):
            updater["switch"]([codex, claude], "new", Path("."))
        self.assertEqual((codex.tag, claude.tag), ("old-codex", "old-claude"))

        claude.fail = None
        updater["switch"]([codex, claude], "new", Path("."))
        updater["switch"]([codex, claude], "new", Path("."))
        self.assertEqual(codex.changes, ["new", "old-codex", "new"])
        self.assertEqual(claude.changes, ["new", "old-claude", "new"])


if __name__ == "__main__":
    unittest.main()
