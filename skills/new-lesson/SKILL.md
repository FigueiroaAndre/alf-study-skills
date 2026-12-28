---
name: new-lesson
description: Create the next lesson of the study repository. Find the next ROADMAP.md subsection that has no lesson in Lessons/, or use the subject in the argument. Then create the lesson folder with one theory topic per roadmap bullet (one lesson-theory-writer agent), a quiz (lesson-quiz-writer agent), 4 to 6 planned exercises with test files (lesson-exercise-writer agents), a project proposal with optional acceptance tests (lesson-project-writer agent), and progress.json. The quiz, exercise and project agents run in parallel. It does not change state.json: at the end, it asks if the user wants to select the new lesson with the select-lesson skill (with --select, it selects it without a question; with --no-select, it does not ask and does not select it). Use when the user runs /new-lesson or wants a new lesson, and from the select-lesson and create-multiple-lessons skills.
argument-hint: [roadmap subsection number or title, or any subject] [--select | --no-select]
---

Create a new lesson in the study repository. All paths below are relative to the root of the **study repository** (the current working directory). This skill works for any subject of study. It does not read `state.json` to decide what to create, and it does not change `state.json`. The user can create more lessons in advance. The `select-lesson` skill selects the current lesson.

## 0. Read the context

- Read `CLAUDE.md`. It must have a `## Study profile` section with `**Language:**`, `**Subject of study:**` and `### User context`. If it does not, tell the user to run `/bootstrap` and stop. Also note any teaching guidance in the file.
- Read `ROADMAP.md`. If it is missing and `$ARGUMENTS` is empty, tell the user to run `/bootstrap` and stop.
- Read `PROGRESS.md` if it exists. The checked items show what the user already studied.
- List the folders in `Lessons/`. For each lesson folder, find which roadmap subsection it covers:
  - Read the `<meta name="covers">` tag of `Lessons/<lesson>/Theory/1_*/theory.html`.
  - For an older lesson with Markdown files, read the `**Covers:**` line of `Lessons/<lesson>/Theory/1_*/theory.md`, or of `Lessons/<lesson>/theory.md` if there is no `Theory/` folder.
  - If no file says what the lesson covers, match the folder name to the closest roadmap subsection title. If no subsection matches, the lesson covers nothing.
  - The value `none` means that the lesson is not in the roadmap.

If `$ARGUMENTS` contains `--select`, remove it from the arguments and remember it. It means that the user already chose to select the new lesson (the `select-lesson` skill sends it). Step 10 uses it.

If `$ARGUMENTS` contains `--no-select`, remove it from the arguments and remember it. It means that the current lesson must stay, and that you cannot ask the user questions (the `create-multiple-lessons` skill sends it to a sub-agent). If a step below tells you to ask the user, use the result for "no answer".

Write all study files in the language of the study profile, and follow the language rule in `CLAUDE.md`. Use the same language when you talk to the user.

Read [references/html-pages.md](references/html-pages.md) in the folder of this skill. It tells how to write the HTML pages of the lesson. The agents use it too: give them the **absolute path** of this file in their prompts (`<lesson pages guide>` below).

Read [references/support-assets.md](references/support-assets.md) in the folder of this skill. It tells when and how to add diagrams, tables, and asset files (HTML pages, screenshots, Docker Compose files, seed data). Its main rule: add an aid only when it helps the student more than text does. You use it for the exercise plan. The agents use it too: give them the **absolute path** of this file in their prompts (`<support assets guide>` below).

## 1. Pick the lesson

A lesson always covers one `####` subsection of `ROADMAP.md`, or one custom subject.

**`$ARGUMENTS` is empty:**

- Go through the `####` subsections of `ROADMAP.md` in file order. Pick the first subsection that no lesson in `Lessons/` covers.
- A lesson that exists counts as covered, also if the user did not finish it.
- If every subsection has a lesson, tell the user that the roadmap is complete. Tell them that they can run `/new-lesson <subject>` for a custom subject. Stop.

**`$ARGUMENTS` is not empty:**

- If it is a subsection number (e.g. `2.3`) or matches a subsection title, use that subsection. The order of the roadmap does not matter here.
- If it does not match a subsection, it is a custom subject. The lesson is not in the roadmap.
- If a lesson already covers the chosen subsection, ask the user (with the question tool) what to do. Offer "Create a new lesson anyway" and "Stop". On "Stop" (or no answer), reply with the path of the lesson that exists, and stop.

## 2. Plan the theory topics

Each theory topic becomes one folder in `Theory/`.

