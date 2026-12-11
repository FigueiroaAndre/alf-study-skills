---
name: update-lessons
description: Update a study repository after a new version of the study skills is installed, so that the lessons that exist use the current format and rules. It starts agents that plan and make the changes. Completed lessons do not change. Lessons that the student started (also the current lesson) are updated and keep all the progress and the student's files. Lessons that are not started are updated or created again. It also updates the root files (as bootstrap-update does) and the home page. Use when the user runs /update-lessons, after they install or update the skills in a study repository, or when they ask to convert, migrate or update old lessons to the new format.
argument-hint: [--check] [lessons to update, e.g. 06; all by default]
---

Update the lessons of the study repository to the current skills. All paths below are relative to the root of the **study repository** (the current working directory). This skill works for any change of the skills, and any subject of study.

`<skills>` is the folder that has the folder of this skill (`.claude/skills`, or `~/.claude/skills`). `<agents>` is the `agents` folder next to it. `<guard>` is `<skills>/update-lessons/scripts/lesson_guard.py`. `<backup>` is `<scratchpad>/update-lessons/<date and time>`, or a new temporary directory. It is always outside the study repository. Use absolute paths in the prompts.

## Rules

- **You are the orchestrator.** You never create, edit, move or delete a file in the study repository, also not for a small correction. Agents do all the changes. You read, ask, start agents, run `<guard>` with `scan`, `snapshot` and `verify` (they write only in `<backup>`), and commit at the end.
- **Keep your context small.** Do not read the pages of the lessons. Read the skills, the root files, and the reports.
- **Agents cannot ask the user, and cannot start agents.** Ask all the questions before step 4. Put all that an agent needs in its prompt.
- Two agents that run at the same time never write the same file.
- **Completed lessons:** no file changes, also not `progress.json`.
- **Started lessons:** the progress and the student's files stay as they are. The current lesson counts as started, also if it has no work yet.
- **When an agent fails:** start it again one time, with the problem in the prompt. If it fails again, start a `lesson-updater` agent with the task `restore` for that lesson, go on with the next lesson, and report it.

## 0. Read the context

- Read `CLAUDE.md`. Use the language of the study profile when you talk to the user, and follow the language rule. If there is no `CLAUDE.md`, and no `Lessons/` folder, tell the user to run `/bootstrap` and stop.
- If there is no `Lessons/` folder, or it has no lessons, only the root files can be outdated. Tell the user to run `/bootstrap-update`, and stop.
- Read `<skills>/new-lesson/SKILL.md` and `<skills>/bootstrap-update/SKILL.md`. You need their steps below.
- If the agents `lesson-update-planner` and `lesson-updater` are not available, or Python 3 is missing, tell the user and stop. After an install, Claude Code must start again to find new agents. Without Python, nothing protects the student's files.
- If `$ARGUMENTS` has `--check`, you only report: stop after step 2. The rest of `$ARGUMENTS` limits the lessons.
- If git is set up, run `git status --porcelain`. If there are changes outside `.claude/`, ask the user (with the question tool, not with `--check`): "Commit them first" (recommended: invoke the `commit` skill), "Continue without a commit" or "Stop". On no answer, stop. If `Lessons/` has files that git ignores or does not track, say so: for them, the backup is the only copy.

## 1. Find what is outdated

Run `python3 <guard> scan`. It shows which lessons are `completed`, `started` or `unknown`. Skip the completed lessons.

Start these agents **in one message**, with the Agent tool:

**One `lesson-update-planner` agent for each other lesson:**

```
Plan the update of a lesson in the study repository at <absolute path>.
Lesson folder: Lessons/<NN>_<subject>
Skills folder: <skills>
Agents folder: <agents>
Scan: <the lines of the scan for this lesson>
```

**One `general-purpose` agent for the root files:**

```
Plan the update of the root files of the study repository at <absolute path>. Do not change any file. You cannot ask the user questions.
Read <skills>/bootstrap-update/SKILL.md, and do its steps 0 and 1, but skip the questions, the git check, and step 1.3: other agents plan the files in Lessons/.
Also compare the other root files and folders that the skills in <skills> use now (e.g. page-assets/ and index.html) with the files that exist. For page-assets/, compare lesson.css and lesson.js with <skills>/new-lesson/assets/.
Reply only with: each file that is outdated, with the planned fix; the files in .claude/ that step 1.7 is about; the facts that are missing; and each question of its step 3 that applies, with its options, the recommended one first. Write "Up to date" if there is nothing to fix.
```

If `.claude/skills/` is incomplete (step 1.7), tell the user to run the install script again, and stop.

## 2. Show the plan

If nothing is outdated, tell the user that all is up to date, and stop. Do not change anything.

Show a short table: each lesson, its state, the action, and the reason in a few words. The action is **skip** (completed), **up to date**, **update**, or **recreate** (a lesson that is not started: the folder is deleted and written again). Below it, list:

- the root files to update, and the fixes,
- for each started lesson, the released files. Say that all the other files of the student stay as they are,
- for each lesson to recreate, that its folder will be deleted.

With `--check`, stop here.

## 3. Ask one time

Ask the questions of the planners with the question tool. The language question (step 3.1 of `bootstrap-update`) comes first and alone, if it applies. If the user tells you that a lesson is complete, skip it, and say in the report that `/bootstrap-update` can mark it as complete.

In the last call, ask "Update the study repository with this plan?" with "Yes, update", "Change the plan" and "Stop". Tell the user not to work in the lessons until you finish. On "Stop" (or no answer), stop without changes.

## 4. Make the backup

Run this from the study repository, with only the lessons that have the action "update" or "recreate":

```bash
python3 <guard> snapshot <backup> --started <lessons> --not-started <lessons> --release <files>
```

