#!/usr/bin/env python3
"""Protect the student's work while agents update the lessons of a study repository.

Run it from the root of the study repository:

    lesson_guard.py scan
        Show the progress of each lesson, and the files that can be the student's.

    lesson_guard.py snapshot <backup> [--started <lesson>...] [--not-started <lesson>...] [--release <file>...]
        Before the update: copy the lessons and the root files to <backup>, a new
        folder outside the repository. The options are the plan of the update:
        --started       lessons to update. The student's work must stay.
        --not-started   lessons to update or to create again. They have no student work.
        --release       files in these lessons that are not the student's, although
                        the script cannot know it (e.g. a verification file).
                        A folder is allowed only for assets/ and acceptance-tests/.
        No other lesson may change.

    lesson_guard.py verify <backup>
        After the update: compare the repository with the backup.

    lesson_guard.py clear <backup> <lesson>
        Empty the folder of a --not-started lesson, if it did not change after the snapshot.

    lesson_guard.py restore <backup> <file or lesson>...
        Copy from the backup to the repository. The versions that it replaces go
        to <backup>/replaced/.

The exit code is 1 if there is a problem. Only `clear` and `restore` change the
repository. This script uses only the Python standard library.
"""

import argparse
import filecmp
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

IGNORED = {".DS_Store"}
ROOT_FILES = ("CLAUDE.md", "ROADMAP.md", "PROGRESS.md", "README.md", "state.json", "index.html")
FOLDERS = ("Lessons", "Projects", "Teacher", "page-assets")
# The files that the skills write. All the other files in a lesson are protected.
GENERATED = re.compile(
    r"(index\.html|progress\.json|quiz-answers\.md|quiz-key\.md|(theory|quiz)\.(html|md)"
    r"|Theory/[^/]+/(theory|practice|practice-solution)\.(html|md)"
    r"|Exercises/[^/]+/(exercise|checklist)\.(html|md)"
    r"|Project/project\.(html|md))$")


# ---- Read the repository

def tree(folder):
    """Return {relative path: path} of all the files in a folder."""
    found = {}
    for base, dirs, names in os.walk(folder):
        links = [d for d in dirs if os.path.islink(os.path.join(base, d))]
        for name in [*names, *links]:
            if name not in IGNORED:
                path = Path(base, name)
                found[path.relative_to(folder).as_posix()] = path
    return found


def same(a, b):
    if a.is_symlink() or b.is_symlink():
        return a.is_symlink() and b.is_symlink() and os.readlink(a) == os.readlink(b)
    return a.is_file() and b.is_file() and filecmp.cmp(a, b, shallow=False)


def lessons(root):
    return sorted(f"Lessons/{p.name}" for p in (root / "Lessons").glob("*") if p.is_dir() and not p.name.startswith("."))


def camel(value):
    """Old files have PascalCase keys."""
    if isinstance(value, dict):
        return {k[:1].lower() + k[1:]: camel(v) for k, v in value.items()}
    return [camel(v) for v in value] if isinstance(value, list) else value


def read_json(path):
    """Return the object in a JSON file, or None if the file is missing or not valid."""
    try:
        data = camel(json.loads(path.read_text(encoding="utf-8")))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def current_lesson(root):
    lesson = (read_json(root / "state.json") or {}).get("lesson")
    return str((lesson or {}).get("current") or "").rstrip("/")


def entries(progress, key):
    return {str(e.get("name")): e.get("completed") is True for e in progress.get(key) or [] if isinstance(e, dict)}


def values(progress):
    """Return {item: completed} of a progress.json file."""
    found = {f"{key} {name}": done for key in ("theory", "exercises") for name, done in entries(progress, key).items()}
    found |= {key: progress[key] is True for key in ("isQuizCompleted", "isProjectCompleted", "completed") if key in progress}
    return found


def is_completed(folder):
    progress = read_json(folder / "progress.json") or {}
    if progress.get("completed") is True:
        return True
    items = {k: v for k, v in values(progress).items() if k != "completed"}
    missing = "isProjectCompleted" not in items and any((folder / "Project").glob("project.*"))
    return bool(items) and all(items.values()) and not missing