- **Roadmap subsection:** make one topic for each concept bullet of the subsection, in the same order. Do not make a topic for the `**Practice:**` bullet. The exercises cover it.
- **Custom subject:** split the subject into 2 to 6 topics, from basic to advanced. Use the study profile and `PROGRESS.md` to choose the depth.
- Give each topic:
  - a folder name `<N>_<topic>`: `<N>` starts at `1`, with no leading zero; `<topic>` is a short `snake_case` name in English.
  - a title in the language of the study profile.
  - the full text of its roadmap bullet (for a custom subject, one sentence about the scope).

Tell the user which lesson you picked, and why (next in the roadmap, or from the argument). Show the list of topics. Then continue. Do not wait for an answer.

## 3. Create the folders

- Create `Lessons/<NN>_<subject>/`. `<NN>` is the next free two-digit number, from the folders in `Lessons/` (`01` if the folder is empty or missing). `<subject>` is a short `snake_case` name in English (e.g. `Lessons/03_records/`).
- Create `Lessons/<NN>_<subject>/Theory/`, `Lessons/<NN>_<subject>/Exercises/` and `Lessons/<NN>_<subject>/Project/`.
- Copy `assets/lesson.css` and `assets/lesson.js` from the folder of this skill to the `page-assets/` folder in the root of the study repository. Replace the files that exist: they are the shared style of all the lesson pages.

## 4. Write the theory

Start **one** `lesson-theory-writer` agent with the Agent tool. It writes all the topics, in order, so each topic builds on the topics before it. Wait for it to finish.

Prompt for the agent:

```
Write the theory topics of a lesson for the study repository at <absolute path of the current working directory>.
Lesson folder: Lessons/<NN>_<subject>
Lesson pages guide: <lesson pages guide>
Support assets guide: <support assets guide>
Covers value: PROGRESS.md <number> <subsection title>   (or: none)
Roadmap subsection (all bullets, for context):
<the full text of the subsection, including the Practice bullet>
Topics to write, in order:
<N>. Folder: Lessons/<NN>_<subject>/Theory/<N>_<topic>
   Title: <title>
   Scope: <full text of the roadmap bullet, or the scope sentence>
...
```

After the agent finishes:

- Check that `theory.html`, `practice.html` and `practice-solution.html` exist in each topic folder.
- If the agent added assets, check that each file linked from the pages exists, and that `assets/` has no unused file.
- If a file is missing, or the agent reports a problem, start the agent again one time. In the prompt, list only the topics that are missing or have a problem, and say that the other topics already exist and must not change. If it fails again, stop and tell the user which topics are done.

## 5. Write the quiz, the exercises and the project

The quiz, the exercises and the project need only the theory. Do them at the same time. The project agent also needs the exercise plan, so it starts with the exercise agents.

### 5.1 Start the quiz agent

Start the `lesson-quiz-writer` agent with the Agent tool. Do not wait for it. Continue with 5.2 while it runs.

```
Write the quiz of a lesson for the study repository at <absolute path of the current working directory>.
Lesson folder: Lessons/<NN>_<subject>
Lesson pages guide: <lesson pages guide>
Support assets guide: <support assets guide>
```

### 5.2 Plan the exercises

Read all the `theory.html` files of the lesson. Then plan **up to 6** exercises, in order of difficulty. Usually plan 4 to 6. Plan fewer only if the subject is very small. Do not add exercises only to have more.

- The first exercises are small and guided. They practice one idea each.
- The later exercises combine ideas from more topics. They are more open.
- The last exercises cover the `**Practice:**` bullet of the roadmap subsection, if there is one.
- Each topic is used by at least one exercise.

The exercise agents run at the same time, and they cannot see each other's work. So the plan must give each agent all it needs to keep the progression and the same style.

**For each exercise**, write:

- the folder name `<N>_<exercise_name>` (`<N>` starts at `1`, no leading zero; `<exercise_name>` is `snake_case` in English),
- a title,
- the topics it practices,
- what it asks, in one or two sentences,
- what it adds to the exercise before it (for exercise 1: "first exercise"),
- what it must not include, because a later exercise practices it (or "nothing"),
- the setup: "shared setup", or "none". Most exercises need no setup.
- the given code: "none", or what code the student gets and why. The default is "none": the student creates all the files of the solution, with the boilerplate. Give code only if it is outside the goal of the exercise, or if the goal is to change existing code.

**Shared conventions**, for all the exercises:

- the form of the verification file (e.g. "a Python file with `unittest`, named `test_<exercise_name>.py`"),
- the command that runs the verification, from the exercise folder,
- the output format of the verification (one line for each check, a summary, a non-zero exit code on failure).

**Shared setup.** Use the support assets guide. Ask: does the student need a service, data, or files that are not the goal of the exercises? For example, a database for exercises about queries, or an HTML page for exercises about CSS selectors. If yes:

