# Lesson pages

This guide tells you how to write the pages that the student reads. The `new-lesson` and `update-lessons` skills and their agents follow it. All the pages are HTML, they share one style, and they work offline: the student opens them with a double-click.

## Which files are pages

| File | Page or not |
| --- | --- |
| `index.html` (in the lesson folder), `theory.html`, `practice.html`, `practice-solution.html`, `exercise.html`, `checklist.html`, `quiz.html`, `project.html` | HTML page |
| `quiz-answers.md` (the student writes the answers), `quiz-key.md` (the answer key) | Markdown |
| `CLAUDE.md`, `ROADMAP.md`, `PROGRESS.md`, `README.md` in the root | Markdown |

These page names are reserved. The student never edits a page.

Lessons from an older version have Markdown files with the same names (e.g. `theory.md`). Read them when you need them. Do not convert them: only the `update-lessons` skill does that.

## Write the page

The agents give the structure of each page as an outline in Markdown notation, because it is short. Write it as HTML: `#` is `<h1>`, `##` is `<h2>`, a code block is `<pre>`, and so on.

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>1. Page title</title>
  <link rel="stylesheet" href="../../../../page-assets/lesson.css">
</head>
<body>
<main>
  <nav><a href="../../index.html">03. Lesson title</a></nav>
  <header>
    <p class="eyebrow">Theory 1</p>
    <h1>1. Page title</h1>
    <p class="lead">One or two sentences: what the page is about.</p>
  </header>

  <h2>Section title</h2>
  <p>Text.</p>

  <nav class="bottom"><a href="practice.html">Previous page</a> <a class="next" href="../2_topic/theory.html">Next page</a></nav>
</main>
<script src="../../../../page-assets/lesson.js"></script>
</body>
</html>
```

Rules:

- **`lang`** is the code of the language of the study profile (e.g. `en`, `pt-BR`). Write all the text in that language, also the `eyebrow` and the links.
- **The path of `page-assets/`** depends on the folder: `../../../../page-assets/` in a `Theory/<N>_<topic>/` or `Exercises/<N>_<name>/` folder, `../../../page-assets/` in `Project/`, and `../../page-assets/` in the lesson folder.
- **Do not write CSS for the page.** Do not use `style` attributes or change colors and fonts. Use the parts below, so that all the pages look the same. The only exception is the small CSS that a demo needs (see [Demos](#demos)).
- **Navigation:** the first `<nav>` links the `index.html` of the lesson (in the start page itself, the home page). In the bottom `<nav>`, link only pages that you know: in the theory, `theory.html` → `practice.html` → the `theory.html` of the next topic. In an exercise, the exercise before and after it in the plan. Leave out a link that has no target. It is correct if the target does not exist yet: another agent writes it.
- **Escape code and text:** write `<` as `&lt;`, `>` as `&gt;` and `&` as `&amp;`, in code blocks too. For example, `List&lt;String&gt;`. This is the most frequent mistake.
- Never load anything from the internet (fonts, scripts, styles, images). A normal link to a web page is fine.

### Fixed names

The commands search for these names. Keep them in English, in all languages:

| Page | Name | What it is |
| --- | --- | --- |
| `theory.html` | `<meta name="covers" content="PROGRESS.md 1.1 Title">` in `<head>` | The roadmap subsection of the lesson. `content="none"` if it is not in the roadmap. All the topics of a lesson have the same value. |
| `exercise.html` | `<h2 id="setup">`, `<h2 id="requirements">`, `<h2 id="verify">` | The sections "Setup" (only if the exercise has setup files), "Requirements" and "How to verify". |
| `project.html` | `<h2 id="interface">`, `<h2 id="concepts">`, `<h2 id="verify">` | The sections "Interface", "Concepts to apply" and "How to verify". |
| `project.html` | `<li id="r1"><strong>R1.</strong> …`, `<li id="c1"><strong>C1.</strong> …` | The requirements and the concepts to apply. Put them in a `<ul>`. |
| `quiz.html` | `<section class="question" id="q1">` | One question. |

When a command names a section (e.g. "How to verify"), it means the section with this `id`. The title of the section is in the language of the study profile.

## Parts

Use a part only when it helps. Most pages are text, code, and one or two parts.

**Code.** `data-lang` gives the syntax colors and the copy button. Put the first line of the code right after `<code>`. For the output of a program, use `class="output"`.

```html
<pre data-lang="python"><code>names = ["Ana", "Leo"]
print(len(names))</code></pre>
<pre class="output"><code>2</code></pre>
```

**Boxes.** Use `note`, `tip`, `warning` or `takeaways`. Use few of them: if all is important, nothing is.

```html
<aside class="warning"><strong>Common pitfall</strong><p>Text.</p></aside>
```

**Hints.** The text is hidden until the student opens it.

```html
<details><summary>Hint 1</summary><p>Text.</p></details>
```

**Tables.** Put each table in `<div class="table">`, so it scrolls on a narrow screen.

```html
<div class="table"><table><thead><tr><th>A</th><th>B</th></tr></thead><tbody><tr><td>1</td><td>2</td></tr></tbody></table></div>
```

**Tabs.** For 2 to 4 versions of the same thing that the student compares (e.g. the same program in two languages). Do not hide text that all students must read.

```html
<div class="tabs">
  <section data-tab="Before"><pre data-lang="sql"><code>SELECT 1;</code></pre></section>
  <section data-tab="After"><pre data-lang="sql"><code>SELECT 2;</code></pre></section>