Leave out an option with no values. The other lessons must not change, and the script checks that too. If it reports an error, do not continue: it found progress or a student file that the plan did not see. Start the planner of that lesson again with the error, or treat the lesson as started. If it prints a warning, tell the user, and go on only if the user agrees. If the plan changes, show the change to the user and ask again.

## 5. Update the root files

- If the user chose a new `ROADMAP.md`, first start the `roadmap-builder` agent, as step 7 of `<skills>/bootstrap/SKILL.md` says.
- Start one `general-purpose` agent, and wait for it. The lessons need the new root files.

```
Update the root files of the study repository at <absolute path>. The user confirmed this plan:
<the fixes, and the answers of the user>
Read <skills>/bootstrap-update/SKILL.md, and do its steps 5 and 6 for these fixes. You cannot ask the user questions. Do not change any file in Lessons/ (skip step 5.3). Do not commit. Always do step 5.7 (the home page and page-assets/).
Reply only with: the files that you changed, and the problems.
```

## 6. Update the lessons

Do one lesson at a time: the current lesson first, then the others in folder order. After each lesson, do step 7.

### 6.1 Update

Start `lesson-updater` agents, only for the parts that are outdated, in this order. Wait for all the agents of a line before you start the next line:

1. `theory`.
2. `quiz`, one `exercise <N>_<name>` for each exercise, and `project`, all in one message.
3. `start page`. Do this always.

```
Task: <task>
Repository: <absolute path>
Lesson folder: Lessons/<NN>_<subject> (<started | not started>)
State of the item: <complete | started | not started, from the planner>
What is outdated: <the line of the planner for this part>
Released files: <the files of this part that may change or be deleted, or none>
Student files: <the files of this part, or none>
Answers of the user: <only those about this part, or none>
Lesson pages guide: <skills>/new-lesson/references/html-pages.md
Support assets guide: <skills>/new-lesson/references/support-assets.md
Skills folder: <skills>
Agents folder: <agents>
Guard script: <guard>
Backup folder: <backup>
```

### 6.2 Recreate

Use the process of `<skills>/new-lesson/SKILL.md`, with these differences: you write no files, the lesson folder keeps its name, and the lesson covers the same subsection. For each `lesson-updater` agent, use the prompt of 6.1.

1. Start a `lesson-updater` agent with the task `prepare`. It deletes the old lesson, only if nothing changed after the backup.
2. Plan the topics as step 2 of `new-lesson` says, from the subsection in `ROADMAP.md`. If the lesson covers `none`, use the topics from the planner. Start the `lesson-theory-writer` agent, with the prompt of step 4.
3. In one message, start the `lesson-quiz-writer` agent (step 5.1), and a `lesson-updater` agent with the task `plan exercises` and a temporary directory. When you have the plan, start the exercise agents and the project agent, with the prompts of step 5.3.
4. When all of them finish, start a `lesson-updater` agent with the task `finish`. If it reports a part that failed, start the writer of that part again one time, and then `finish` again. The project is optional, as in step 6.2 of `new-lesson`.

## 7. Verify the lesson

Run `python3 <guard> verify <backup>`.

- **`FAIL`:** something of the student changed. Do not start the next lesson.
  - If the user can have changed the file themselves during the update, ask first: a restore puts the old version back.
  - Otherwise, start a `lesson-updater` agent with the task `restore` and the paths in the message, and verify again. Restore one file if you can, and the whole lesson if you cannot (e.g. for the quiz answers or `progress.json`). Then do the failed part again, one time.
  - If the script cannot read the new format (e.g. the skills have a new place for the answers), say so to the user, and start a `general-purpose` agent that compares the file with `<backup>/files/`, and changes nothing.
- **`note`:** check that the plan expects it. A page that exists as `.md` and as `.html` is a problem: start the agent of that part again. A `new` file must be a file that the skills write, not build output.

Also run `python3 <skills>/new-lesson/scripts/check_pages.py --strict <lesson>`. If it fails, start the `start page` agent again with the errors.

## 8. Finish

1. Start one `general-purpose` agent that builds the home page, as "The home page" in `<skills>/new-lesson/references/html-pages.md` says, and changes nothing else. The statuses of the lessons can be new.
2. Run `python3 <guard> verify <backup>` one last time.
3. Report, in a few lines:
   - Each lesson: skipped, up to date, updated (which parts), created again, or failed (and that the old version is back).
   - The root files that changed.
   - "Your progress and your files are safe", only if the last `verify` passed. Otherwise, what is wrong.
   - What the agents could not check, and what the user must do.
   - The path of `<backup>/files/`. The user can delete it, but a temporary directory can also disappear.

## 9. Commit

Skip this step if git is not set up (see step 0 of the `commit` skill).

Ask if the user wants to commit the update: "Commit the update" or "Do not commit". On "Commit the update", commit directly with `git`. Do not use the `commit` skill: it reads the new files as study progress, and this update is not progress.

`<backup>/git-status.txt` lists the changes that were there before the update. They are the user's work, so:

- Never stage a file in that list, except the files in `.claude/`.
- Do not commit a lesson that has a file in that list. Tell the user to commit it with `/commit` when they are ready.

Make one commit for each group, with a Conventional Commits subject line only (no body, no footer). Stage the deleted files too. Before each commit, check the list of staged files:

1. `chore: update study skills`: `.claude/` and `page-assets/`.
2. The groups of step 8 of `bootstrap-update`, for the root files. The home page comes last.
3. For each lesson: `refactor(lessons): update lesson <NN>_<subject> to the current skills`, or `feat(lessons): recreate lesson <NN>_<subject>`. Stage `Lessons/<NN>_<subject>`.

Show the user the list of commits.
