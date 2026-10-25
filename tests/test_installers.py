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

    def run_installer(self, *args, ok=True, source=ROOT, input_text=""):
        result = subprocess.run(
            [*self.command, str(source / self.script), *map(str, args)],
            cwd=self.base, env=self.env, capture_output=True, text=True,
            errors="replace", timeout=30, input=input_text,
        )
        if ok:
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, result.stdout + result.stderr)
        return result

    def test_install_relative_path_with_spaces_and_brackets(self):
        self.run_installer("--projekt", self.project.name)
        installed = files(self.project / ".opencode")
        pointer = installed.pop("TOOLBOXSPOLSZCZEN.txt")
        self.assertEqual(pointer.decode("utf-8").strip(), str(ROOT.resolve()))
        self.assertNotIn("PROJEKTSPOLSZCZENAI.txt", installed)
        self.assertEqual(installed, files(ROOT / ".opencode"))

    def test_installer_lists_actual_project_commands(self):
        first = self.run_installer("--projekt", self.project)
        actual = sorted(p.stem for p in (self.project / ".opencode/commands").glob("*.md"))
        for name in actual:
            self.assertIn("/" + name, first.stdout)
        self.assertIn("/spolszcz-migruj-bepinex", first.stdout)
        self.assertIn("Komendy:", first.stdout)

        custom = self.project / ".opencode/commands/moja-komenda.md"
        custom.write_text("description: Moja komenda", encoding="utf-8")
        second = self.run_installer("--projekt", self.project, "--aktualizuj")
        self.assertIn("/moja-komenda", second.stdout)
        self.assertIn("/spolszcz-migruj-bepinex", second.stdout)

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
                     ("--aktualizuj", "--projekt", str(self.project)),
                     ("--projekt", str(self.project), "--aktualizuj", "--aktualizuj"),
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

    def bundle(self):
        source = self.base / "Toolbox ze spacjami [PL]"
        shutil.copytree(ROOT / ".opencode", source / ".opencode")
        shutil.copy2(ROOT / self.script, source / self.script)
        return source

    def test_update_backups_changes_and_preserves_knowledge_and_custom_files(self):
        source = self.bundle()
        self.run_installer("--projekt", self.project, source=source)
        dest = self.project / ".opencode"
        old_agent = b"moj agent"
        old_skill = b"moj skill"
        (dest / "agents/localizer.md").write_bytes(old_agent)
        (dest / "skills/translate/SKILL.md").write_bytes(old_skill)
        notes = dest / "skills/game-recon/references/engines"
        (notes / "unity.md").write_text("moje doswiadczenia")
        (notes / "cases/local.md").write_text("moj przypadek")
        (dest / "skills/translate/notatki.txt").write_text("zostaw")
        (dest / "skills/font-check/SKILL.md").unlink()
        (source / ".opencode/skills/translate/.hidden").write_text("ukryty")
        (source / ".opencode/skills/game-recon/references/engines/cases/new.md").write_text("nowy")
        self.run_installer("--projekt", self.project, "--aktualizuj", source=source)
        backups = list(dest.glob("toolbox-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(files(backups[0]), {
            "agents/localizer.md": old_agent, "skills/translate/SKILL.md": old_skill,
        })
        for name in ("agents/localizer.md", "skills/translate/SKILL.md", "skills/font-check/SKILL.md"):
            self.assertEqual((dest / name).read_bytes(), (source / ".opencode" / name).read_bytes())
        self.assertEqual((notes / "unity.md").read_text(), "moje doswiadczenia")
        self.assertEqual((notes / "cases/local.md").read_text(), "moj przypadek")
        self.assertEqual((notes / "cases/new.md").read_text(), "nowy")
        self.assertEqual((dest / "skills/translate/.hidden").read_text(), "ukryty")
        self.assertEqual((dest / "skills/translate/notatki.txt").read_text(), "zostaw")
        before = files(self.project)
        self.run_installer("--projekt", self.project, "--aktualizuj", source=source)
        self.assertEqual(files(self.project), before)
        self.assertEqual(list(dest.glob("toolbox-backup-*")), backups)

    def test_unchanged_update_does_not_create_backup(self):
        self.run_installer("--projekt", self.project)
        before = files(self.project)
        self.run_installer("--projekt", self.project, "--aktualizuj")
        self.assertEqual(files(self.project), before)
        self.assertEqual(list((self.project / ".opencode").glob("toolbox-backup-*")), [])

    def test_update_can_install_fresh_project(self):
        self.run_installer("--projekt", self.project, "--aktualizuj")
        installed = files(self.project / ".opencode")
        installed.pop("TOOLBOXSPOLSZCZEN.txt")
        self.assertEqual(installed, files(ROOT / ".opencode"))
        self.assertEqual(list((self.project / ".opencode").glob("toolbox-backup-*")), [])

    def test_old_install_without_pointer_can_be_updated(self):
        self.run_installer("--projekt", self.project)
        pointer = self.project / ".opencode/TOOLBOXSPOLSZCZEN.txt"
        pointer.unlink()
        self.run_installer("--projekt", self.project, "--aktualizuj")
        self.assertEqual(pointer.read_text(encoding="utf-8").strip(), str(ROOT.resolve()))

    def test_legacy_migration_preserves_exact_bytes_and_adds_new_pointer(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        (dest / "TOOLBOXSPOLSZCZEN.txt").unlink()
        legacy = dest / "PROJEKTSPOLSZCZENAI.txt"
        content = str(ROOT.resolve()).encode() + b"\r\nlocal note\r\n"
        legacy.write_bytes(content)
        self.run_installer("--projekt", self.project, "--aktualizuj")
        self.assertEqual(legacy.read_bytes(), content)
        self.assertEqual((dest / "TOOLBOXSPOLSZCZEN.txt").read_bytes(),
                         str(ROOT.resolve()).encode() + b"\n")
        self.assertEqual(list(dest.glob("toolbox-backup-*")), [])

    def test_two_conflicting_pointers_require_one_confirmation_and_two_backups(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        new = dest / "TOOLBOXSPOLSZCZEN.txt"
        old = dest / "PROJEKTSPOLSZCZENAI.txt"
        new_before = b"/foreign/new\n"
        old_before = b"/foreign/old\r\nnotes\r\n"
        new.write_bytes(new_before)
        old.write_bytes(old_before)
        before = files(self.project)
        for args, answer in (((), "t\n"), (("--aktualizuj",), ""),
                             (("--aktualizuj",), "n\n")):
            result = self.run_installer("--projekt", self.project, *args,
                                        input_text=answer, ok=False)
            self.assertEqual(files(self.project), before)
            self.assertEqual(result.stdout.count("[t/N]"), int(bool(args)))
        result = self.run_installer("--projekt", self.project, "--aktualizuj", input_text="t\n")
        self.assertEqual(result.stdout.count("[t/N]"), 1)
        self.assertIn(str(new), result.stdout)
        self.assertIn(str(old), result.stdout)
        expected = str(ROOT.resolve()).encode() + b"\n"
        self.assertEqual(new.read_bytes(), expected)
        self.assertEqual(old.read_bytes(), expected)
        backups = list(dest.glob("toolbox-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(files(backups[0]), {new.name: new_before, old.name: old_before})

    def test_new_pointer_conflict_with_matching_legacy_requires_confirmation(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        legacy = dest / "PROJEKTSPOLSZCZENAI.txt"
        original = str(ROOT.resolve()).encode() + b"\r\nnotes\r\n"
        legacy.write_bytes(original)
        new = dest / "TOOLBOXSPOLSZCZEN.txt"
        new.write_bytes(b"/foreign\n")
        self.run_installer("--projekt", self.project, "--aktualizuj", input_text="t\n")
        self.assertEqual(legacy.read_bytes(), original)
        backup = next(dest.glob("toolbox-backup-*"))
        self.assertEqual(files(backup), {new.name: b"/foreign\n"})

    def test_legacy_foreign_pointer_migration_requires_confirmation(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        (dest / "TOOLBOXSPOLSZCZEN.txt").unlink()
        old = dest / "PROJEKTSPOLSZCZENAI.txt"
        old.write_bytes(b"/foreign\n")
        before = files(self.project)
        self.run_installer("--projekt", self.project, ok=False)
        self.run_installer("--projekt", self.project, "--aktualizuj", ok=False)
        self.assertEqual(files(self.project), before)
        self.run_installer("--projekt", self.project, "--aktualizuj", input_text="t\n")
        self.assertEqual((dest / "TOOLBOXSPOLSZCZEN.txt").read_bytes(),
                         str(ROOT.resolve()).encode() + b"\n")
        self.assertEqual(files(next(dest.glob("toolbox-backup-*"))), {old.name: b"/foreign\n"})

    def test_pointer_preflight_checks_both_names_before_writes(self):
        for name in ("TOOLBOXSPOLSZCZEN.txt", "PROJEKTSPOLSZCZENAI.txt"):
            for kind in ("file-link", "dangling-link", "directory"):
                for extra in ((), ("--aktualizuj",)):
                    with self.subTest(name=name, kind=kind, extra=extra):
                        dest = self.project / ".opencode"
                        dest.mkdir(exist_ok=True)
                        pointer = dest / name
                        if kind == "directory":
                            pointer.mkdir()
                        else:
                            target = (self.global_config / "sentinel.txt" if kind == "file-link"
                                      else self.global_config / "missing.txt")
                            self.make_link(pointer, target)
                        self.run_installer("--projekt", self.project, *extra, ok=False)
                        self.assertFalse((dest / "agents").exists())
                        if name != "TOOLBOXSPOLSZCZEN.txt":
                            self.assertFalse((dest / "TOOLBOXSPOLSZCZEN.txt").exists())
                        if kind == "directory":
                            pointer.rmdir()
                        else:
                            pointer.unlink()

    def test_moved_source_updates_both_pointers_with_separate_backups(self):
        source = self.bundle()
        self.run_installer("--projekt", self.project, source=source)
        dest = self.project / ".opencode"
        new = dest / "TOOLBOXSPOLSZCZEN.txt"
        old = dest / "PROJEKTSPOLSZCZENAI.txt"
        old_bytes = str(source.resolve()).encode() + b"\r\nlegacy\r\n"
        old.write_bytes(old_bytes)
        new_bytes = new.read_bytes()
        moved = self.base / "Przeniesiony toolbox"
        source.rename(moved)
        before = files(self.project)
        self.run_installer("--projekt", self.project, "--aktualizuj", source=moved, ok=False)
        self.assertEqual(files(self.project), before)
        result = self.run_installer("--projekt", self.project, "--aktualizuj",
                                    source=moved, input_text="t\n")
        self.assertEqual(result.stdout.count("[t/N]"), 1)
        expected = str(moved.resolve()).encode() + b"\n"
        self.assertEqual(new.read_bytes(), expected)
        self.assertEqual(old.read_bytes(), expected)
        self.assertEqual(files(next(dest.glob("toolbox-backup-*"))),
                         {new.name: new_bytes, old.name: old_bytes})

    def test_second_update_uses_distinct_backup(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        for content in (b"pierwsza zmiana", b"druga zmiana"):
            (dest / "agents/localizer.md").write_bytes(content)
            self.run_installer("--projekt", self.project, "--aktualizuj")
        backups = list(dest.glob("toolbox-backup-*"))
        self.assertEqual(len(backups), 2)
        self.assertEqual({(p / "agents/localizer.md").read_bytes() for p in backups},
                         {b"pierwsza zmiana", b"druga zmiana"})

    def test_foreign_pointer_rejected_before_writes(self):
        dest = self.project / ".opencode"
        dest.mkdir()
        (dest / "PROJEKTSPOLSZCZENAI.txt").write_text(str(self.base / "inny toolbox"))
        before = files(self.project)
        for extra in ((), ("--aktualizuj",)):
            self.run_installer("--projekt", self.project, *extra, ok=False)
            self.assertEqual(files(self.project), before)
            self.assertFalse((dest / "agents").exists())

    def test_pointer_change_declined_before_writes(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        (dest / "PROJEKTSPOLSZCZENAI.txt").write_text(str(self.base / "stary toolbox"))
        (dest / "agents/localizer.md").write_text("nie nadpisuj")
        before = files(self.project)
        for answer in ("", "\n", "n\n", "N\n", "tak\n", "y\n", "inne\n"):
            with self.subTest(answer=answer):
                result = self.run_installer("--projekt", self.project, "--aktualizuj",
                                            input_text=answer, ok=False)
                self.assertIn("[t/N]", result.stdout + result.stderr)
                self.assertEqual(files(self.project), before)
                self.assertEqual(list(dest.glob("toolbox-backup-*")), [])

    def test_confirmed_pointer_change_is_backed_up_and_updates_files(self):
        old_source = self.base / "stary toolbox"
        old_source.mkdir()
        (old_source / "wiedza.txt").write_text("zachowaj stare zrodlo")
        source_before = files(old_source)
        for index, answer in enumerate(("t\n", "T\n")):
            with self.subTest(answer=answer):
                project = self.project / str(index)
                project.mkdir()
                self.run_installer("--projekt", project)
                dest = project / ".opencode"
                pointer = dest / "PROJEKTSPOLSZCZENAI.txt"
                old_pointer = (str(old_source) + "\r\nnotatka\r\n").encode("utf-8")
                pointer.write_bytes(old_pointer)
                (dest / "agents/localizer.md").write_bytes(b"stary agent")
                notes = dest / "skills/game-recon/references/engines/unity.md"
                notes.write_bytes(b"moje lekcje")
                result = self.run_installer("--projekt", project, "--aktualizuj", input_text=answer)
                self.assertIn("[t/N]", result.stdout + result.stderr)
                self.assertIn(str(old_source), result.stdout + result.stderr)
                self.assertEqual(pointer.read_bytes(), (str(ROOT.resolve()) + "\n").encode("utf-8"))
                self.assertEqual((dest / "agents/localizer.md").read_bytes(),
                                 (ROOT / ".opencode/agents/localizer.md").read_bytes())
                self.assertEqual(notes.read_bytes(), b"moje lekcje")
                backups = list(dest.glob("toolbox-backup-*"))
                self.assertEqual(len(backups), 1)
                self.assertEqual(files(backups[0]), {
                    "PROJEKTSPOLSZCZENAI.txt": old_pointer,
                    "agents/localizer.md": b"stary agent",
                })
                before = files(project)
                result = self.run_installer("--projekt", project, "--aktualizuj")
                self.assertNotIn("[t/N]", result.stdout + result.stderr)
                self.assertEqual(files(project), before)
                self.assertEqual(files(old_source), source_before)

    def test_pointer_change_requires_update_option(self):
        dest = self.project / ".opencode"
        dest.mkdir()
        (dest / "PROJEKTSPOLSZCZENAI.txt").write_text(str(self.base / "inny toolbox"))
        before = files(self.project)
        result = self.run_installer("--projekt", self.project, input_text="t\n", ok=False)
        self.assertNotIn("[t/N]", result.stdout + result.stderr)
        self.assertEqual(files(self.project), before)
        self.assertFalse((dest / "agents").exists())

    def test_pointer_change_cannot_bypass_preflight(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        (dest / "PROJEKTSPOLSZCZENAI.txt").write_text(str(self.base / "inny toolbox"))
        conflict = dest / "skills/translate/SKILL.md"
        conflict.unlink()
        conflict.mkdir()
        before = files(self.project)
        result = self.run_installer("--projekt", self.project, "--aktualizuj",
                                    input_text="t\n", ok=False)
        self.assertNotIn("[t/N]", result.stdout + result.stderr)
        self.assertEqual(files(self.project), before)
        self.assertEqual(list(dest.glob("toolbox-backup-*")), [])

    def test_pointer_change_does_not_modify_external_hardlink(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        pointer = dest / "PROJEKTSPOLSZCZENAI.txt"
        external = self.base / "external-pointer.txt"
        old_pointer = (str(self.base / "stary toolbox") + "\n").encode("utf-8")
        external.write_bytes(old_pointer)
        try:
            os.link(external, pointer)
        except OSError as error:
            self.skipTest(f"Hardlink niedostepny: {error}")
        self.run_installer("--projekt", self.project, "--aktualizuj", input_text="t\n")
        self.assertEqual(external.read_bytes(), old_pointer)
        self.assertEqual(pointer.read_bytes(), (str(ROOT.resolve()) + "\n").encode("utf-8"))
        backups = list(dest.glob("toolbox-backup-*"))
        self.assertEqual(len(backups), 1)
        self.assertEqual(files(backups[0]), {"PROJEKTSPOLSZCZENAI.txt": old_pointer})

    def test_pointer_symlink_is_rejected(self):
        dest = self.project / ".opencode"
        dest.mkdir()
        self.make_link(dest / "PROJEKTSPOLSZCZENAI.txt", self.global_config / "missing.txt")
        for extra in ((), ("--aktualizuj",)):
            self.run_installer("--projekt", self.project, *extra, ok=False)
            self.assertFalse((dest / "agents").exists())

    def test_pointer_directory_is_rejected(self):
        pointer = self.project / ".opencode/PROJEKTSPOLSZCZENAI.txt"
        pointer.mkdir(parents=True)
        self.run_installer("--projekt", self.project, "--aktualizuj", ok=False)
        self.assertFalse((pointer.parent / "agents").exists())

    def test_pointer_accepts_crlf_and_missing_final_newline(self):
        self.run_installer("--projekt", self.project)
        pointer = self.project / ".opencode/PROJEKTSPOLSZCZENAI.txt"
        for ending in (b"\r\n", b""):
            content = str(ROOT.resolve()).encode("utf-8") + ending
            pointer.write_bytes(content)
            self.run_installer("--projekt", self.project, "--aktualizuj")
            self.assertEqual(pointer.read_bytes(), content)

    def test_nested_type_conflict_fails_before_any_update(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        (dest / "agents/localizer.md").write_text("nie aktualizuj przed walidacja")
        conflict = dest / "skills/translate/SKILL.md"
        conflict.unlink()
        conflict.mkdir()
        before = files(self.project)
        self.run_installer("--projekt", self.project, "--aktualizuj", ok=False)
        self.assertEqual(files(self.project), before)
        self.assertEqual(list(dest.glob("toolbox-backup-*")), [])

    def test_nested_directory_conflict_fails_before_any_update(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        (dest / "agents/localizer.md").write_text("zachowaj")
        conflict = dest / "skills/translate"
        shutil.rmtree(conflict)
        conflict.write_text("plik zamiast katalogu")
        before = files(self.project)
        self.run_installer("--projekt", self.project, "--aktualizuj", ok=False)
        self.assertEqual(files(self.project), before)
        self.assertEqual(list(dest.glob("toolbox-backup-*")), [])

    def test_nested_destination_symlink_blocks_update(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        self.make_link(dest / "skills/translate/.outside", self.global_config, directory=True)
        (dest / "agents/localizer.md").write_text("zachowaj")
        before = files(self.project)
        self.run_installer("--projekt", self.project, "--aktualizuj", ok=False)
        self.assertEqual(files(self.project), before)
        self.assertEqual(list(dest.glob("toolbox-backup-*")), [])

    def test_nested_source_symlink_is_rejected(self):
        source = self.bundle()
        self.make_link(source / ".opencode/skills/translate/.outside",
                       self.global_config / "sentinel.txt")
        for extra in ((), ("--aktualizuj",)):
            self.run_installer("--projekt", self.project, *extra, source=source, ok=False)
            self.assertFalse((self.project / ".opencode").exists())

    def test_update_does_not_modify_external_hardlink_target(self):
        self.run_installer("--projekt", self.project)
        dest = self.project / ".opencode"
        target = self.base / "external.md"
        target.write_bytes(b"zachowaj inode")
        installed = dest / "agents/localizer.md"
        installed.unlink()
        try:
            os.link(target, installed)
        except OSError as error:
            self.skipTest(f"Hardlink niedostepny: {error}")
        self.run_installer("--projekt", self.project, "--aktualizuj")
        self.assertEqual(target.read_bytes(), b"zachowaj inode")
        self.assertEqual(installed.read_bytes(), (ROOT / ".opencode/agents/localizer.md").read_bytes())
        backups = list(dest.glob("toolbox-backup-*"))
        self.assertEqual((backups[0] / "agents/localizer.md").read_bytes(), b"zachowaj inode")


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
