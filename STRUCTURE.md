# STRUCTURE.md

This file describes the folders and files that the commands in `commands/`, the skills in `skills/`, and the agents in `agents/` read and write. All paths are relative to the root of the **study repository** (the repository where you run the commands), not this repository.

## Overview

```
<study-repo>/
├── CLAUDE.md                  # Created by /bootstrap. Study profile, study environment and language rule. You can add teaching guidance.
├── ROADMAP.md                 # Created by /bootstrap (roadmap-builder agent). Detailed scope per subject.
├── PROGRESS.md                # Created by /bootstrap. Checklist of subjects to study.
├── README.md                  # Created by /bootstrap (from skills/bootstrap/assets/README.md, in the profile language). How to use the skills.
├── state.json                 # Created by /bootstrap. Current lesson and current project.
├── index.html                 # The home page: the roadmap, the progress, and links to the lessons. A script builds it.
├── scripts/
│   └── update-skills.py       # Created by the install script. Gets a new version of the skills.
├── page-assets/               # Shared style of the pages (lesson.css, lesson.js), and labels.json for a language that is not English
├── Lessons/
│   └── <NN>_<subject>/        # One folder per lesson, e.g. 03_records/
│       ├── index.html         # Start page of the lesson, with links to all the pages and the status of each item
│       ├── quiz.html          # The questions
│       ├── quiz-answers.md    # The student's answers
│       ├── quiz-key.md        # The answer key
│       ├── progress.json
│       ├── assets/            # Optional: images and files for quiz.html
│       ├── Theory/
│       │   ├── 1_<topic>/     # One folder per roadmap bullet
│       │   │   ├── theory.html
│       │   │   ├── practice.html
│       │   │   ├── practice-solution.html
│       │   │   └── assets/    # Optional: images, HTML pages, sample files for the theory
│       │   └── 2_<topic>/
│       │       └── ...
│       ├── Exercises/
│       │   ├── 1_<exercise_name>/
│       │   │   ├── exercise.html
│       │   │   ├── <verification file>  # e.g. a test file
│       │   │   ├── <setup files>        # Optional, e.g. compose.yaml, seed.sql
│       │   │   ├── assets/    # Optional: illustrations for exercise.html
│       │   │   └── ...        # The student's code
│       │   └── 2_<exercise_name>/
│       │       └── ...
│       └── Project/
│           ├── project.html     # The project proposal
│           ├── acceptance-tests/  # Optional: black-box tests that the student runs
│           ├── <setup files>  # Optional, e.g. compose.yaml
│           ├── assets/        # Optional: illustrations for project.html
│           └── ...            # The student's code, written from scratch
├── Teacher/
│   └── <NN>_<subject>/        # Optional. Support files that /teacher creates (diagrams, pages, setups to try)
└── Projects/
    └── <project_name>/        # One folder per project, e.g. library_manager/
        ├── project_description.md
        ├── progress.json
        └── ...                # The student's code
```

## Which command touches which file

