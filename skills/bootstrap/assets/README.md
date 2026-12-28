# Study repository

This repository is for the study of one technical subject. Claude Code writes lessons, exercises, and quizzes for you. Then it checks your work and records your progress.

The `/bootstrap` skill set up this repository. It wrote your study profile in `CLAUDE.md`, and your study plan in `ROADMAP.md` and `PROGRESS.md`.

## The files

This tree shows a study repository after two lessons. The names in `<>` change for each subject. The names of the files and folders are always in English, in all languages:

```
<study-repo>/
├── .claude/                        # The skills and agents
├── CLAUDE.md                       # Your study profile
├── README.md                       # This file
├── ROADMAP.md                      # The study plan
├── PROGRESS.md                     # The progress checklist
├── state.json                      # The current lesson and the current project
├── index.html                      # The home page: open it in your browser
├── page-assets/                    # The shared style of the pages
└── Lessons/
    ├── 01_<subject>/
    │   └── ...
    └── 02_<subject>/
        ├── index.html                  # Start here: the links to all the pages of the lesson
        ├── quiz.html                   # The questions
        ├── quiz-answers.md             # Your answers
        ├── quiz-key.md                 # The answer key
        ├── progress.json
        ├── Theory/
        │   ├── 1_<topic>/
        │   │   ├── theory.html
        │   │   ├── practice.html
        │   │   ├── practice-solution.html
        │   │   ├── assets/             # Optional: images, pages, and other files for the theory
        │   │   └── <practice file>     # Your practice file
        │   └── 2_<topic>/
        │       └── ...
        ├── Exercises/
        │   ├── 1_<exercise_name>/
        │   │   ├── exercise.html
        │   │   ├── <test file>
        │   │   ├── <setup files>       # Optional: e.g. compose.yaml for a database
        │   │   └── <code file>         # Your code
        │   └── 2_<exercise_name>/
        │       └── ...
        └── Project/
            ├── project.html              # The project proposal
            ├── acceptance-tests/       # Optional: tests for your project
            └── ...                     # Your code, written from scratch
```

| File or folder | What it is |
| --- | --- |
| `.claude/` | The skills and agents. Do not edit these files. |
| `CLAUDE.md` | Your study profile: language, subject, and a paragraph about you. It also has your operating system and the language rule. |
| `ROADMAP.md` | The study plan. It has three levels: `BEGINNER`, `INTERMEDIATE`, and `ADVANCED`. Each `####` subsection becomes one lesson. |
| `PROGRESS.md` | A checklist that follows `ROADMAP.md`. `/check-progress` checks the items when you complete a lesson. |
| `state.json` | The current lesson and the current project. |
| `index.html` (in this folder) | The home page. Open it in your browser. It shows the roadmap, your progress, and links to the lessons. The skills update it. Do not edit it. |
| `Lessons/` | One folder for each lesson. The name has a number and a subject: `<NN>_<subject>/`. |
| `Theory/` | One folder for each topic of the lesson. Each folder has the theory, two small practice exercises, and their solutions. You save your practice files here. |
| `Exercises/` | One folder for each exercise, in order of difficulty. Each folder has the instructions and a test file. You write your code here. |
| `assets/` | Optional support files: images, HTML pages, diagrams, sample data. Do not edit them. |
| Setup files | Optional files in an exercise folder that prepare what the exercise needs, e.g. a `compose.yaml` that starts a database. The "Setup" section of `exercise.html` tells you how to use them. Do not edit them. |
| `Teacher/` | Optional. Support files that `/teacher` creates for you, e.g. a diagram or a page to try. You can delete them. |
| `Project/` | The project of the lesson: a small, usable program that you build from scratch. `project.html` gives the use cases, the requirements, the concepts to apply, and hints. You write your code in this folder. |
| `acceptance-tests/` | Optional tests for the project. `project.html` tells you how to run them. Do not edit them. |
| `index.html` (in a lesson folder) | The start page of the lesson. Open it in your browser. It shows which items are not started, started, or completed. `/check-progress` and `/check-project` update the status. |
| `quiz.html` | The questions of the quiz. |
| `quiz-answers.md` | You write your answers to the quiz in this file. |
| `quiz-key.md` | The answer key of the quiz. Do not open it before you answer. |
| `page-assets/` | The shared style of the pages. Do not edit it. |
| `progress.json` | The progress of the lesson. `/check-progress` updates it. |

You can edit `ROADMAP.md` and `PROGRESS.md`. Keep the headings `## BEGINNER`, `## INTERMEDIATE`, `## ADVANCED`, and `## Section Summary` in English. The skills search for them.

## Study

Start Claude Code in this folder:

```bash
claude
```

If you come back after a break, run `/recap`. It tells you where you stopped and what to do next.

Then use these commands in a loop:

1. Run `/new-lesson`. It creates the next lesson of the roadmap. At the end, it asks if you want to select the new lesson. Select it.
2. Study the lesson. The next section tells you how.
3. Run `/check-progress`. It checks your work, gives feedback, and records your progress.
4. Build the project of the lesson. Then run `/check-project`. It checks the project, gives feedback, and records your progress.
5. When the lesson is complete, go back to step 1.

