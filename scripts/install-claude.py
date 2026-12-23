#!/usr/bin/env python3
"""Install the commands, skills and agents of this repository for Claude Code.

Source layout (in this repository):
    commands/<name>.md          -> <dest>/commands/<name>.md
    skills/<name>/SKILL.md      -> <dest>/skills/<name>/SKILL.md (whole folder)
    agents/<name>.md            -> <dest>/agents/<name>.md

<dest> is `<target>/.claude` for a project, or `~/.claude` with --global.
A project also gets `scripts/update-skills.py`.

When the target is this repository (a fresh clone), the script turns the clone
into a study repository. It installs the files, deletes the files and the Git
history of this repository, and starts a new Git repository.

Usage:
    python3 scripts/install-claude.py                  # in a fresh clone: turn it into a study repository
    python3 scripts/install-claude.py path/to/study-repo
    python3 scripts/install-claude.py --global
    python3 scripts/install-claude.py --dry-run

This script uses only the Python standard library. It works on Windows,
macOS and Linux.
"""

import argparse
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
IGNORED_NAMES = {".gitkeep", ".DS_Store"}
UPDATE_SCRIPT = Path("scripts") / "update-skills.py"


def parse_args():
    parser = argparse.ArgumentParser(
        description="Install the commands, skills and agents of this repository for Claude Code."
    )
    parser.add_argument(
        "target",
        nargs="?",
        default=".",
        help="Project directory that receives the .claude folder (default: current directory).",
    )
    parser.add_argument(
        "--global",
        dest="use_global",
        action="store_true",
        help="Install in ~/.claude instead of a project.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print what would be copied and deleted. Do not change any file.",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Do not ask for confirmation before the clone becomes a study repository.",
    )
    return parser.parse_args()


installed = set()


def copy_file(src, dst, dry_run):
    installed.add(dst)
    print(f"  {src.relative_to(REPO_ROOT)} -> {dst}")
    # In a fresh clone, the update script is already in its place.
    if dry_run or src == dst:
        return
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)


def install_commands(dest, dry_run):
    """commands/*.md -> <dest>/commands/*.md"""
    return install_markdown_files(REPO_ROOT / "commands", dest / "commands", dry_run)


def install_agents(dest, dry_run):
    """agents/*.md -> <dest>/agents/*.md"""
    return install_markdown_files(REPO_ROOT / "agents", dest / "agents", dry_run)


def install_markdown_files(src_dir, dst_dir, dry_run):
    count = 0
    if not src_dir.is_dir():
        return count
    for src in sorted(src_dir.glob("*.md")):
        copy_file(src, dst_dir / src.name, dry_run)
        count += 1
    return count


def install_skills(dest, dry_run):
    """skills/<name>/ -> <dest>/skills/<name>/ (every file, same structure)"""
    count = 0
    src_dir = REPO_ROOT / "skills"
    if not src_dir.is_dir():
        return count
    for skill in sorted(p for p in src_dir.iterdir() if p.is_dir()):
        if not (skill / "SKILL.md").is_file():
            print(f"  skip {skill.relative_to(REPO_ROOT)} (no SKILL.md)")
            continue
        for src in sorted(p for p in skill.rglob("*") if p.is_file()):
            if src.name in IGNORED_NAMES:
                continue
            copy_file(src, dest / "skills" / skill.name / src.relative_to(skill), dry_run)
        count += 1
    return count


def git(*args):
    result = subprocess.run(
        ["git", "-C", str(REPO_ROOT), *args], capture_output=True, text=True, check=True
    )
    return result.stdout


def find_unsaved_work():
    """Reasons why it is not safe to delete the Git history of this clone."""
    if not (REPO_ROOT / ".git").is_dir():
        return ["this folder is not a normal Git clone"]
    checks = [
        (("status", "--porcelain"), "there are changes that are not committed"),
        (("log", "--branches", "HEAD", "--not", "--remotes", "--oneline"), "there are commits that are not pushed"),
        (("stash", "list"), "there are stashes"),
    ]
    reasons = [reason for args, reason in checks if git(*args).strip()]
    if git("worktree", "list", "--porcelain").count("worktree ") > 1:
        reasons.append("there are linked worktrees")
    return reasons


def make_writable_and_retry(function, path, _):
    """Git makes some files read-only, and Windows does not delete them."""
    os.chmod(path, stat.S_IWRITE)
    function(path)


def remove_repository(installed, dry_run):
    """Delete the tracked files (except the installed ones) and the Git history.

    Files that Git does not track stay.
    """
    tracked = [REPO_ROOT / name for name in git("ls-files", "-z").split("\0") if name]
    removed = [path for path in tracked if path not in installed]
    for path in removed:
        print(f"  delete {path.relative_to(REPO_ROOT)}")
    print("  delete .git")
    if dry_run:
        return
    for path in removed:
        path.unlink()
    folders = {parent for path in removed for parent in path.parents if REPO_ROOT in parent.parents}
    for folder in sorted(folders, key=lambda p: len(p.parts), reverse=True):
        if not any(folder.iterdir()):
            folder.rmdir()
    shutil.rmtree(REPO_ROOT / ".git", onerror=make_writable_and_retry)


def confirm():
    print(f"This turns {REPO_ROOT} into a study repository.")
    print("It deletes the files and the Git history of alf-study-skills in this folder.")
    try:
        return input("Continue? [y/N] ").strip().lower() in {"y", "yes"}
    except EOFError:
        return False


def main():
    args = parse_args()
    in_place = False
    if args.use_global:
        dest = Path.home() / ".claude"
    else:
        target = Path(args.target).expanduser().resolve()
        if not target.is_dir():
            print(f"error: target directory does not exist: {target}", file=sys.stderr)
            return 1
        in_place = target == REPO_ROOT
        dest = target / ".claude"

    prefix = "[dry run] " if args.dry_run else ""
    if in_place and not args.dry_run:
        reasons = find_unsaved_work()
        if reasons:
            print(f"error: cannot turn this clone into a study repository: {'; '.join(reasons)}.", file=sys.stderr)
            return 1
        if not (args.yes or confirm()):
            print("Stopped. No file changed.")
            return 1

    print(f"{prefix}Installing into {dest}")

    print("Commands:")
    commands = install_commands(dest, args.dry_run)
    print("Skills:")
    skills = install_skills(dest, args.dry_run)
    print("Agents:")
    agents = install_agents(dest, args.dry_run)

    if not args.use_global:
        print("Update script:")
        copy_file(REPO_ROOT / UPDATE_SCRIPT, target / UPDATE_SCRIPT, args.dry_run)

    print(f"{prefix}Done: {commands} commands, {skills} skills, {agents} agents.")

    if in_place:
        print("Removing the alf-study-skills repository:")
        remove_repository(installed, args.dry_run)
        if not args.dry_run:
            subprocess.run(["git", "init", "--quiet", str(REPO_ROOT)], check=True)
            print("Started a new Git repository. Run `claude` here, then run /bootstrap.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