- Write the setup files (e.g. `compose.yaml` and `seed.sql`) one time, in a temporary directory outside the study repository.
- If Docker is available and the setup has a service, start it there one time to check that it works, and then stop it with `docker compose down -v`. If you cannot run it, say so in the report.
- All the exercises with the setup "shared setup" copy these files. The student then learns the setup one time.

If no exercise needs a setup, write "Shared setup: none".

### 5.3 Start the exercise agents and the project agent

Start one `lesson-exercise-writer` agent for each exercise, and one `lesson-project-writer` agent, with the Agent tool, **all at the same time** (in one message).

Prompt for each exercise agent:

```
Write exercise <N> of <total> for the study repository at <absolute path of the current working directory>.
Lesson folder: Lessons/<NN>_<subject>
Exercise folder: Lessons/<NN>_<subject>/Exercises/<N>_<exercise_name>
Title: <title>
Topics practiced: <list of topic folders>
What it asks: <the sentences from the plan>
What it adds to the exercise before it: <from the plan>
What it must not include: <from the plan>
Setup: <shared setup: the absolute path of the temporary directory with the setup files, and the list of the files; or none>
Given code: <from the plan>
Lesson pages guide: <lesson pages guide>
Support assets guide: <support assets guide>
Shared conventions:
<the shared conventions from the plan>
Full exercise plan, in order:
<N>_<exercise_name>: <title> — <what it asks> — adds: <what it adds>
...
```

Prompt for the project agent:

```
Write the project proposal of a lesson for the study repository at <absolute path of the current working directory>.
Lesson folder: Lessons/<NN>_<subject>
Project folder: Lessons/<NN>_<subject>/Project
Lesson pages guide: <lesson pages guide>
Support assets guide: <support assets guide>
Exercise plan of the lesson, in order (the project must not repeat an exercise):
<N>_<exercise_name>: <title> — <what it asks>
...
```

After all the exercise agents finish:

- Check that `exercise.html` and at least one verification file exist in each exercise folder.
- If the exercise has the shared setup, check that the setup files exist, that they are the same as the files of the shared setup, and that `exercise.html` has a "Setup" section. Check that each file linked from `exercise.html` exists.
- Check that each agent ran the verification against a correct solution and that it passed, and that no solution and a partial solution fail clearly. The agents report this.
- Check that no exercise folder has code that the plan does not give, e.g. a file with signatures or `TODO` markers.
- Check that the exercises follow the shared conventions: the same form of verification file and the same command.
- If a check fails, start again only the agents of the exercises that failed, one time, with the problem in the prompt. You can start them at the same time. If one fails again, stop and tell the user which exercises are done.

## 6. Check the quiz and the project

### 6.1 The quiz

Wait for the `lesson-quiz-writer` agent to finish. Then check:

- `quiz.html`, `quiz-answers.md` and `quiz-key.md` exist in `Lessons/<NN>_<subject>/`. They have the same questions, 10 or fewer.
- Each question has an empty `**Your answer:**` marker in `quiz-answers.md` and an answer in `quiz-key.md`. `quiz.html` does not have the answers.
- Each asset file that `quiz.html` links exists in `Lessons/<NN>_<subject>/assets/`.

If a check fails, or the agent reports a problem, start the agent again one time with the problem in the prompt. If it fails again, stop and tell the user what is done.

### 6.2 The project

Wait for the `lesson-project-writer` agent to finish. Then check:

- `Lessons/<NN>_<subject>/Project/project.html` exists. It has the sections of the proposal: use cases, features and requirements, interface, concepts to apply, and how to verify. The headings are in the language of the study profile.
- The requirements are numbered `R1`, `R2`, … and the concepts to apply are numbered `C1`, `C2`, …, with no gaps.
- `Project/` has no solution. It has only `project.html`, the optional `acceptance-tests/` and `assets/` folders, and the optional setup files that "How to verify" lists.
- If `acceptance-tests/` exists, "How to verify" gives the command that runs the tests, and the agent reports that the tests passed against its reference solution and failed clearly with no solution.
- Each file that `project.html` links exists.

If a check fails, or the agent reports a problem, start the agent again one time with the problem in the prompt. If it fails again, remove the `Project/` folder, do not add `isProjectCompleted` to `progress.json` in step 7, and tell the user that the lesson has no project.

## 7. Write `index.html` and `progress.json`

### 7.1 `index.html`

Create `Lessons/<NN>_<subject>/index.html`, as "The start page" in the lesson pages guide says. It is the start page of the lesson: the title, one or two sentences about the lesson, and the links in study order. Keep it short.

1. **Theory:** for each topic, a link to `theory.html` and a link to `practice.html`.
2. **Exercises:** a link to each `exercise.html`.
3. **Quiz:** a link to `quiz.html`.
4. **Project:** a link to `project.html`, if the lesson has a project.

Give each item the status "Not started".

### 7.2 `progress.json`

