# alf-study-skills

A collection of Claude Code commands, skills, and agents. They help you study a technical subject in a dedicated **study repository**. Claude writes lessons, exercises, and quizzes for you. Then it checks your work and records your progress.

## What you need

- [Claude Code](https://code.claude.com/docs)
- Python 3 (for the install script, and for the home page of the study repository)
- Git

## Set up a study repository

The clone of this repository becomes your study repository. The commands, skills, and agents go into its `.claude/` folder. Claude Code then finds them.

### 1. Clone this repository

Clone into a folder with the name of your subject. For example, `java-study`:

```bash
git clone https://github.com/FigueiroaAndre/alf-study-skills.git java-study
```

### 2. Run the install script

```bash
cd java-study
python3 scripts/install-claude.py
```

The script asks you to confirm. Then it does these steps:

1. It installs the commands, skills, and agents into `.claude/`.
2. It keeps `update-skills.py` in the `scripts/` folder.
3. It deletes the files and the Git history of `alf-study-skills` from the folder. Files that Git does not track stay.
4. It starts a new Git repository (`git init`).

At the end, the folder contains only `.claude/`, `scripts/update-skills.py`, and the new `.git/`.

To see what the script copies and deletes, without any change, add `--dry-run`. To skip the question, add `--yes`.

> **Note:** The script stops if the clone has changes that are not committed, commits that are not pushed, stashes, or linked worktrees. This protects your work if you change the skills in that clone.

### 3. Start Claude Code

Start Claude Code in `java-study`:

```bash
claude
```

Type `/` to see the list of commands. Make sure that `/bootstrap` is in the list.

### 4. Run the bootstrap skill

Run `/bootstrap`. You can add the subject and your background after the command. This gives Claude the facts, so it asks fewer questions:

```
/bootstrap I am a senior fullstack engineer (TypeScript, Python). I never used Java. I want to learn Java, then Spring, to get a backend job.
```

The bootstrap skill does these steps:

1. It asks for your language, if it cannot find it from your message. It asks this question first, and alone. For some languages, it then asks for the variant, e.g. Brazilian or European Portuguese.
2. It asks for the facts that it does not have: the subject, your background, your experience with the subject, and your goals.
3. It asks for your operating system. It also asks if you need instructions to set up the development environment, and for your preferences (for example, an editor or IDE).
4. It asks you to confirm the version of the subject and the scope.
5. It writes a short paragraph about you: your experience and your goals. It shows a summary. You confirm it.
6. It creates `CLAUDE.md` with your study profile (language, subject, and the paragraph about you), your operating system in the `## Study environment` section, and one rule: the agent communicates in your language, with about 80% of ASD-STE100 (Simplified Technical English), or an adaptation of it for other languages.
7. It creates `state.json`. This file tracks the current lesson and the current project.
8. It starts the `roadmap-builder` agent. The agent creates `ROADMAP.md`. If you need the setup instructions, lesson 1.1 is the setup of the development environment on your operating system.
9. It creates `PROGRESS.md`, a checklist that follows `ROADMAP.md`.
10. It writes `README.md` in the study repository. This file tells you how to use the skills, so you do not have to come back to this repository. If your language is not English, it translates the file to your language.
11. It creates `index.html`, the home page of the study repository. Open it in your browser. It shows the roadmap, your progress, and links to the lessons. The other commands keep it up to date.

You can edit `ROADMAP.md` and `PROGRESS.md` after bootstrap.

### 7. Optional: add teaching guidance

Add your teaching preferences to the `CLAUDE.md` file at the root of `java-study`. Do not remove the `## Study profile` and `## Study environment` sections. For example: "Compare each Java concept to TypeScript." `/new-lesson` follows this file when it writes the theory.

### 8. Commit the setup

Run `/commit`. It commits the setup files with a Conventional Commits subject line.

## Study

After setup, use these commands in a loop:

| Command | What it does |
| --- | --- |
| `/new-lesson [subject]` | Creates a lesson: theory topics with small practice exercises, exercises with test files, a quiz, and a project proposal. The project is a small, usable program that you build from scratch. It can come with acceptance tests. The lesson is a set of HTML pages that you open in your browser. It adds tables, diagrams, interactive demos, and support files (e.g. a Docker Compose file for a database) only when they help. With no subject, it uses the next `ROADMAP.md` subsection that has no lesson in `Lessons/`. It does not change the current lesson. At the end, it asks if you want to select the new lesson. |
| `/create-multiple-lessons <number>` | Creates the next lessons of the roadmap, e.g. `/create-multiple-lessons 3`. One sub-agent creates each lesson with `/new-lesson`, one after the other. It does not change the current lesson. If a lesson fails, it stops and tells you. |
| `/select-lesson [lesson]` | Selects the current lesson, for `/check-progress`. You can give a folder name, a lesson number, a roadmap subsection, or a subject. With no argument, it selects the next lesson of the roadmap. If the current lesson is not complete, it asks if you want to keep it. If the lesson does not exist, it offers to create it with `/new-lesson`. |
| `/check-progress [request]` | Checks the current lesson: the practice of each theory topic, the exercises, and the quiz. One `lesson-checker` agent checks each theory topic and each exercise, and one agent checks the whole quiz. The agents run in parallel. It gives feedback and updates your progress. At the end, it runs `/commit` to record your progress. It does not give the solution of an exercise, unless you ask for it. It does not check the project: `/check-project` does that. |
| `/check-project [request]` | Checks the project of the current lesson. One `lesson-project-checker` agent runs the project and its acceptance tests. It checks each requirement, and checks that your code uses the concepts of the lesson. It gives feedback and updates your progress. At the end, it runs `/commit`. |
| `/teacher [question]` | Helps you learn the subject, at your level. It does not only give the answer: it guides you to it with questions, analogies, and examples. It does not give the solution of an exercise, a practice exercise, or a quiz question. It gives hints instead. If the question is about a lesson that you did not study yet, it tells you, and asks if you want to continue. It does not change your files. When a diagram, a page, or a setup to try helps, it creates it in `Teacher/`. |
| `/recap` | Reminds you of your latest progress and tells you the most likely next step. You do not have to read `state.json`, `progress.json` or the git log. It does not change your files. |
| `/commit` | Commits your changes. Each completed theory topic, exercise, quiz, lesson, or project gets its own progress commit. All other changes get a Conventional Commits subject line. If git is not set up, it does nothing. |
| `/bootstrap-update` | Updates a study repository that an older version of the skills set up. See [Update the installed files](#update-the-installed-files). |
| `/update-lessons [lessons]` | Updates the lessons that exist to a new version of the skills, and keeps your progress. It also updates the root files, as `/bootstrap-update` does. See [Update the lessons](#update-the-lessons). |

### Track your progress with git

`/commit` writes progress commits with this template:

```
progress(<lesson or project folder>): <complete | work on> <item>
```

The item is `theory <N>_<topic>`, `exercise <N>_<name>`, `quiz`, `lesson`, or `project`. Each commit records exactly one item. For example, after `/check-progress` completes a theory topic, an exercise, and the lesson, `/commit` makes three commits:

```
progress(03_records): complete theory 2_compact_constructors
progress(03_records): complete exercise 4_bank_account
progress(03_records): complete lesson
```

To see your progress and your consistency, run:

```bash
git log --format='%ad %s' --date=short --grep='^progress('
```

[STRUCTURE.md](STRUCTURE.md) describes all the files and folders that the commands read and write.

## Update the installed files

To get a new version, run this command in the study repository:

```bash
python3 scripts/update-skills.py
```

The script clones `alf-study-skills` into a temporary folder. It runs the install script of that clone on your study repository. The files that already exist are replaced. Then it deletes the temporary folder. You do not need another clone on your machine.

To see the list of files without any change, add `--dry-run`.

The script installs the `main` branch. To test a different branch before its merge, add `--branch`:

```bash
python3 scripts/update-skills.py --branch <branch>
```

The branch must be on GitHub. To go back to `main`, run the script again without `--branch`. The script does not delete files, so a skill that exists only in the other branch stays in `.claude/skills/`. Delete its folder yourself.

**A study repository without `scripts/update-skills.py`:** clone `alf-study-skills` one time, and run its install script with the path of your study repository. Then delete the clone.

```bash
git clone https://github.com/FigueiroaAndre/alf-study-skills.git
python3 alf-study-skills/scripts/install-claude.py java-study
```

A new version can change the structure of the study repository, and the format of the lessons. Then start Claude Code in the study repository, and run one of these commands:

- `/update-lessons` updates everything: the lessons and the root files.
- `/bootstrap-update` updates only the root files and the format of the progress files. It never changes the content of the lessons.

If Claude Code was open during the install, close it and start it again. Then it finds the new agents.

### Update the lessons

Run `/update-lessons`. It treats each lesson by its progress:

| Lesson | What happens |
| --- | --- |
| Completed | Nothing. No file changes. |
| Started (the current lesson, and each lesson with some of your work) | The pages, the quiz, and the test files are updated, also for the items that you completed. Your progress, your code, and your answers stay. |
| Not started | It is updated, or deleted and written again. |

The skill does these steps:

1. It finds what is outdated, and shows a plan. With `/update-lessons --check`, it stops here and changes nothing.
2. It asks you to confirm the plan. Commit your work before this step. Do not work in the lessons until the update is finished.
3. It copies the lessons to a temporary directory, as a backup.
4. It starts agents that update the root files and the lessons. After each lesson, a script compares your files, your answers, and your progress with the backup.
5. It asks if you want to commit the update. It does not make progress commits for the update.

### Update only the root files

Run `/bootstrap-update`:

```
/bootstrap-update
```

The bootstrap-update skill does these steps:

1. It finds what is outdated. For example: the study profile is in `state.json` and not in `CLAUDE.md`, `CLAUDE.md` has no `## Study environment` section, the JSON keys use PascalCase, a `progress.json` file has no `theory` list or no `isProjectCompleted` key, `PROGRESS.md` has an old heading format, `README.md` is missing, or old commands are in `.claude/commands/`.
2. It shows the list of problems and the planned fixes. With `/bootstrap-update --check`, it stops here and changes nothing.
3. It asks only for the facts that it does not have, with the same questions as `/bootstrap` (for example, your language and your operating system). It also asks before it replaces or deletes a file that you can have changed.
4. It shows a summary. You confirm it.
5. It updates the files. It never changes the content of the lessons (`/update-lessons` does that), and it never removes progress. It changes only `CLAUDE.md`, `state.json`, the `progress.json` files, the headings and the checkboxes of `ROADMAP.md` and `PROGRESS.md`, `README.md`, the home page `index.html`, and the old command files.
6. It asks if you want to commit the update. It does not make progress commits for the update.
