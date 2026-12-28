---
name: create-multiple-lessons
description: Create several lessons of the study repository in one run. The argument is the number of lessons. It starts one sub-agent for each lesson, one after the other, and each sub-agent runs the new-lesson skill to create the next lesson of the roadmap. It does not change the current lesson. Use when the user runs /create-multiple-lessons, or asks for more than one new lesson (e.g. "create the next 3 lessons").
argument-hint: <number of lessons>
---

Create the next lessons of the roadmap, one at a time. All paths below are relative to the root of the **study repository** (the current working directory).

You are the orchestrator. The sub-agents create the lessons. Do not write lesson files yourself, and do not read the pages of the lessons: this keeps your context small.

## 0. Read the context

- Read `CLAUDE.md`. If it has no `## Study profile` section, or `ROADMAP.md` is missing, tell the user to run `/bootstrap` and stop. Use the language of the study profile when you talk to the user, and follow the language rule.
- Get the number of lessons from `$ARGUMENTS`. It is a whole number, 1 or more. If there is no valid number, ask the user (with the question tool) how many lessons to create. On no answer, stop.
- This skill always follows the order of the roadmap. If the user asks for a specific subject, tell them to run `/new-lesson <subject>` for it, and stop.
- Read `state.json`, if it exists. Remember the value of `lesson.current`.
- List the folders in `Lessons/`. Find the `####` subsections of `ROADMAP.md` that no lesson covers, as steps 0 and 1 of `../new-lesson/SKILL.md` (relative to the folder of this skill) say.
  - If there are none, tell the user that every subsection of the roadmap has a lesson, and stop.
  - If there are fewer than the user asked for, create only those, and tell the user.

Tell the user which subsections will become lessons, in order. Then continue. Do not wait for an answer.

## 1. Create the lessons

Do these steps for each lesson. **Never run two of these sub-agents at the same time**: each one finds the next lesson from the folders that exist in `Lessons/`.

1. Start one new `general-purpose` agent with the Agent tool. Use this prompt:

   ```
   Create one lesson in the study repository at <absolute path of the current working directory>.
   Invoke the `new-lesson` skill with the Skill tool, with the arguments `--no-select`. Follow all its steps yourself, until the lesson is complete.
   - Create only one lesson. Do not change `state.json`, and do not invoke the `select-lesson` skill.
   - You cannot ask the user questions.
   - The skill tells you to start other agents. Use the Agent tool for them. If you do not have the Agent tool, stop before you create any file, and report it.
   - Do not finish while an agent that you started still runs. Wait for its result, and do the checks of the skill.
   - Do not commit.
   Reply with: "Done" or "Failed", the lesson folder, the roadmap subsection that it covers, the report of step 9 of the skill in a few lines, and the problems.
   ```

2. Wait until the agent finishes and you have its report. If it runs in the background, wait for its notification. Do not start the next agent before that.
3. Check that `Lessons/` has exactly one new folder, and that the folder has `index.html` and a valid `progress.json`. `new-lesson` writes these two files last.
4. If the check passes and the agent reports "Done", tell the user in one line which lesson is ready, and how many are left. Then start the next lesson.

**If a lesson fails, stop.** Do not start the next sub-agent, and do not try again: a lesson folder that is not finished counts as covered, so the next sub-agent skips its subsection. Do not delete the folder. Go to step 2.

## 2. Check the current lesson

Read `state.json` again. `lesson.current` must have the same value as in step 0. If it is different, do not correct it without a question: the user can have changed it during the run. Tell the user the old and the new value, and ask (with the question tool) if they want to put the old value back. If they do, invoke the `select-lesson` skill with the old lesson folder and `--yes`. If there was no current lesson before, set `lesson.current` to `null` and `lesson.completed` to `false`.

## 3. Report

Reply with:

- Each new lesson, in order: the path of its start page (`Lessons/<NN>_<subject>/index.html`), the roadmap subsection that it covers, the setup or tools that it needs, and what the agents could not check.
- If a lesson failed: the problem, the folder that is not finished, and how many lessons were not created. Tell the user to delete that folder, and to run `/create-multiple-lessons <number that is left>` again.
- The current lesson, and that it did not change. Tell the user that `/select-lesson` selects a different lesson when they are ready.
