"""Offline contract tests for WYSLIJ-NA-DECK.sh (SSH and SCP are stubs)."""

import json
import os
from pathlib import Path
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "WYSLIJ-NA-DECK.sh"
ROOT = Path(tempfile.gettempdir()) / 'toolbox-tests'
REMOTE = "/home/deck/Downloads/Spolszczenia"

STUB = r'''#!PYTHON
import json
import os
from pathlib import Path
import sys

kind = Path(sys.argv[0]).name
args = sys.argv[1:]
with open(os.environ["STUB_CALLS"], "a", encoding="utf-8") as out:
    out.write(json.dumps([kind, args], ensure_ascii=False) + "\n")
if kind == "scp":
    print(os.environ.get("SCP_OUTPUT", "transfer stub"))
    sys.exit(int(os.environ.get("SCP_STATUS", "0")))
if "mktemp -d" in args[-1]:
    counter = Path(os.environ["STUB_COUNTER"])
    n = int(counter.read_text(encoding='utf-8') if counter.exists() else "0") + 1
    counter.write_text(str(n))
    output_file = os.environ.get("SSH_CREATE_OUTPUT_FILE")
    text = os.environ.get("SSH_CREATE_OUTPUT", f"/home/deck/Downloads/Spolszczenia/upload.a{n}\n")
    sys.stdout.buffer.write(Path(output_file).read_bytes() if output_file else text.encode())
    sys.exit(int(os.environ.get("SSH_CREATE_STATUS", "0")))
sys.exit(int(os.environ.get("SSH_INSTALL_STATUS", "0")))
'''


