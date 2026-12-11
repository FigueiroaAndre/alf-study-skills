---
name: check-project
description: Check the project of the current lesson of the study repository (Lessons/<NN>_<subject>/Project/). The lesson-project-checker agent runs the project and its acceptance tests, checks each requirement and each concept to apply of project.html, and gives feedback. Then the skill updates isProjectCompleted in progress.json and the status in the start page (index.html) of the lesson, completes the lesson if all its items are complete, and commits the progress with the commit skill. Use when the user runs /check-project or wants their lesson project checked.
argument-hint: [optional: "show solution", or a part of the project to focus on]
---

Check the student's project in the **current lesson** and update the progress. All paths below are relative to the root of the **study repository** (the current working directory).

## 0. Read the context

- Read `CLAUDE.md`. Use the language of the study profile when you talk to the user, and follow the language rule. If there is no study profile, tell the user to run `/bootstrap` and stop.
- Read `state.json`. If `lesson.current` is `null` or missing, or its folder does not exist, tell the user that there is no current lesson. Tell them to run `/select-lesson` or `/new-lesson`, and stop.
- Read `<lesson.current>/progress.json`.
- The proposal is `Project/project.html`, or `Project/project.md` in a lesson from an older version. Read it in the same way.
- If the proposal does not exist, or `progress.json` has no `isProjectCompleted` key, the lesson has no project. Tell the user, and stop. Older lessons have no project.
- If `$ARGUMENTS` asks for the solution, remember it. Also do this when the user asks for it in this conversation. Keep any other text of `$ARGUMENTS` as a note for the agent.

### Re-sync `state.json`

Do the re-sync of step 0 of the `check-progress` skill (`../check-progress/SKILL.md`, relative to the folder of this skill). `progress.json` is the source of truth.

### The project is already complete

If `isProjectCompleted` is `true`, tell the user that the project is complete. Check it again only if `$ARGUMENTS` asks for a new review. A new review never changes `isProjectCompleted` to `false`.

## 1. Find if the project has work

The project has no work if `Project/` has only `project.html`, `acceptance-tests/`, `assets/`, and the setup files that the "How to verify" section of `project.html` lists. Then do not start the agent. Tell the user that you found no code. Tell them to build the project in `<lesson.current>/Project/`, as `project.html` says. Do step 5 of the `check-progress` skill (the start page and the home page), then go to step 4.

If you are not sure, the project has work. The agent decides.

## 2. Start the agent

Start the `lesson-project-checker` agent with the Agent tool. Give it its own temporary directory in your scratchpad directory (for example, `<scratchpad>/check-project/<NN>_<subject>`). If you have no scratchpad directory, use a new temporary directory outside the study repository.

```
Check the project of a lesson in the study repository at <absolute path of the current working directory>.
Lesson folder: <lesson.current>
Project folder: <lesson.current>/Project
Temporary directory: <absolute path>
Show the solution: <yes | no>
Note from the user: <the rest of $ARGUMENTS, or none>
```

After the agent finishes, read the `Result:` line of the report. If the report has no `Result:` line, or the agent reports a problem, start the agent again one time with the problem in the prompt. If it fails again, tell the user that you could not check the project, and do not change its progress.

## 3. Update `progress.json`

- `Result: correct` sets `isProjectCompleted` to `true`. If the user asked for the solution, leave it `false`, also if the result is `correct`.
- All other results leave it `false`.

Never change a value from `true` to `false`. Use Edit, and keep the structure and the format of the file. Check that the file is still valid JSON.

Then, if all theory topics, all exercises, the quiz and the project are now complete, do step 4 of the `check-progress` skill (lesson completion), with `PROGRESS.md`.

Then do step 5 of the `check-progress` skill (the start page and the home page).

## 4. Report

Show the feedback of the agent, with its table of requirements and concepts. Then give a compact summary:

- **Project:** ✅ complete now · ❌ not complete · ⚠️ no code · ✔️ complete before
- **Requirements:** met / total
- **Concepts:** applied / total
- **Lesson:** complete, or what is not done (theory topics, exercises, quiz)
- **Next step:** what the student does next. If the project is not complete, the first requirement or concept to fix. If the lesson is complete, `/select-lesson`.

## 5. Commit the progress

Invoke the `commit` skill with the Skill tool, with no arguments. It makes a progress commit for the project (`complete project` or `work on project`), and for the lesson if it is now complete.

- If git is not set up, the `commit` skill does nothing. Do not tell the user about it.
- After the `commit` skill finishes, show the user the list of progress commits.
