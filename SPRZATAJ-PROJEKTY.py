#!/usr/bin/env python3
"""Ostrożne sprzątanie kopii testowych autora; Python 3.10+, Linux/Deck."""
import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess
import sys
import tempfile
import zipfile

VERSION = 1
# Wyłącznie rodziny katalogów rozpoznane podczas audytu. Nie całe work/.
RULE = re.compile(
    r"(?:go-cache|test-Eastward_[\w.-]+|installer-tests-[\w-]+|installer-trial1|"
    r"install [\w .-]+|release-test|package-tests-[\w-]+|package-test-[\w-]+|"
    r"rc-smoke-[\w-]+|delta-go-test-[\w-]+|fake-game-rc1|"
    r"0\.2\.0-rc2-check|combined-check|rc1-test|rc2-check|rc2-final-check|"
    r"rc2-test|rc3-smoke|rc[456]-tests|release-0\.2\.0-rc1-check)"
)
KEEP = set(".log .txt .md .json .jsonl .csv .tsv .xml .yaml .yml .png .jpg .jpeg "
           ".webp .html .diff .patch .out .err .py .rpy .sh .ps1 .bat .js .ts .go "
           ".cs .ini .cfg .conf .toml".split())
FORBIDDEN = {".git", ".venv", "venv", "AGENTS.md"}


class Refusal(RuntimeError):
    pass


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def canonical(value):
    return Path(value).expanduser().resolve(strict=True)


def within(path, root):
    return path == root or root in path.parents


def git(root, *args):
    result = subprocess.run(
        ["git", "-c", "core.fsmonitor=false", "-C", str(root), *args],
        capture_output=True, env=dict(os.environ, GIT_OPTIONAL_LOCKS="0"),
        timeout=30, check=False,
    )
    if result.returncode not in (0, 1):
        raise Refusal(f"Błąd Git w {root} (kod {result.returncode})")
    return result


def project(root):
    if root != canonical(root) or root.name.endswith("-bak"):
        raise Refusal(f"Niekanoniczny projekt lub kopia -bak: {root}")
    for name in ("docs", "translation", "tools", "work"):
        p = root / name
        if p.is_symlink() or not p.is_dir():
            raise Refusal(f"Brak zwykłego katalogu projektu: {p}")
    result = git(root, "rev-parse", "--show-toplevel")
    if result.returncode or canonical(result.stdout.decode().strip()) != root:
        raise Refusal(f"Wskaż główny katalog repozytorium spolszczenia: {root}")


def allowed(root, name):
    if not RULE.fullmatch(name):
        raise Refusal(f"Nieznana rodzina katalogu: {name}")
    rel = "work/" + name
    tracked = git(root, "ls-files", "-z").stdout.decode().split("\0")
    if any(p == rel or p.startswith(rel + "/") for p in tracked):
        raise Refusal("Katalog zawiera pliki śledzone w Git")
    if git(root, "check-ignore", "-q", "--", rel).returncode != 0:
        raise Refusal("Katalog nie jest ignorowany przez Git")


def signature(s, directory=False):
    keys = ("st_mode", "st_dev", "st_ino") if directory else (
        "st_mode", "st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")
    return [getattr(s, key) for key in keys]


@contextmanager
def directory(path):
    """Przejście od / przez deskryptory: bez podążania za symlinkami."""
    fd = os.open("/", os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def mounts():
    text = Path("/proc/self/mountinfo").read_text()
    return [Path(re.sub(r"\\([0-7]{3})", lambda m: chr(int(m[1], 8)), line.split()[4]))
            for line in text.splitlines()]


def snapshot(target):
    if any(within(p, target) for p in mounts()):
        raise Refusal("Punkt montowania wewnątrz kandydata")
    records = {}
    with directory(target) as fd:
        device = os.fstat(fd).st_dev

        def walk(parent, prefix):
            records[prefix] = {"kind": "dir", "stat": signature(os.fstat(parent), True)}
            for name in sorted(os.listdir(parent)):
                if name in FORBIDDEN:
                    raise Refusal(f"Chroniony element: {name}")
                rel = prefix + "/" + name if prefix else name
                s = os.stat(name, dir_fd=parent, follow_symlinks=False)
                if s.st_dev != device:
                    raise Refusal("Inny system plików")
                if stat.S_ISDIR(s.st_mode):
                    child = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                    dir_fd=parent)
                    try:
                        walk(child, rel)
                    finally:
                        os.close(child)
                elif stat.S_ISREG(s.st_mode):
                    if s.st_nlink != 1:
                        raise Refusal("Wielokrotne dowiązanie twarde — ręczna ocena")
                    records[rel] = {"kind": "file", "stat": signature(s),
                                    "bytes": s.st_size, "allocated": s.st_blocks * 512}
                elif stat.S_ISLNK(s.st_mode):
                    records[rel] = {"kind": "link", "stat": signature(s),
                                    "link": os.readlink(name, dir_fd=parent)}
                else:
                    raise Refusal("Plik specjalny — ręczna ocena")
        walk(fd, "")
    return records