def quiz_answers(folder):
    """Return {question number: set of the student's answers}. An empty answer does not count."""
    found = {}
    for path in sorted(folder.glob("quiz*.md")):
        if path.name == "quiz-key.md":
            continue
        number, lines = 0, None

        def close():
            while lines and lines[-1].strip() in ("", "---"):
                lines.pop()
            while lines and not lines[0].strip():
                lines.pop(0)
            if lines:
                found.setdefault(number, set()).add("\n".join(lines))

        for line in path.read_text(encoding="utf-8").splitlines():
            question = re.match(r"#{2,6}\s\D*(\d+)\b", line)
            marker = re.match(r"\s*\*\*your answer:?\*\*:?(.*)", line, re.I)
            # The number of the question: an answer can have headings too.
            if question and int(question[1]) == number + 1:
                close()
                number, lines = number + 1, None
            elif marker and lines is None:
                if not number:
                    number = 1  # a quiz with no headings: count the markers
                lines = [marker[1].strip()]
            elif marker:
                close()
                number, lines = number + 1, [marker[1].strip()]
            elif re.match(r"(#+\s*|<details>.*|\*\*)?answer key", line, re.I):
                close()
                lines = None
                break
            elif lines is not None:
                lines.append(line.rstrip())
        close()
    return found


def progress_commit(root, path):
    """Return the subject of a progress commit that changed the file."""
    try:
        run = subprocess.run(["git", "log", "-1", "--format=%s", "--grep=^progress(", "--", path],
                             cwd=root, capture_output=True, text=True)
    except OSError:
        return ""
    return run.stdout.strip()


# ---- Commands

def scan(root, args):
    current = current_lesson(root)
    for lesson in lessons(root):
        folder = root / lesson
        progress = read_json(folder / "progress.json")
        done = values(progress or {})
        others = [p for p in tree(folder) if not GENERATED.match(p)]
        answers = len(quiz_answers(folder))
        if is_completed(folder):
            status = "completed" if (progress or {}).get("completed") is True else "completed (all items are complete, but the lesson is not marked)"
        elif lesson == current or any(done.values()) or answers:
            status = "started"
        else:
            status = "unknown"
        print(f"{lesson}: {status}{' [current]' if lesson == current else ''}")
        if status.startswith("completed"):
            continue
        if progress is None:
            print("  progress.json is missing or not valid")
        items = [f"{name} {'complete' if ok else 'not complete'}" for name, ok in done.items() if name != "completed"]
        print("  " + "; ".join([*items, f"quiz answers: {answers}"]))
        counts = {}
        for path in others:
            counts[str(Path(path).parent.as_posix())] = counts.get(str(Path(path).parent.as_posix()), 0) + 1
        print("  other files: " + (", ".join(f"{n} in {d}" for d, n in sorted(counts.items())) or "none"))
    return 0


def is_released(path, release):
    return any(path == r or path.startswith(r + "/") for r in release)


def snapshot(root, args):
    backup = Path(args.backup).resolve()
    started = [x.rstrip("/") for x in args.started]
    free = [x.rstrip("/") for x in args.not_started]
    release = [x.rstrip("/") for x in args.release]
    problems, current = [], current_lesson(root)
    if backup == root or root in backup.parents:
        problems.append(f"{backup} is in the study repository")
    if backup.exists() and any(backup.iterdir()):
        problems.append(f"{backup} is not empty")
    for lesson in [*started, *free]:
        if lesson not in lessons(root):
            problems.append(f"{lesson}: there is no such lesson (use Lessons/<folder>)")
        elif is_completed(root / lesson):
            problems.append(f"{lesson} is completed: it must not change")
    for lesson in set(started) & set(free):
        problems.append(f"{lesson} is in --started and in --not-started")
    for path in release:
        lesson = "/".join(path.split("/")[:2])
        live = root / path
        if lesson not in [*started, *free] or path == lesson:
            problems.append(f"release {path}: it is not in a lesson of the plan")
        elif ".." in path.split("/") or not (live.exists() or live.is_symlink()):
            problems.append(f"release {path}: there is no such file")
        elif live.is_dir() and not live.is_symlink() and live.name not in ("assets", "acceptance-tests"):
            problems.append(f"release {path}: name each file, not the folder")
    for lesson in free:
        folder = root / lesson
        if any(values(read_json(folder / "progress.json") or {}).values()) or quiz_answers(folder):
            problems.append(f"{lesson} has progress: it is started")
        if lesson == current:
            problems.append(f"{lesson} is the current lesson: it is started")
        for name in tree(folder):
            if not GENERATED.match(name) and not is_released(f"{lesson}/{name}", release):
                problems.append(f"{lesson}/{name}: is this the student's file? If not, release it. If it is, the lesson is started")
    if problems:
        print("\n".join(f"error: {p}" for p in problems), file=sys.stderr)
        return 1

    files = backup / "files"
    files.mkdir(parents=True)
    for name in FOLDERS:
        if (root / name).is_dir():
            shutil.copytree(root / name, files / name, symlinks=True, ignore=shutil.ignore_patterns(*IGNORED))
    for name in ROOT_FILES:
        if (root / name).is_file():
            shutil.copy2(root / name, files / name)
    plan = {"root": str(root), "started": started, "not_started": free, "release": release}
    (backup / "plan.json").write_text(json.dumps(plan, indent=2), encoding="utf-8")
    try:
        git = subprocess.run(["git", "status", "--porcelain", "-uall"], cwd=root, capture_output=True, text=True)
        (backup / "git-status.txt").write_text(git.stdout, encoding="utf-8")
    except OSError:
        pass

    for lesson in started:
        progress = read_json(root / lesson / "progress.json") or {}
        if progress.get("isQuizCompleted") is True and not quiz_answers(root / lesson):
            print(f"warning: {lesson}: the quiz is complete, but the script found no answers. It cannot protect them")
    for path in release:
        commit = progress_commit(root, path)
        if commit:
            print(f"warning: release {path}: the student's commit \"{commit}\" changed this file. Make sure that it is not the student's")
    print(f"Backup: {backup}")
    print(f"{len(started)} started, {len(free)} not started, {len(lessons(root)) - len(started) - len(free)} must not change, {len(release)} released files")
    return 0