Create `Lessons/<NN>_<subject>/progress.json`. All `completed` values are `false`.

- Add one entry in `theory` for each folder in `Theory/`, in order. `name` is the exact folder name.
- Add one entry in `exercises` for each folder in `Exercises/`, in order. `name` is the exact folder name.
- Add `isProjectCompleted` only if the lesson has a project (`Project/project.html`).

```json
{
  "completed": false,
  "theory": [
    { "name": "1_<first_topic>", "completed": false },
    { "name": "2_<second_topic>", "completed": false }
  ],
  "exercises": [
    { "name": "1_<first_exercise_name>", "completed": false },
    { "name": "2_<second_exercise_name>", "completed": false }
  ],
  "isQuizCompleted": false,
  "isProjectCompleted": false
}
```

The rules for the values:

- A theory topic is complete when the student did all the exercises in its `practice.html` and the results are correct. The student did the activities of the topic, so the topic counts as studied.
- The project is complete when `/check-project` finds that it meets all the requirements and applies all the concepts of `project.html`.
- The lesson is complete (`completed: true`) when all theory topics, all exercises, the quiz and the project are complete. A lesson with no `isProjectCompleted` key has no project.

Do not change `state.json`. Step 10 offers to select the new lesson.

### 7.3 The home page

Build the home page of the study repository, as "The home page" in the lesson pages guide says.

## 8. Verify

- The lesson folder has `Theory/`, `Exercises/`, `index.html`, `quiz.html`, `quiz-answers.md`, `quiz-key.md` and `progress.json`. It has `Project/`, unless step 6.2 removed it.
- `Theory/` has one folder for each planned topic. Each folder has `theory.html`, `practice.html` and `practice-solution.html`. `practice.html` has no solutions. Each `theory.html` has the same `<meta name="covers">` value.
- Each exercise folder has `exercise.html` and a verification file. No exercise folder has a solution.
- If the lesson has a project, `Project/` has `project.html`, and no solution or reference code.
- Run `python3 <folder of this skill>/scripts/check_pages.py --strict Lessons/<NN>_<subject>`. Fix small errors yourself (an escaped character, a tag, a link). If Python is not available, say so in the report.
- Every asset file that a page links exists, and every file in an `assets/` folder is linked. No service or tool wrote files (data, logs, build output) into the lesson folder.
- `quiz.html` has 10 questions or fewer. The quiz agent ran the code snippets, and they give the results that the answer key says. Run a snippet if the agent could not run it.
- `progress.json` lists every theory folder and every exercise folder, and has `isProjectCompleted` if the lesson has a project. `progress.json` is valid JSON.
- Remove the temporary directory of the shared setup, if you made one.
- Do not edit `ROADMAP.md`, `PROGRESS.md` or `state.json`. `/check-progress` checks the `PROGRESS.md` items when the lesson is complete.

## 9. Report

Reply with:

- The path of the start page (`Lessons/<NN>_<subject>/index.html`, to open in a browser), and that the home page (`index.html` in the root) links it. Also say what the lesson covers (roadmap subsection or custom subject).
- The theory topics, in order.
- The exercises, in order, and the command that runs the verification of each one.
- The setup that the exercises need, if any, and the tools that it requires (e.g. "exercises 3 to 5 use Docker Compose with PostgreSQL").
- The assets that the agents could not check, if any (e.g. no headless browser for a screenshot, or no Docker to run a service).
- The number of quiz questions.
- The project: its title, one sentence about what it does, the number of requirements and concepts to apply, and the command that runs the acceptance tests (or "no acceptance tests"). Tell the user that `/check-project` checks the project.

## 10. Offer to select the new lesson

If you got `--select`, do not ask. Invoke the `select-lesson` skill with the Skill tool, with the arguments `Lessons/<NN>_<subject> --yes`. Then stop.

If you got `--no-select`, do not ask, and do not change `state.json`. Stop.

Otherwise:

- Read `state.json`. If `lesson.current` is set and its folder exists, read the `progress.json` of that lesson.
- Ask the user (with the question tool) if they want to select the new lesson as the current lesson. Offer "Select the new lesson" and "Keep the current lesson".
  - In the question, name the current lesson, or say that there is no current lesson.
  - If the current lesson is not complete (`completed: false` in its `progress.json`), say this in the question. Say what is not done (theory topics, exercises, quiz, project). Tell the user that its progress stays in its `progress.json`.
- **"Select the new lesson":** invoke the `select-lesson` skill with the Skill tool, with the arguments `Lessons/<NN>_<subject> --yes`. `--yes` tells it that the user already confirmed the change.
- **"Keep the current lesson"** (or no answer): do not change `state.json`. Tell the user that they can run `/select-lesson Lessons/<NN>_<subject>` later to select the new lesson.