def busy(target):
    """Sprawdzenie /proc własnego użytkownika; nie zastępuje zatrzymania pracy."""
    inaccessible = []
    for proc in Path("/proc").iterdir():
        if not proc.name.isdigit() or int(proc.name) == os.getpid():
            continue
        try:
            if proc.stat().st_uid != os.getuid():
                continue
            refs = [os.readlink(proc / "cwd")]
            for fd in (proc / "fd").iterdir():
                try:
                    refs.append(os.readlink(fd))
                except FileNotFoundError:
                    pass
            if any(within(Path(p), target) for p in refs):
                raise Refusal(f"Katalog używany przez PID {proc.name}")
        except (FileNotFoundError, ProcessLookupError):
            continue
        except PermissionError:
            inaccessible.append(proc.name)
    return inaccessible


def scan(roots, excluded):
    plan = {"version": VERSION, "projects": [str(p) for p in roots],
            "excluded": [str(p) for p in excluded], "entries": [], "skipped": []}
    for root in roots:
        if root in excluded:
            continue
        project(root)
        for target in sorted((root / "work").iterdir()):
            if not RULE.fullmatch(target.name):
                continue
            try:
                allowed(root, target.name)
                tree = snapshot(target)
                unavailable = busy(target)
                plan["entries"].append({"project": str(root), "name": target.name, "tree": tree,
                                        "processes_unavailable": unavailable})
            except (OSError, Refusal) as exc:
                plan["skipped"].append({"path": str(target), "reason": str(exc)})
    return plan


def keep(rel):
    return (Path(rel).suffix.lower() in KEEP or
            Path(rel).name.lower() in {"log", "stdout", "stderr", "wynik", "result", "report"})


def archive(entry, output):
    target = Path(entry["project"]) / "work" / entry["name"]
    hashes = {}
    with zipfile.ZipFile(output, "x", compression=zipfile.ZIP_DEFLATED) as z:
        z.writestr("MANIFEST.json", encoded(entry))
        for rel, expected in entry["tree"].items():
            if expected["kind"] != "file" or not keep(rel):
                continue
            path = target / rel
            with directory(path.parent) as parent:
                fd = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
                with os.fdopen(fd, "rb") as source:
                    if signature(os.fstat(source.fileno())) != expected["stat"]:
                        raise Refusal("Zmiana pliku podczas archiwizacji")
                    h = hashlib.sha256()
                    with z.open("files/" + rel, "w", force_zip64=True) as dest:
                        for block in iter(lambda: source.read(1024 * 1024), b""):
                            h.update(block)
                            dest.write(block)
                    if signature(os.fstat(source.fileno())) != expected["stat"]:
                        raise Refusal("Zmiana pliku podczas archiwizacji")
                    hashes["files/" + rel] = h.hexdigest()
        z.writestr("SHA256.json", encoded(hashes))
    with output.open("rb") as f:
        os.fsync(f.fileno())
    with zipfile.ZipFile(output) as z:
        if z.testzip() is not None:
            raise Refusal("Błąd CRC archiwum — bez usuwania")
        for name, expected in hashes.items():
            h = hashlib.sha256()
            with z.open(name) as f:
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(block)
            if h.hexdigest() != expected:
                raise Refusal("Błąd SHA-256 archiwum — bez usuwania")
    return len(hashes)


