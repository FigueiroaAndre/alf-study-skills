#!/usr/bin/env python3
"""Update the study skills of this study repository.

The install script puts this file in the scripts/ folder of the study repository.
It clones alf-study-skills into a temporary directory, runs the install
script of that clone on the study repository, and then deletes the clone.

Usage:
    python3 scripts/update-skills.py
    python3 scripts/update-skills.py --dry-run
    python3 scripts/update-skills.py --branch my-branch   # test a branch before its merge

This script uses only the Python standard library and Git.
"""

import argparse
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_URL = "https://github.com/FigueiroaAndre/alf-study-skills.git"


def remove_tree(path):
    """Delete a folder. Git makes some files read-only, and Windows keeps them."""
    for root, _, files in os.walk(path):
        for name in files:
            file = os.path.join(root, name)
            if not os.path.islink(file):
                os.chmod(file, stat.S_IREAD | stat.S_IWRITE)
    shutil.rmtree(path)


def main():
    parser = argparse.ArgumentParser(description="Update the study skills of this study repository.")
    parser.add_argument("--dry-run", action="store_true", help="Print what would be copied. Do not write any file.")
    parser.add_argument("--repo", default=REPO_URL, help="Repository to clone (default: %(default)s).")
    parser.add_argument("--branch", help="Branch or tag to install (default: the default branch of the repository).")
    args = parser.parse_args()

    study_dir = Path(__file__).resolve().parent.parent
    temp_dir = Path(tempfile.mkdtemp(prefix="alf-study-skills-"))
    try:
        clone = temp_dir / "repo"
        clone_command = ["git", "clone", "--quiet", "--depth", "1"]
        if args.branch:
            clone_command.append(f"--branch={args.branch}")
        clone_command += [args.repo, str(clone)]
        try:
            subprocess.run(clone_command, check=True)
        except (OSError, subprocess.CalledProcessError) as error:
            print(f"error: cannot clone {args.repo}: {error}", file=sys.stderr)
            return 1
        command = [sys.executable, str(clone / "scripts" / "install-claude.py"), str(study_dir)]
        if args.dry_run:
            command.append("--dry-run")
        return subprocess.run(command).returncode
    finally:
        remove_tree(temp_dir)


if __name__ == "__main__":
    sys.exit(main())