def check_same(old, new, name, errors, skip=lambda path: False):
    before, after = tree(old), tree(new)
    for path in sorted(before.keys() | after.keys()):
        if skip(path):
            continue
        if path not in after:
            errors.append(f"{name}/{path} was deleted")
        elif path not in before:
            errors.append(f"{name}/{path} is new, in a folder that must not change")
        elif not same(before[path], after[path]):
            errors.append(f"{name}/{path} changed")


def check_progress(old, new, lesson, errors):
    after = read_json(new / "progress.json")
    if after is None:
        errors.append(f"{lesson}/progress.json is missing or not valid")
        return
    before = read_json(old / "progress.json") or {}
    now = values(after)
    for item, done in values(before).items():
        if item not in now:
            errors.append(f"{lesson}/progress.json: {item} is missing")
        elif now[item] != done:
            errors.append(f"{lesson}/progress.json: {item} changed from {done} to {now[item]}".replace("True", "true").replace("False", "false"))
    errors += [f"{lesson}/progress.json: {item} is new, so it must be false" for item in now.keys() - values(before).keys() if now[item]]
    for key, folder in (("theory", "Theory"), ("exercises", "Exercises")):
        names = list(entries(before, key))
        if [n for n in entries(after, key) if n in names] != [n for n in names if n in entries(after, key)]:
            errors.append(f"{lesson}/progress.json: the order of {key} changed")
        for name in entries(after, key):
            if not (new / folder / name).is_dir() and ((old / folder / name).is_dir() or name not in names):
                errors.append(f"{lesson}/{folder}/{name} is in progress.json, but the folder does not exist")


def checked_items(path):
    """Return (checked, unchecked) items of PROGRESS.md."""
    text = path.read_text(encoding="utf-8") if path.is_file() else ""
    items = re.findall(r"^\s*[-*] \[([ xX])\]\s*(.*?)\s*$", text, re.M)
    return [t for mark, t in items if mark != " "], [t for mark, t in items if mark == " "]


def verify(root, args):
    files, plan = args.files, args.plan
    errors, notes = [], []
    old_lessons = lessons(files)
    errors += [f"{lesson} is a new folder" for lesson in lessons(root) if lesson not in old_lessons]
    for lesson in old_lessons:
        old, new = files / lesson, root / lesson
        if not new.is_dir():
            errors.append(f"{lesson} was deleted")
        elif lesson in plan["started"]:
            before, after = tree(old), tree(new)
            for path in sorted(before):
                full = f"{lesson}/{path}"
                gone = path not in after
                changed = gone or not same(before[path], after[path])
                if not changed or GENERATED.match(path):
                    continue
                verb = "was deleted" if gone else "changed"
                if is_released(full, plan["release"]):
                    notes.append(f"{full} {verb} (released in the plan)")
                else:
                    errors.append(f"{full} {verb}: it is the student's, or the plan did not release it")
            notes += [f"{lesson}/{path} is new" for path in sorted(after) if path not in before and not GENERATED.match(path)]
            check_progress(old, new, lesson, errors)
            answers = quiz_answers(new)
            for number, texts in quiz_answers(old).items():
                if not texts <= answers.get(number, set()):
                    errors.append(f"{lesson}: the student's answer to quiz question {number} changed or is missing")
        elif lesson in plan["not_started"]:
            progress = read_json(new / "progress.json")
            if progress is None:
                errors.append(f"{lesson}/progress.json is missing or not valid")
            elif any(values(progress).values()):
                errors.append(f"{lesson}/progress.json: a value is true, but the lesson is not started")
        else:
            check_same(old, new, lesson, errors)
        if lesson in [*plan["started"], *plan["not_started"]]:
            paths = tree(new)
            for path in sorted(paths):
                if path.endswith(".md") and GENERATED.match(path) and path[:-3] + ".html" in paths:
                    notes.append(f"{lesson}/{path}: the lesson has this page as .md and as .html")
    check_same(files / "Projects", root / "Projects", "Projects", errors, lambda p: re.fullmatch(r"[^/]+/progress\.json", p))
    check_same(files / "Teacher", root / "Teacher", "Teacher", errors)

    for path in sorted((files / "Projects").glob("*/progress.json")):
        name = path.relative_to(files)
        if (read_json(path) or {}).get("completed") is True and (read_json(root / name) or {}).get("completed") is not True:
            errors.append(f"{name.as_posix()}: completed is not true")
    before, after = read_json(files / "state.json") or {}, read_json(root / "state.json")
    if after is None and (files / "state.json").exists():
        errors.append("state.json is missing or not valid")
    for key in ("lesson", "project"):
        old = (before.get(key) or {}).get("current")
        if old and (files / old).is_dir() and ((after or {}).get(key) or {}).get("current") != old:
            errors.append(f"state.json: {key}.current changed")
    (checked, unchecked), (now, now_not) = checked_items(files / "PROGRESS.md"), checked_items(root / "PROGRESS.md")
    if len(now) < len(checked):
        errors.append(f"PROGRESS.md: {len(checked)} items were checked, now {len(now)}")
    errors += [f"PROGRESS.md: this item is not checked now: {t}" for t in sorted((set(checked) - set(unchecked)) & (set(now_not) - set(now)))]

    for message in notes:
        print(f"note: {message}")
    for message in errors:
        print(f"FAIL: {message}")
    print(f"{len(errors)} problems" if errors else "ok: the progress and the student's files are safe")
    return 1 if errors else 0