def erase(entry, progress):
    """Tylko wpisy zatwierdzonego drzewa; nigdy rmtree ani podążanie za linkiem."""
    target = Path(entry["project"]) / "work" / entry["name"]
    for rel, expected in sorted(entry["tree"].items(),
                                key=lambda pair: pair[0].count("/"), reverse=True):
        if expected["kind"] == "dir":
            continue
        path = target / rel
        with directory(path.parent) as parent:
            s = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
            if signature(s) != expected["stat"]:
                raise Refusal(f"Zmiana tuż przed usunięciem: {rel}")
            os.unlink(path.name, dir_fd=parent)
            progress["removed_files"] += 1
            if expected["kind"] == "file":
                progress["released_blocks"] += s.st_blocks * 512
    dirs = [rel for rel, e in entry["tree"].items() if e["kind"] == "dir"]
    for rel in sorted(dirs, key=lambda p: len(Path(p).parts), reverse=True):
        path = target / rel
        with directory(path.parent) as parent:
            s = os.stat(path.name, dir_fd=parent, follow_symlinks=False)
            if signature(s, True) != entry["tree"][rel]["stat"]:
                raise Refusal("Podmieniony katalog — przerwano")
            os.rmdir(path.name, dir_fd=parent)  # Nowe pliki blokują rmdir.


def checkpoint(folder, report):
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".result-")
    with os.fdopen(fd, "wb") as out:
        out.write(encoded(report))
        out.flush()
        os.fsync(out.fileno())
    os.replace(tmp, folder / "result.json")
    with directory(folder) as fd:
        os.fsync(fd)


def apply(plan, records):
    if plan["version"] != VERSION:
        raise Refusal("Nieobsługiwana wersja planu")
    roots = [Path(p) for p in plan["projects"]]
    excluded = {Path(p) for p in plan["excluded"]}
    if any(within(records, p) for p in set(roots) | excluded):
        raise Refusal("Archiwa muszą być poza projektami, także wykluczonymi")
    for root in roots:
        if root not in excluded:
            project(root)
    seen = set()
    for e in plan["entries"]:
        root, name = Path(e["project"]), e["name"]
        if root not in roots or root in excluded or not RULE.fullmatch(name):
            raise Refusal("Plan narusza zakres lub wykluczenie")
        if (root, name) in seen:
            raise Refusal("Powtórzony kandydat w planie")
        seen.add((root, name))
    records.mkdir(parents=True, exist_ok=True)
    folder = Path(tempfile.mkdtemp(prefix="cleanup-" + datetime.now().strftime("%Y%m%d-%H%M%S-"),
                                  dir=records))
    report = {"started": datetime.now(timezone.utc).isoformat(), "status": "preparing", "entries": []}
    ready = []
    checkpoint(folder, report)
    print(f"Zapis operacji: {folder}", flush=True)
    try:
        # Najpierw wszystkie archiwa: błąd archiwizacji nie usuwa żadnego kandydata.
        for i, e in enumerate(plan["entries"]):
            target = Path(e["project"]) / "work" / e["name"]
            record = {"target": str(target), "status": "pending", "removed_files": 0,
                      "released_blocks": 0}
            report["entries"].append(record)
            try:
                allowed(Path(e["project"]), e["name"])
                if snapshot(target) != e["tree"]:
                    raise Refusal("Drzewo zmienione od audytu; wykonaj nowy raport")
                record["processes_unavailable"] = busy(target)
                if record["processes_unavailable"]:
                    print("Uwaga: niepełna kontrola /proc; polegam także na potwierdzeniu --idle.",
                          flush=True)
            except (OSError, Refusal) as exc:
                record.update(status="skipped", reason=str(exc))
                print(f"Pominięto: {target}: {exc}", flush=True)
                continue
            output = folder / f"{i + 1:03d}.zip"
            record["preserved_files"] = archive(e, output)
            record.update(status="archived", archive=str(output), archive_bytes=output.stat().st_size)
            ready.append((e, record))
            checkpoint(folder, report)
        report["status"] = "deleting"
        checkpoint(folder, report)
        for e, record in ready:
            target = Path(record["target"])
            try:
                project(Path(e["project"]))
                allowed(Path(e["project"]), e["name"])
                if snapshot(target) != e["tree"]:
                    raise Refusal("Drzewo zmienione po archiwizacji")
                record["processes_unavailable"] = busy(target)
                if record["processes_unavailable"]:
                    print("Uwaga: niepełna kontrola /proc; polegam także na potwierdzeniu --idle.",
                          flush=True)
            except (OSError, Refusal) as exc:
                record.update(status="skipped", reason=str(exc))
                print(f"Pominięto: {target}: {exc}", flush=True)
                continue
            record["status"] = "deleting"
            checkpoint(folder, report)
            erase(e, record)
            record["status"] = "completed"
            checkpoint(folder, report)
            print(f"Usunięto kopię/cache: {target}", flush=True)
        report["status"] = "completed" if all(e["status"] == "completed" for e in report["entries"]) else "completed-with-skips"
    except BaseException:
        report["status"] = "interrupted-or-failed"
        raise
    finally:
        checkpoint(folder, report)
    return report