| Command | What it does |
| --- | --- |
| `/new-lesson [subject]` | Creates a lesson. With no subject, it uses the next `ROADMAP.md` subsection that has no lesson. You can also give a subsection number (e.g. `2.3`), a subsection title, or any subject. |
| `/create-multiple-lessons <number>` | Creates the next lessons of the roadmap, e.g. `/create-multiple-lessons 3`. One sub-agent creates each lesson with `/new-lesson`, one after the other. It does not change the current lesson. If a lesson fails, it stops and tells you. |
| `/select-lesson [lesson]` | Selects the current lesson. You can give a folder name, a lesson number, a roadmap subsection, or a subject. With no argument, it selects the next lesson of the roadmap. If the lesson does not exist, it offers to create it. |
| `/check-progress [request]` | Checks the current lesson: the practice of each theory topic, the exercises, and the quiz. It gives feedback and updates your progress. Then it commits your progress. It does not give the solution of an exercise. To see a solution, ask for it, e.g. `/check-progress show solution for exercise 3`. |
| `/check-project [request]` | Checks the project of the current lesson. It runs the project and its acceptance tests, checks each requirement, and checks that your code uses the concepts of the lesson. It gives feedback and updates your progress. Then it commits your progress. To see a solution, ask for it: `/check-project show solution`. |
| `/teacher [question]` | Helps you learn the subject. It does not only give the answer: it guides you to it with questions, analogies, and examples. It does not give the solution of an exercise, a quiz question, or a project. It gives hints instead. If the question is about a lesson that you did not study yet, it tells you, and asks if you want to continue. |
| `/recap` | Tells you your latest progress and the most likely next step. Use it when you come back to your study. It does not change your files. |
| `/commit` | Commits your changes. Each completed item gets its own progress commit. |
| `/bootstrap` | Sets up the repository again, e.g. for a new subject. It asks before it replaces a file. |
| `/bootstrap-update` | Updates this repository to the structure of a new version of the skills. It does not change the content of your lessons. |
| `/update-lessons [lessons]` | Updates the lessons and the other files of this repository to a new version of the skills. It keeps your progress, your code, and your answers. Completed lessons do not change. |

You can create more than one lesson in advance, with `/new-lesson` or `/create-multiple-lessons`. They do not change the current lesson. `/check-progress` checks only the current lesson.

## A lesson

Open `index.html` of the lesson in your browser. It has links to all the pages. Lessons from an older version of the skills can have Markdown files (e.g. `theory.md`), and one `quiz.md` for the questions and your answers. `/update-lessons` converts the lessons that are not complete.

Study the lesson in this order:

1. **Theory.** For each topic folder in `Theory/`, in order:
   1. Read `theory.html`.
   2. Do the two small exercises in `practice.html`. Save each file in the topic folder, with the name that `practice.html` gives.
   3. Do not open `practice-solution.html` before you try the exercises.
2. **Exercises.** For each exercise folder in `Exercises/`, in order:
   1. Read `exercise.html`.
   2. If `exercise.html` has a "Setup" section, do the setup first (e.g. start the database).
   3. Write your code in the exercise folder.
   4. Run the test command from the "How to verify" section of `exercise.html`.
3. **Quiz.** Read `quiz.html`. Write each answer in `quiz-answers.md`, after `**Your answer:**`. Do not open `quiz-key.md` before you answer.
4. **Project.** Read `Project/project.html`. Build the project from scratch in the `Project/` folder. You can also use what you learned in earlier lessons.
   1. Follow the requirements and the interface exactly. The checks use them.
   2. Use the concepts in "Concepts to apply". The check looks for them in your code.
   3. If the project has acceptance tests, run them as the "How to verify" section says.
   4. Run `/check-project`.

You can run `/check-progress` at any time. It checks the work that you did. It also tells you what is missing. `/check-project` checks the project.

If you have a question, or you are blocked on an exercise, run `/teacher <question>`. It guides you to the answer with questions and hints, but it does not give the solutions.

The lessons are HTML pages. Open them in your browser. You do not need an internet connection.

## Track your progress with git

`/commit` and `/check-progress` write progress commits with this template:

```
progress(<lesson or project folder>): <complete | work on> <item>
```

For example:

```
progress(02_<subject>): complete theory 1_<topic>
progress(02_<subject>): complete exercise 1_<exercise_name>
progress(02_<subject>): complete project
progress(02_<subject>): complete lesson
```

To see your progress and your consistency, run:

```bash
git log --format='%ad %s' --date=short --grep='^progress('
```

If this folder is not a git repository, `/commit` does nothing. To get the commits, run `git init`. Then set your git user name and email.

## Change how Claude teaches

Add your teaching preferences to `CLAUDE.md`. For example: "Compare each concept to a language that I know." or "Give shorter theory and more exercises." `/new-lesson` follows them when it writes the next lessons.

Do not remove the `## Study profile` and `## Study environment` sections. You can edit them, e.g. to change your goals.

## Update the skills

The skills come from the `alf-study-skills` repository. To get a new version, run this command in this folder:

```bash
python3 scripts/update-skills.py
```

The script downloads the new version into a temporary folder, installs it here, and deletes the temporary folder.

Start Claude Code again, and run `/update-lessons`. It shows a plan, and asks you to confirm it. Commit your work first.

- A lesson that you completed does not change.
- A lesson that you started gets the new format. Your progress, your code, and your answers stay.
- A lesson that you did not start is updated, or written again.
- The other files, e.g. `state.json` and the home page, are updated too.

To only see what is outdated, run `/update-lessons --check`. To update everything except the lessons, run `/bootstrap-update`.