def clear(root, args):
    lesson = args.lesson.rstrip("/")
    errors = []
    if lesson not in args.plan["not_started"]:
        errors.append(f"{lesson} is not a --not-started lesson of the snapshot")
    else:
        check_same(args.files / lesson, root / lesson, lesson, errors)
        if lesson == current_lesson(root):
            errors.append(f"{lesson} is now the current lesson")
    if errors:
        print("\n".join(f"error: {e}" for e in errors) + "\nNothing was deleted.", file=sys.stderr)
        return 1
    shutil.rmtree(root / lesson)
    (root / lesson).mkdir()
    print(f"{lesson} is empty. The old files are in {args.files / lesson}")
    return 0


def restore(root, args):
    failed = 0
    for name in args.path:
        name = name.rstrip("/")
        live, saved = root / name, args.files / name
        exists = live.exists() or live.is_symlink()
        in_backup = saved.exists() or saved.is_symlink()
        parts = Path(name).parts
        allowed = not Path(name).is_absolute() and ".." not in parts and (
            name in ROOT_FILES or (len(parts) > 1 and parts[0] in FOLDERS))
        if not allowed or not (exists or in_backup):
            print(f"error: {name}: it is not in the backup", file=sys.stderr)
            failed = 1
            continue
        if exists:
            target, n = args.backup_path / "replaced" / name, 1
            while target.exists() or target.is_symlink():
                n += 1
                target = args.backup_path / "replaced" / f"{name}.{n}"
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(live), str(target))
        live.parent.mkdir(parents=True, exist_ok=True)
        if saved.is_dir() and not saved.is_symlink():
            shutil.copytree(saved, live, symlinks=True)
        elif in_backup:
            shutil.copy2(saved, live, follow_symlinks=False)
        print(f"restored {name}" if in_backup else f"removed {name} (it was not in the backup)")
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("scan")
    for name in ("snapshot", "verify", "clear", "restore"):
        commands.add_parser(name).add_argument("backup")
    for option in ("--started", "--not-started", "--release"):
        commands.choices["snapshot"].add_argument(option, nargs="+", action="extend", default=[])
    commands.choices["clear"].add_argument("lesson")
    commands.choices["restore"].add_argument("path", nargs="+")
    args = parser.parse_args()
    root = Path.cwd().resolve()
    if args.command in ("verify", "clear", "restore"):
        args.backup_path = Path(args.backup).resolve()
        args.files = args.backup_path / "files"
        args.plan = read_json(args.backup_path / "plan.json")
        if args.plan is None:
            print(f"error: {args.backup_path} is not a backup of this script", file=sys.stderr)
            return 1
        if Path(args.plan["root"]) != root:
            print(f"error: run this from {args.plan['root']}", file=sys.stderr)
            return 1
    elif not (root / "Lessons").is_dir():
        print(f"error: {root} has no Lessons folder", file=sys.stderr)
        return 1
    return {"scan": scan, "snapshot": snapshot, "verify": verify, "clear": clear, "restore": restore}[args.command](root, args)


if __name__ == "__main__":
    sys.exit(main())