def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", action="append", default=[], metavar="REPO",
                        help="repo spolszczenia; można powtarzać")
    parser.add_argument("--exclude", action="append", default=[], metavar="REPO",
                        help="wykluczenie projektu po pełnej ścieżce; można powtarzać")
    parser.add_argument("--plan", type=Path, help="zapisz nowy plan JSON poza projektami")
    parser.add_argument("--apply", type=Path, help="wykonaj wcześniej zapisany plan")
    parser.add_argument("--confirm", help="pełny SHA-256 zatwierdzanego pliku planu")
    parser.add_argument("--idle", action="store_true",
                        help="potwierdzam zatrzymanie budowania, testów i edycji kandydatów")
    parser.add_argument("--records", type=Path, help="archiwa/log poza projektami (tylko --apply)")
    args = parser.parse_args(argv)
    if not sys.platform.startswith("linux"):
        parser.error("Pierwsza wersja wymaga Linuxa (/proc i operacje dir_fd); nic nie usunięto")
    try:
        if args.apply:
            if args.project or args.exclude or args.plan:
                raise Refusal("Nie łącz --apply z parametrami audytu. Zmień zakres przez nowy plan.")
            data = args.apply.read_bytes()
            if not args.idle or args.confirm != digest(data):
                raise Refusal("Wymagane --idle i --confirm z SHA-256 zatwierdzonego planu")
            plan = json.loads(data)
            records = (args.records or args.apply.resolve().parent / "cleanup-records").resolve()
            result = apply(plan, records)
            total = sum(e["released_blocks"] for e in result["entries"])
            print(f"Usunięte bloki plików: {total / 1e6:.2f} MB (przed odjęciem archiwów).")
            print("Archiwa diagnostyczne nie są pełną kopią usuniętych danych testowych.")
            return 0 if result["status"] == "completed" else 2
        if not args.project or args.confirm or args.idle or args.records:
            raise Refusal("Audyt wymaga --project; --confirm/--idle/--records służą tylko --apply")
        roots = sorted({canonical(p) for p in args.project})
        excluded = sorted({canonical(p) for p in args.exclude})
        if any(a != b and within(a, b) for a in roots for b in roots):
            raise Refusal("Nie podawaj zagnieżdżonych projektów")
        plan = scan(roots, excluded)
        total = 0
        for i, entry in enumerate(plan["entries"], 1):
            size = sum(f.get("allocated", 0) for f in entry["tree"].values())
            total += size
            print(f"{i:03d}: {size / 1e6:.2f} MB — {entry['project']}/work/{entry['name']}")
        for entry in plan["skipped"]:
            print(f"Pominięto: {entry['path']}: {entry['reason']}")
        if any(e["processes_unavailable"] for e in plan["entries"]):
            print("Uwaga: część procesów jest niedostępna w /proc. Przed wykonaniem zatrzymaj pracę.")
        print(f"Kandydaci: {len(plan['entries'])}; do {total / 1e6:.2f} MB przed zachowaniem diagnostyki.")
        print("Nic nie usunięto. ZIP-y, wydania, backupy, źródła i środowiska są poza zakresem.")
        if args.plan:
            output = args.plan.resolve()
            if any(within(output, p) for p in roots + excluded):
                raise Refusal("Zapisz plan poza projektami")
            data = encoded(plan)
            with output.open("xb") as f:
                f.write(data)
                f.flush()
                os.fsync(f.fileno())
            print(f"Plan: {output}\nSHA-256 do --confirm: {digest(data)}")
        return 0
    except (OSError, Refusal, ValueError, KeyError, TypeError, subprocess.SubprocessError,
            zipfile.BadZipFile) as exc:
        print(f"Błąd/odmowa: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("Przerwano. Sprawdź result.json; nie wznawiaj starego planu w ciemno.", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())