@unittest.skipIf(os.name == 'nt', 'WYSLIJ-NA-DECK.sh wymaga POSIX (stuby ssh/scp, PATH z ":")')
class DeckUploadTest(unittest.TestCase):
    def setUp(self):
        ROOT.mkdir(parents=True, exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(prefix="deck-test-", dir=ROOT)
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        for command in ("ssh", "scp"):
            stub = bin_dir / command
            stub.write_text(STUB.replace("#!PYTHON", f"#!{sys.executable}"), encoding="utf-8")
            stub.chmod(0o755)
        self.calls_file = self.root / "calls.jsonl"
        self.env = dict(os.environ, PATH=f"{bin_dir}:{os.environ['PATH']}",
                        TMPDIR=str(self.root), STUB_CALLS=str(self.calls_file),
                        STUB_COUNTER=str(self.root / "counter"), DECK_HOST="steamdeck")
        self.package = self.root / "Spolszczenie"
        self.package.mkdir()
        (self.package / "instaluj.sh").write_text("#!/bin/bash\n", encoding="utf-8")

    def run_helper(self, *args, **environment):
        return subprocess.run(["bash", str(SCRIPT), *map(str, args)], env=self.env | environment,
                              cwd=self.root, text=True, capture_output=True, check=False)

    def calls(self):
        if not self.calls_file.exists():
            return []
        return [json.loads(line) for line in self.calls_file.read_text(encoding="utf-8").splitlines()]

    def log(self, result):
        match = re.search(r"^Log: (.+)$", result.stdout, re.MULTILINE)
        self.assertIsNotNone(match, result.stdout)
        return Path(match.group(1)).read_text(encoding="utf-8")

    def test_help_and_bad_arguments_never_connect(self):
        help_result = self.run_helper("--help")
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("FOLDER", help_result.stdout)
        bad = [(), (self.root / "missing",), (self.package, "--game", "/tmp/abc"),
               (self.package, "--host", "-oProxyCommand=evil"),
               (self.package, "--host", "hi;echo"),
               (self.package, "--host"), (self.package, "--install", "--game"),
               (self.package, "--unknown")]
        for args in bad:
            with self.subTest(args=args):
                self.assertNotEqual(self.run_helper(*args).returncode, 0)
        self.assertEqual(self.calls(), [])

    def test_zip_missing_installer_and_links_rejected(self):
        archive = self.root / "archive.zip"
        archive.write_bytes(b"PK")
        self.assertNotEqual(self.run_helper(archive).returncode, 0)
        (self.package / "instaluj.sh").unlink()
        self.assertNotEqual(self.run_helper(self.package).returncode, 0)
        (self.package / "instaluj.sh").symlink_to(archive)
        self.assertNotEqual(self.run_helper(self.package).returncode, 0)
        (self.package / "instaluj.sh").unlink()
        (self.package / "instaluj.sh").write_text("ok")
        (self.package / "link").symlink_to(archive)
        self.assertNotEqual(self.run_helper(self.package).returncode, 0)
        self.assertNotEqual(self.run_helper(self.package / "link").returncode, 0)
        self.assertEqual(self.calls(), [])

    def test_transfer_only_and_unique_upload_directories(self):
        first = self.run_helper(self.package)
        second = self.run_helper(self.package)
        self.assertEqual((first.returncode, second.returncode), (0, 0))
        for result in (first, second):
            self.assertIn("Wysłano", result.stdout)
            self.assertNotIn("Instalacja zakończona", result.stdout)
            self.assertIn("Etap: przesyłanie", self.log(result))
        calls = self.calls()
        self.assertEqual([kind for kind, _ in calls], ["ssh", "scp", "ssh", "scp"])
        self.assertEqual(calls[0][1][:2], ["-nT", "steamdeck"])
        self.assertIn("umask 077; mkdir -p", calls[0][1][2])
        self.assertEqual(calls[1][1], ["-r", "--", str(self.package),
                                       f"steamdeck:{REMOTE}/upload.a1/"])
        self.assertEqual(calls[3][1][-1], f"steamdeck:{REMOTE}/upload.a2/")

    def test_install_autodetection_and_quoted_game_and_folder(self):
        special = self.root / "żółć ' $(echo HACK) ; folder"
        self.package.rename(special)
        game = f"/tmp/gry z apostrofem ' $(touch {self.root / 'MARKER'}) ; koniec"
        result = self.run_helper(special, "--host", "deck@192.0.2.7", "--install", "--game", game)
        self.assertEqual(result.returncode, 0, result.stderr + result.stdout)
        self.assertIn("Instalacja zakończona", self.log(result))
        calls = self.calls()
        self.assertEqual([kind for kind, _ in calls], ["ssh", "scp", "ssh"])
        self.assertEqual(calls[1][1][-2:], [str(special), f"deck@192.0.2.7:{REMOTE}/upload.a1/"])
        cmd = calls[2][1][-1]
        expected_dir = f"{REMOTE}/upload.a1/{special.name}"
        self.assertEqual(shlex.split(cmd), ["cd", "--", expected_dir, "&&", "exec", "bash",
                                            "./instaluj.sh", "--game", game])
        # Execute only a harmless local stand-in for cd/exec; never run the installer.
        stand_in = cmd.replace("cd -- ", "printf '%s\\0' ", 1).replace(
            "exec bash ./instaluj.sh", "printf '%s\\0' bash ./instaluj.sh", 1)
        evaluated = subprocess.run(["bash", "--noprofile", "--norc", "-c", stand_in],
                                   cwd=self.root, capture_output=True, check=True)
        self.assertEqual(evaluated.stdout.split(b"\0")[:-1],
                         [expected_dir.encode(), b"bash", b"./instaluj.sh", b"--game", game.encode()])
        self.assertFalse((self.root / "MARKER").exists())

        autodetect = self.run_helper(special, "--install")
        self.assertEqual(autodetect.returncode, 0)
        self.assertEqual(shlex.split(self.calls()[-1][1][-1])[-3:], ["exec", "bash", "./instaluj.sh"])

    def test_failures_keep_status_and_never_claim_success(self):
        for env, expected, sequence in [
            ({"SSH_CREATE_STATUS": "23"}, 23, ["ssh"]),
            ({"SCP_STATUS": "24"}, 24, ["ssh", "scp"]),
            ({"SSH_INSTALL_STATUS": "25"}, 25, ["ssh", "scp", "ssh"]),
        ]:
            with self.subTest(env=env):
                self.calls_file.unlink(missing_ok=True)
                result = self.run_helper(self.package, "--install", **env)
                self.assertEqual(result.returncode, expected, result.stderr + result.stdout)
                self.assertEqual([kind for kind, _ in self.calls()], sequence)
                log = self.log(result)
                self.assertIn("Błąd:", log)
                self.assertNotIn("Instalacja zakończona", log)
                self.assertNotIn("Wysłano:", log)

    def test_relative_names_cannot_be_find_options_or_scp_hosts(self):
        for name in ('-delete', 'gra:PL'):
            with self.subTest(name=name):
                folder = self.root / name
                folder.mkdir()
                installer = folder / 'instaluj.sh'
                installer.write_text('# zachowaj\n', encoding='utf-8')
                result = self.run_helper(name)
                self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                self.assertEqual(installer.read_text(encoding='utf-8'), '# zachowaj\n')
                self.assertEqual(self.calls()[-1][1][-2], str(folder))

    def test_control_characters_and_relative_game_path_never_connect(self):
        newline = self.root / 'folder\n'
        newline.mkdir()
        (newline / 'instaluj.sh').write_text('# zachowaj\n', encoding='utf-8')
        for args in ((newline,), (self.package, '--install', '--game', 'relative'),
                     (self.package, '--install', '--game', '/gra\ninna')):
            with self.subTest(args=args):
                self.assertNotEqual(self.run_helper(*args).returncode, 0)
        self.assertEqual(self.calls(), [])

    def test_log_write_failure_prevents_install(self):
        real_tee = shutil.which('tee')
        tee = self.root / 'bin/tee'
        tee.write_text(f'#!{sys.executable}\n' +
                       'import subprocess, sys\n'
                       'data = sys.stdin.buffer.read()\n'
                       "if b'STOP_TEE' in data: sys.exit(9)\n" +
                       f'sys.exit(subprocess.run([{real_tee!r}, *sys.argv[1:]], input=data).returncode)\n',
                       encoding='utf-8')
        tee.chmod(0o755)
        result = self.run_helper(self.package, '--install', SCP_OUTPUT='STOP_TEE')
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual([kind for kind, _ in self.calls()], ['ssh', 'scp'])
        self.assertIn('Nie udało się zapisać logu transferu', self.log(result))
        self.assertNotIn('Instalacja zakończona', result.stdout)

    def test_remote_output_must_be_exactly_one_valid_path(self):
        bad = ["", f"{REMOTE}/upload.good\n{REMOTE}/upload.evil\n",
               f"{REMOTE}/upload.good\n\n", f"{REMOTE}/upload.bad;touchX\n",
               f"{REMOTE}/upload.good\x00"]
        for output in bad:
            with self.subTest(output=output):
                self.calls_file.unlink(missing_ok=True)
                output_file = self.root / "remote-output"
                output_file.write_bytes(output.encode())
                result = self.run_helper(self.package, SSH_CREATE_OUTPUT_FILE=str(output_file))
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual([kind for kind, _ in self.calls()], ["ssh"])
                self.assertIn("Nieprawidłowa odpowiedź", self.log(result))


if __name__ == "__main__":
    unittest.main()