| File | `/bootstrap` | `/bootstrap-update` | `/new-lesson` | `/select-lesson` | `/check-progress` | `/check-project` | `/commit` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `CLAUDE.md` | **create** | **update** (add the missing sections and the language rule) | read | read | – | read | – |
| `ROADMAP.md` | **create** (with the `roadmap-builder` agent) | **update** (headings only), or create | read | read | – | read | – |
| `PROGRESS.md` | **create** | **update** (headings and checkboxes), or create | read | – | **update** (check items) | **update** (check items when the lesson is complete) | – |
| `README.md` | **create** (from `skills/bootstrap/assets/README.md`, translated to the profile language) | **create / replace** | – | – | – | – | – |
| `state.json` | **create** | **update** (format and sync) | read `lesson` (only to ask to select the new lesson) | **create / update** `lesson` | **update** `lesson` | **update** `lesson` | – |
| `Lessons/<NN>_<subject>/Theory/<N>_<topic>/theory.html` | – | – | **create** (with the `lesson-theory-writer` agent) | read (`covers` tag) | read | read | – |
| `Lessons/<NN>_<subject>/Theory/<N>_<topic>/practice.html` and `practice-solution.html` | – | – | **create** (with the `lesson-theory-writer` agent) | – | read (with the `lesson-checker` agent) | – | – |
| `Lessons/<NN>_<subject>/Theory/<N>_<topic>/` (the student's practice files) | – | – | – | – | read (with the `lesson-checker` agent) | – | read (to find work in progress) |
| `Lessons/<NN>_<subject>/quiz.html`, `quiz-answers.md` and `quiz-key.md` | – | – | **create** (with the `lesson-quiz-writer` agent) | – | read | – | – |
| `index.html` (the home page) and `page-assets/` | **create** | **create / replace** | **create / replace** | **create / replace** | **create / replace** | **create / replace** | – |
| `Lessons/<NN>_<subject>/index.html` | – | – | **create** | – | **update** (status) | **update** (status) | – |
| `Lessons/<NN>_<subject>/progress.json` | – | **update** (format and missing entries) | **create** | read | **update** | **update** (`isProjectCompleted`, and `completed` when the lesson is complete) | read (to find progress commits) |
| `Lessons/<NN>_<subject>/Exercises/<N>_<name>/exercise.html` and verification file | – | – | **create** (with the `lesson-exercise-writer` agent) | – | read | – | – |
| `Lessons/<NN>_<subject>/Project/project.html` and `acceptance-tests/` | – | – | **create** (with the `lesson-project-writer` agent) | – | – | read (with the `lesson-project-checker` agent) | – |
| `Lessons/<NN>_<subject>/Project/` (the student's code) | – | – | – | – | – | read (with the `lesson-project-checker` agent) | read (to find work in progress) |
| `Projects/<project_name>/project_description.md` | – | – | – | – | – | – | – |
| `Projects/<project_name>/progress.json` | – | **update** (format) | – | – | – | – | read (to find progress commits) |

`/bootstrap-update` never changes the content of the lessons: the theory, practice, exercise, quiz and project files, and the student's files. It only changes the format of the files in the table, and it never removes progress.

`/update-lessons` is not in the table, because it can change all the files: the root files (as `/bootstrap-update` does), and the files of the lessons that are not complete. It starts agents that make the changes: `lesson-update-planner` finds what is outdated, `lesson-updater` updates a lesson, and the agents of `/new-lesson` write a lesson again. It never changes a completed lesson. In a lesson that the student started, it never changes the student's files or a value in `progress.json`, and it keeps the answers of the quiz. The script `skills/update-lessons/scripts/lesson_guard.py` copies the files to a temporary directory before the update, and checks these rules after it.

`/create-multiple-lessons` is not in the table, because it does not write lesson files itself. It starts one sub-agent for each lesson, one after the other. Each sub-agent runs `/new-lesson --no-select`, so it touches the same files as `/new-lesson`. It does not change `lesson.current` in `state.json`.

`/teacher` is not in the table, because it does not change these files. It only creates new support files in `Teacher/`, when they help. It reads `CLAUDE.md`, `ROADMAP.md`, `PROGRESS.md`, `state.json`, and the lesson and project files, to answer the user's questions and to find the lessons that the user did not study yet.

`/recap` is not in the table, because it does not change files. It reads `CLAUDE.md`, `ROADMAP.md`, `PROGRESS.md`, `state.json`, the `progress.json` files, the lesson folders and the progress commits in the git log. It tells the user the latest progress and the most likely next step.

`/commit` does not change the files. It only reads them to write the commit messages. To split the completions of one `progress.json` file into separate commits, it writes the file step by step, and the last step restores the final version.

The check commands never change the student's code or the student's answers in `quiz-answers.md`. They put temporary test files in the scratchpad directory, not in the study repository.

`/check-progress` starts one `lesson-checker` agent for each theory topic and each exercise, and one agent for the whole quiz. The agents run in parallel and only read the files. `/check-progress` then updates `progress.json`, `state.json`, `PROGRESS.md` and the status in `index.html`, and runs `/commit` to record the progress. It does not check the project of the lesson.

`/check-project` starts one `lesson-project-checker` agent for the project of the current lesson. The agent only reads the files. `/check-project` then updates `isProjectCompleted` in `progress.json` and the status in `index.html`, completes the lesson if all its items are complete (as `/check-progress` does), and runs `/commit`.

## Language of the files

`ROADMAP.md`, `PROGRESS.md`, and the lesson and project files use the language from the study profile in `CLAUDE.md`. Technical terms are not translated. These fixed markers stay in English in all languages, because the commands search for them: `## BEGINNER`, `## INTERMEDIATE`, `## ADVANCED`, `## Section Summary`, `**Practice:**` / `Practice:`, `**Covers:**` (older lessons), `**Your answer:**` and `Answer key`. The `id` values and the `covers` tag of the lesson pages also stay in English. The file names, folder names, and JSON keys also stay in English. All JSON keys (in `state.json` and in every `progress.json`) use camelCase.

## Root files

### `PROGRESS.md`

`/bootstrap` creates this file from `ROADMAP.md`. You can edit it. It is a Markdown checklist of the subjects to study.

- `##` headings are levels: `## BEGINNER`, `## INTERMEDIATE` and `## ADVANCED`, in this order.
- `###` headings are sections: `### <N>. <Title>`. Section numbers continue across the levels.
- `####` headings are subsections: `#### <N>.<M> <Title>`. Each subsection has `- [ ]` items.
- The levels, sections, and subsections are the same as in `ROADMAP.md`, with the same numbers and titles.
- An item that starts with `Practice:` is covered by the lesson exercises.
- A list named "Section Summary" at the bottom has one checkbox per `###` section.

Example:

```markdown
# Java Learning Progress

## BEGINNER

### 1. Basics

#### 1.1 Toolchain and running code
- [ ] Install the JDK
- [ ] Run a single file with `java Foo.java`
- [ ] Practice: write and run a small program

## INTERMEDIATE

### 2. Object-Oriented Programming

#### 2.1 Classes and objects
- [ ] Fields, constructors, methods
- [ ] Access modifiers

## ADVANCED

### 3. Concurrency

#### 3.1 Fundamentals
- [ ] Threads and `Runnable`

## Section Summary
- [ ] 1. Basics
- [ ] 2. Object-Oriented Programming
- [ ] 3. Concurrency
```

How the commands use it:

- `/new-lesson` reads the checked items to know what the user already studied. It does not use the checkboxes to choose the next lesson.
- `/check-progress` changes `- [ ]` to `- [x]` for every item in the subsection when the lesson is complete. If all subsections of a `###` section are checked, it also checks the section in "Section Summary". It never unchecks an item.

### `ROADMAP.md`

The `roadmap-builder` agent creates this file. `/bootstrap` starts the agent after it creates `CLAUDE.md`. The agent reads the study profile in `CLAUDE.md`. You can edit the file.

`/new-lesson` (with no subject) takes the first `####` subsection that no folder in `Lessons/` covers. It finds what a lesson covers from the `covers` tag of its theory. Each concept bullet of the subsection becomes one theory topic. The `**Practice:**` bullet is covered by the exercises.

- The headings are the same as in `PROGRESS.md`: `##` levels (`BEGINNER`, `INTERMEDIATE`, `ADVANCED`), `###` sections, and `####` subsections.
- Each subsection has a bullet list of concepts. Most subsections end with a `- **Practice:** ...` bullet.
- The three levels are always present. The user context changes the depth of each level, not the levels.
- Optional `## Project ideas` and `## Suggested order and pacing` sections, and a `**Resources:**` line, come after `## ADVANCED`. They are not copied to `PROGRESS.md`.

Example:

```markdown
# Java Learning Roadmap (Java 25, no Spring)

## BEGINNER

### 1. Basics

#### 1.1 Toolchain and running code
- JDK vs. JRE vs. JVM, and what `javac` and `java` do.
- Source-launcher mode (`java Foo.java`).
- **Practice:** Hello World, then a program that reads command-line args.
```

### `CLAUDE.md`

`/bootstrap` creates this file. It has three parts: the study profile, the study environment, and the rules. The file is in English, because the agent reads it.

```markdown
# CLAUDE.md

## Study profile

- **Language:** English
- **Subject of study:** Java 25

### User context

Senior fullstack engineer with 8 years of experience, mostly TypeScript (Node.js, React) and Python. Has never written Java, but knows object-oriented programming and static types from TypeScript. Wants to learn the Java language as a base for Spring, and then get a backend software engineer position.

## Study environment

- Operating system: macOS
- Environment setup: guided in lesson 1.1. Preferences: VS Code, SDKMAN.

## Rules

- **Language:** communicate with the user in English, and write the study files in English. Use about 80% of ASD-STE100 (Simplified Technical English): short sentences, simple words, active voice, one idea per sentence.
```

- `**Language:**` is the language that the user wants to use, as the English name of the language. It includes the variant when the language has variants that are different in written text (e.g. `English`, `Brazilian Portuguese`, `Simplified Chinese`).
- `**Subject of study:**` is the subject, with the version if the subject has versions (e.g. `Java 25`).
- `### User context` is one paragraph about the user: background (role, experience, known technologies), current experience with the subject, and goals.
- `## Study environment` gives the user's operating system, so the commands can give commands that work on the user's machine. The `Environment setup` line is there only if lesson 1.1 is the setup of the development environment. It gives the user's preferences.
- The language rule says: communicate with the user and write the study files in the profile language, with about 80% of ASD-STE100 (Simplified Technical English). It also says: do not translate technical terms, and keep the fixed markers in English (see [Language of the files](#language-of-the-files)). For a language other than English, the rule uses an adaptation of ASD-STE100, and one paragraph lists the main adaptations for that language.
- If the file already exists, `/bootstrap` keeps its content. It only adds or replaces the `## Study profile` and `## Study environment` sections and the language rule.

You can edit the study profile, and you can add teaching guidance to this file. `/new-lesson` and its agents follow it when they write the theory and the exercises.

### `state.json`

This file points to the current lesson and the current project. `/bootstrap` creates it. If it does not exist, `/select-lesson` creates it.

`/new-lesson` does not change it, so you can create more lessons in advance. At the end, `/new-lesson` asks if you want to select the new lesson. `/create-multiple-lessons` creates more lessons in one run, and does not ask. `/select-lesson` sets `lesson.current`. With no argument, it selects the next lesson of the roadmap. It warns you if the current lesson is not complete. If the lesson does not exist, it offers to create it with `/new-lesson`.

```json
{
  "lesson": {
    "current": "Lessons/03_records",
    "completed": false
  },
  "project": {
    "current": "Projects/library_manager",
    "completed": false
  }
}
```

- `/bootstrap` sets `lesson.current` and `project.current` to `null`.
- `current` is a path relative to the repository root, or `null`.
- `completed` is a copy of the `completed` value in the `progress.json` of that folder. The `progress.json` file is the source of truth. The check commands correct `state.json` if the two values are different.
- A selected lesson replaces `lesson.current`. The old folder and its `progress.json` stay as they are.

### `index.html`

The home page of the study repository. Open it in a browser. It shows the roadmap, the status of each subject, the current lesson, and a link to the start page of each lesson. A lesson from an older version can have no start page. Then the link opens its folder.

The script `skills/new-lesson/scripts/build_home.py` builds it from `ROADMAP.md`, `PROGRESS.md`, `state.json` and the lessons. `/bootstrap`, `/bootstrap-update`, `/new-lesson`, `/select-lesson`, `/check-progress` and `/check-project` run the script at the end. Do not edit the page: the script replaces it. If the study repository already has an `index.html` that the script did not create, the script does not change it.

A subject is completed when a lesson that covers it is complete, or when all its items in `PROGRESS.md` are checked. It is started when one of these has some progress.

## Lessons

The files that the student reads are HTML pages. They share the style in `page-assets/`, and they work offline. The rules, the parts of a page, and the fixed names that the commands search for are in `skills/new-lesson/references/html-pages.md`. The source of the style is in `skills/new-lesson/assets/`. The commands copy it to `page-assets/`, so do not edit the copy.

Lessons from an older version have Markdown files with the same names (e.g. `theory.md`), and one `quiz.md` with the questions, the answers and the answer key. The commands read both formats. Only `/update-lessons` converts the old files, and only in lessons that are not complete.

### Folder name: `Lessons/<NN>_<subject>/`

- `<NN>` is the next free two-digit number (`01`, `02`, …).
- `<subject>` is a short `snake_case` name.

### `Theory/<N>_<topic>/`

- One folder for each concept bullet of the roadmap subsection, in the same order. `<N>` starts at `1` and has no leading zero. `<topic>` is a short `snake_case` name.
- One `lesson-theory-writer` agent writes all the folders, in order. Each topic builds on the earlier topics, so the topics connect.

#### `theory.html`

The text of one topic. The `<head>` must have a `covers` tag. All topics of a lesson have the same tag:

```html
<meta name="covers" content="PROGRESS.md 1.1 Toolchain and running code">
```

`/new-lesson` and `/check-progress` use this tag to find the subsection that the lesson covers. A lesson that is not in `PROGRESS.md` uses `content="none"`. In older lessons, it is a `**Covers:**` line in `theory.md`.

The file ends with a "Common pitfalls" list and a "Key takeaways" list. Older lessons can also have a "Further reading" list.

#### `practice.html`

Two small exercises about the topic, each with the expected result and a hint in a collapsed block. Each exercise gives the name of the file that the student saves in the topic folder. The student does them right after the theory. They are not graded. When the student finishes them, `/check-progress` checks the files in the topic folder, and the topic is complete in `progress.json`.

#### `practice-solution.html`

The solutions of the two exercises in `practice.html`, with a short explanation. It is a separate file, so the student does not see the solutions by accident.

### `Exercises/<N>_<exercise_name>/`

- Up to 6 folders (usually 4 to 6), in order of difficulty. `<N>` starts at `1` and has no leading zero. Older lessons can have up to 10.
- `/new-lesson` plans all the exercises first: what each one adds, shared conventions for the verification files, and a shared setup. Then one `lesson-exercise-writer` agent writes each folder. The agents run in parallel and follow the plan, to keep the difficulty progression.
- Each folder has an `exercise.html` with the title, goal, requirements, examples with the exact expected output, a "How to verify" section, and optional hints. It has no solution.
- Each folder has a verification file (e.g. a test file) that the student runs to test the solution. `exercise.html` gives the command. For an exercise that cannot be tested automatically, the folder has a `checklist.html`.
- The student creates the code files in this folder, with the boilerplate. The folder has a starter file only if the exercise is about existing code (e.g. fix a bug).

### `quiz.html`, `quiz-answers.md` and `quiz-key.md`

- Up to 10 numbered questions about all the theory topics of the lesson. The `lesson-quiz-writer` agent writes the three files, at the same time as the exercises.
- `quiz.html` has the questions. It has no answers.
- `quiz-answers.md` is the file where the student writes. Each question has a `**Your answer:**` line. The student writes the answer there.
- `quiz-key.md` has the answer key. It is a separate file, so the student does not see the answers by accident:

```markdown
# Answer key

1. B — one-line explanation.
...
```

### `Project/`

The project is the final exercise of the lesson. The student builds it **from scratch**, after the theory and the exercises. It practices the concepts of the lesson, and it can also use the concepts of earlier lessons. It is a small, usable program (e.g. a CLI tool or a small HTTP service) with a fixed interface, so an agent can verify its behavior. It takes a few hours, not days.

- The `lesson-project-writer` agent writes it, at the same time as the quiz and the exercises. It gets the exercise plan, so the project does not repeat an exercise.
- `project.html` is the proposal. The headings are in the language of the study profile, and the labels `UC<N>`, `R<N>` and `C<N>` stay as they are. It has these sections: `## Overview`, `## What you practice`, `## Use cases` (`UC1`, `UC2`, …), `## Features and requirements` (numbered `R1`, `R2`, …), `## Interface`, `## Concepts to apply` (numbered `C1`, `C2`, …), `## Constraints`, `## How to verify`, `## Hints` (high-level, in collapsed blocks), and an optional `## Stretch goals`. It has no solution.
- `acceptance-tests/` is optional. The agent writes it when the project has a well-defined interface with exact examples. The tests are black-box: they run the program or call its interface, and they do not depend on the internal design. The agent runs them against a reference solution outside the study repository. `## How to verify` gives the commands.
- The project can have setup files and an `assets/` folder, as the exercises do. The student does not edit them.
- The student writes all other files in `Project/`.
- `/check-project` checks the project with the `lesson-project-checker` agent. It runs the acceptance tests, checks each requirement by running the program, and checks each concept to apply by reading the code.

### `progress.json`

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

- `theory[].name` is the exact theory topic folder name.
- `/check-progress` sets a theory topic to `true` when all the exercises in its `practice.html` are done and correct.
- `exercises[].name` is the exact exercise folder name.
- `/check-progress` sets an exercise to `true` when the code is correct.
- `/check-progress` sets `isQuizCompleted` to `true` when all questions have an answer, even if some answers are wrong.
- `/check-project` sets `isProjectCompleted` to `true` when every requirement (`R<N>`) of `project.html` is met and every concept to apply (`C<N>`) is applied. The stretch goals do not count.
- A lesson with no `isProjectCompleted` key has no project (an older lesson).
- `completed` becomes `true` when all theory topics, all exercises, the quiz and the project are complete.

### Support assets

`/new-lesson` and its agents add visual aids and support files only when they help the student more than text does. The rules are in `skills/new-lesson/references/support-assets.md`.

- **Inline aids:** tables, SVG diagrams and interactive demos, in the lesson pages.
- **`assets/` folders:** files that a page shows or links, e.g. an image or a small HTML file. A theory topic, an exercise, and the quiz (in the lesson folder) can each have one. The student does not edit them.
- **Setup files:** files at the root of an exercise folder that prepare what the exercise needs but does not teach, e.g. a `compose.yaml` with a database and a `seed.sql`. The "Setup" section of `exercise.html` lists them and gives the commands.

The check commands do not count the `assets/` folders, the setup files and the `acceptance-tests/` folder as the student's work.

## Teacher

`/teacher` can create support files to explain a concept: an HTML page with a diagram or a demo, or a setup to try (e.g. a `compose.yaml`). It puts them in `Teacher/<NN>_<subject>/`, a new folder for each concept. It never changes an earlier folder. You can keep the files as notes, or delete them.

## Projects

These projects are separate from the project of a lesson (`Lessons/<NN>_<subject>/Project/`). No skill creates or checks them yet. This section describes the planned format. `bootstrap`, `select-lesson` and `commit` already use it.

### Folder name: `Projects/<project_name>/`

`<project_name>` is a short `snake_case` name.

### `project_description.md`

The project specification. It has these sections:

- Overview
- Concepts practiced
- Requirements: a numbered list (`R1`, `R2`, …). The project check checks each one.
- Expected behavior
- Suggested structure (optional)
- Constraints
- Stretch goals (optional, they do not block completion)

### `progress.json`

```json
{
  "completed": false
}
```

The project check sets `completed` to `true` when all numbered requirements are met.

### Student code

The student adds all other files in the project folder. The project check reads every file except `project_description.md` and `progress.json`.