</div>
```

**Cards.** For 2 or 3 short items side by side.

```html
<div class="cards"><div class="card"><h3>Title</h3><p>Text.</p></div><div class="card"><h3>Title</h3><p>Text.</p></div></div>
```

### Diagrams

Draw a diagram as inline SVG. Use the classes `node`, `node accent`, `edge`, `arrow` and `label`, not colors, so that it fits the page. The pages are dark on the screen, and light on paper.

```html
<figure>
  <svg viewBox="0 0 520 100" width="520" role="img" aria-label="The browser sends a request to the server">
    <defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path class="arrow" d="M0 0 L10 5 L0 10 z"/></marker></defs>
    <rect class="node accent" x="10" y="25" width="140" height="50" rx="8"/>
    <text x="80" y="55" text-anchor="middle">Browser</text>
    <path class="edge" d="M150 50 H370" marker-end="url(#arrow)"/>
    <text class="label" x="260" y="40" text-anchor="middle">GET /users</text>
    <rect class="node" x="370" y="25" width="140" height="50" rx="8"/>
    <text x="440" y="55" text-anchor="middle">Server</text>
  </svg>
  <figcaption>What the diagram shows.</figcaption>
</figure>
```

- Put `<text>` after the shape that it is in. A box needs about 9 units of width for each character, plus 24.
- Use one `id="arrow"` marker for each page. The other diagrams of the page can use it too. A diagram in a tab needs its own marker, with a different `id`, because a marker in a hidden tab is not drawn.
- Give the SVG an `aria-label` that says what it shows.

### Demos

A demo lets the student change something and see the effect, e.g. a slider that changes a value, or a button that runs the next step of an algorithm. Add one only when the student learns more by trying than by reading.

```html
<figure class="demo" id="demo-counter">
  <button type="button">Add an item</button>
  <p>Items: <output>0</output></p>
  <figcaption>Click the button. The list grows.</figcaption>
  <script>
    (() => {
      const demo = document.getElementById("demo-counter");
      let count = 0;
      demo.querySelector("button").onclick = () => { demo.querySelector("output").textContent = ++count; };
    })();
  </script>
</figure>
```

For a visual result (layout, styles, a component), put a small HTML file in `assets/` and show it with `<iframe src="assets/flexbox_row.html" title="Three boxes in a row"></iframe>` in a `<figure>`.

## The start page

`index.html` in the lesson folder is the start page of the lesson. It has the links in study order, and it shows the status of each item. Its first `<nav>` links the home page of the study repository: `<nav><a href="../../index.html">Study home</a></nav>`. It has no bottom `<nav>`.

```html
<h2>Theory</h2>
<ol>
  <li id="theory-1"><a href="Theory/1_topic/theory.html">Topic title</a>, then the <a href="Theory/1_topic/practice.html">practice</a> <span class="status completed">✓ Completed</span></li>
</ol>
<h2>Exercises</h2>
<ol>
  <li id="exercise-1"><a href="Exercises/1_name/exercise.html">Exercise title</a> <span class="status started">◐ Started</span></li>
</ol>
<h2>Quiz</h2>
<p id="quiz"><a href="quiz.html">Answer the questions</a>, and write your answers in <code>quiz-answers.md</code> <span class="status">○ Not started</span></p>
<h2>Project</h2>
<p id="project"><a href="Project/project.html">Project title</a> <span class="status">○ Not started</span></p>
```

There are three statuses. Write the text of the status in the language of the page:

| Status | Meaning | HTML |
| --- | --- | --- |
| Not started | The student has no work for the item. | `<span class="status">○ Not started</span>` |
| Started | The student has work for the item, but the item is not complete. | `<span class="status started">◐ Started</span>` |
| Completed | The item is complete in `progress.json`. | `<span class="status completed">✓ Completed</span>` |

Keep the `id` values in English: `theory-<N>`, `exercise-<N>`, `quiz` and `project`, where `<N>` is the number of the folder. The commands use them to find the items. Add one line under the title of the page that says that `/check-progress` and `/check-project` update the status.

## The home page

`index.html` in the root of the study repository is the home page. It shows the roadmap, the progress, and a link to the start page of each lesson. The script `../scripts/build_home.py` (relative to this guide) builds it. Never write or edit this page by hand: the script replaces it.

Run the script from the root of the study repository:

```bash
python3 <path>/build_home.py
```

- The script reads `ROADMAP.md`, `PROGRESS.md`, `state.json` and the lessons, so run it after you update them. It also copies the shared style to `page-assets/`.
- **Language:** the texts of the page are in English. For another language, if `page-assets/labels.json` does not exist, first run the script with `--print-labels`, translate the values (keep the keys, `{done}` and `{total}`, and set `lang` to the language code), and save the result as `page-assets/labels.json`.
- If Python is not available, or the script fails, do not write the page yourself. Tell the user, and continue.

## Check the page

1. Run the check script `../scripts/check_pages.py` (relative to this guide) on your pages:

   ```bash
   python3 <path>/check_pages.py <page or folder>
   ```

   Fix all the errors. A warning about a page that another agent writes is fine. If Python is not available, read the pages again, and look for a `<` in code that is not escaped.
2. If the page has a diagram or a demo, and a headless browser is available, take a screenshot in a temporary directory and look at it. Make sure that no text is cut or on top of other text.
