"""Testy instalacji w katalogach tymczasowych, bez uruchamiania OpenCode."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
POWERSHELL = shutil.which("pwsh") or shutil.which("powershell")


def files(root):
    return {p.relative_to(root).as_posix(): p.read_bytes()
            for p in root.rglob("*") if p.is_file()}


class InstallerTests:
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="toolbox-test-")
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.project = self.base / "Gra ze spacjami [PL]"
        self.project.mkdir()
        self.home = self.base / "home"
        self.global_config = self.home / ".config" / "opencode"
        self.global_config.mkdir(parents=True)
        (self.global_config / "sentinel.txt").write_text("nie zmieniaj", encoding="utf-8")
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        XDG_CONFIG_HOME=str(self.home / ".config"))
        self.global_before = files(self.home)

    def tearDown(self):
        self.assertEqual(files(self.home), self.global_before)

    def run_installer(self, *args, ok=True, source=ROOT):
        result = subprocess.run(
            [*self.command, str(source / self.script), *map(str, args)],
            cwd=self.base, env=self.env, capture_output=True, text=True,
            errors="replace", timeout=30,
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_install_relative_path_with_spaces_and_brackets(self):
        self.run_installer("--projekt", self.project.name)
        self.assertEqual(files(self.project / ".opencode"), files(ROOT / ".opencode"))

    def test_repeat_preserves_custom_files_and_whole_skill(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        (dest / "agents" / "localizer.md").write_text("moje zmiany", encoding="utf-8")
        (dest / "skills" / "game-recon" / "SKILL.md").unlink()
        (dest / "skills" / "game-recon" / "notatki.txt").write_text("notatki")
        (dest / "opencode.jsonc").write_text('{"model":"custom/model"}')
        (self.project / "AGENTS.md").write_text("moje instrukcje")
        before = files(self.project)
        self.run_installer("--projekt", self.project)
        self.assertEqual(files(self.project), before)

    def test_help_does_not_install(self):
        self.run_installer("--help")
        self.run_installer("-h")
        self.assertEqual(list(self.project.iterdir()), [])

    def test_invalid_arguments_do_not_install(self):
        for args in [(), (str(self.project),), ("--projekt",),
                     ("--projekt", ""), ("--wrong", str(self.project)),
                     ("-ConfigDir", str(self.project)),
                     ("--projekt", str(self.project), "extra"),
                     ("--projekt", str(self.project), "--projekt", str(self.project))]:
            with self.subTest(args=args):
                self.run_installer(*args, ok=False)
        self.assertEqual(list(self.project.iterdir()), [])

    def test_missing_project_is_not_created(self):
        missing = self.base / "nie istnieje"
        self.run_installer("--projekt", missing, ok=False)
        self.assertFalse(missing.exists())

    def test_project_cannot_be_file(self):
        target = self.base / "plik"
        target.write_text("zachowaj")
        self.run_installer("--projekt", target, ok=False)
        self.assertEqual(target.read_text(), "zachowaj")

    def test_directory_conflict_is_detected_before_copying(self):
        dest = self.project / ".opencode"
        dest.mkdir()
        (dest / "skills").write_text("zachowaj")
        before = files(self.project)
        self.run_installer("--projekt", self.project, ok=False)
        self.assertEqual(files(self.project), before)
        self.assertFalse((dest / "agents").exists())

    def test_opencode_cannot_be_file(self):
        dest = self.project / ".opencode"
        dest.write_text("zachowaj")
        self.run_installer("--projekt", self.project, ok=False)
        self.assertEqual(dest.read_text(), "zachowaj")

    def make_link(self, link, target, directory=False):
        try:
            link.symlink_to(target, target_is_directory=directory)
        except (OSError, NotImplementedError) as error:
            self.skipTest(f"Dowiązania niedostępne: {error}")

    def test_opencode_symlink_is_rejected(self):
        self.make_link(self.project / ".opencode", self.global_config, directory=True)
        self.run_installer("--projekt", self.project, ok=False)

    def test_section_symlink_is_rejected(self):
        dest = self.project / ".opencode"
        dest.mkdir()
        self.make_link(dest / "skills", self.global_config, directory=True)
        self.run_installer("--projekt", self.project, ok=False)
        self.assertFalse((dest / "agents").exists())

    def test_dangling_item_symlink_is_preserved(self):
        dest = self.project / ".opencode" / "agents"
        dest.mkdir(parents=True)
        target = self.global_config / "missing.md"
        link = dest / "localizer.md"
        self.make_link(link, target)
        self.run_installer("--projekt", self.project)
        self.assertTrue(link.is_symlink())
        self.assertFalse(target.exists())

    def test_incomplete_bundle_fails_before_writing(self):
        source = self.base / "niepelna paczka"
        source.mkdir()
        shutil.copy2(ROOT / self.script, source / self.script)
        (source / ".opencode" / "agents").mkdir(parents=True)
        self.run_installer("--projekt", self.project, source=source, ok=False)
        self.assertFalse((self.project / ".opencode").exists())


@unittest.skipUnless(shutil.which("sh"), "Brak sh")
class ShellTests(InstallerTests, unittest.TestCase):
    command = [shutil.which("sh")]
    script = "INSTALUJ-TOOLBOX.sh"


@unittest.skipUnless(POWERSHELL, "Brak PowerShell")
class PowerShellTests(InstallerTests, unittest.TestCase):
    command = [POWERSHELL, "-NoProfile", "-ExecutionPolicy", "Bypass", "-File"]
    script = "INSTALUJ-TOOLBOX.ps1"


if __name__ == "__main__":
    unittest.main()
