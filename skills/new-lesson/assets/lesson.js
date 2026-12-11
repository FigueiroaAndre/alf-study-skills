// Shared behavior of the lesson pages: syntax colors, copy buttons and tabs.
// /new-lesson copies this file to page-assets/ in the study repository.
// No dependencies. It works offline, from a file:// page.
(() => {
  const KEYWORDS = new Set((
    "abstract and as assert async await base bool boolean break byte case catch char class const continue def default " +
    "defer del delete do double elif else end enum except export extends extern false final finally fixed float fn for " +
    "foreach from func function global go goto if impl implements import in instanceof int interface internal is lambda " +
    "let long loop match mod module mut namespace native new nil non-sealed none not null object of open operator or " +
    "override package pass permits private protected public raise readonly record ref return sealed select self short " +
    "static string struct super switch synchronized template then this throw throws trait transient true try type typeof " +
    "undefined union unless unsafe until use using val var virtual void volatile when where while with yield"
  ).split(" "));
  const SHELL = new Set("case do done echo elif else esac exit export fi for function if in local return then until while".split(" "));
  const SQL = new Set((
    "add all alter and as asc begin between by case check commit constraint create cross default delete desc distinct drop " +
    "else end exists explain foreign from full group having in index inner insert into is join key left like limit not null " +
    "offset on or order outer primary references returning right rollback select set table then union unique update values " +
    "view when where with"
  ).split(" "));
  const HASH = /^(python|py|bash|sh|zsh|shell|ruby|rb|yaml|yml|toml|dockerfile|makefile|perl|r|elixir|powershell)$/;
  const DASH = /^(sql|lua|haskell|hs|elm|ada)$/;
  const MARKUP = /^(html|xml|svg|vue)$/;
  const PLAIN = /^(|text|txt|console|output|diff|markdown|md)$/;

  function pattern(lang) {
    if (MARKUP.test(lang)) return /(<!--[\s\S]*?-->)|(?<==)("[^"]*"|'[^']*')|(<\/?[\w:-]+|\/?>)/g;
    const line = HASH.test(lang) ? "(?<![\\w$&{])#.*" : DASH.test(lang) ? "--.*" : lang === "css" ? "(?!)" : "\\/\\/.*";
    const block = HASH.test(lang) ? "(?!)" : "\\/\\*[\\s\\S]*?\\*\\/";
    const text = '"""[\\s\\S]*?"""|"(?:\\\\.|[^"\\\\\\n])*"|\'(?:\\\\.|[^\'\\\\\\n])*\'|`(?:\\\\.|[^`\\\\])*`';
    return new RegExp(`(${line}|${block})|(${text})|([A-Za-z_$][\\w$]*(?:-[A-Za-z][\\w-]*)?)|(\\b\\d[\\w.]*)`, "g");
  }

  function highlight(code, lang) {
    if (PLAIN.test(lang) || code.children.length) return;
    const source = code.textContent;
    const words = lang === "sql" ? SQL : /^(bash|sh|zsh|shell)$/.test(lang) ? SHELL : KEYWORDS;
    const colorWords = !/^(css|json|yaml|yml|toml)$/.test(lang);
    const out = document.createDocumentFragment();
    let last = 0;
    for (const m of source.matchAll(pattern(lang))) {
      const [token, comment, string, word, number] = m;
      let kind = comment ? "comment" : string ? "string" : number ? "number" : "";
      if (word) {
        if (MARKUP.test(lang)) kind = "keyword";
        else if (colorWords && source[m.index - 1] !== "." && words.has(lang === "sql" ? word.toLowerCase() : word)) kind = "keyword";
      }
      if (!kind) continue;
      out.append(source.slice(last, m.index));
      const span = document.createElement("span");
      span.className = "tok-" + kind;
      span.textContent = token;
      out.append(span);
      last = m.index + token.length;
    }
    out.append(source.slice(last));
    code.replaceChildren(out);
  }

  function addCopyButton(pre) {
    const box = document.createElement("div");
    const button = document.createElement("button");
    box.className = "code";
    button.type = "button";
    button.textContent = "Copy";
    button.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(pre.textContent);
        button.textContent = "✓";
      } catch {
        getSelection().selectAllChildren(pre);
      }
      setTimeout(() => { button.textContent = "Copy"; }, 1500);
    });
    pre.replaceWith(box);
    box.append(pre, button);
  }

  function setUpTabs(tabs, index) {
    const panels = [...tabs.children].filter((el) => el.dataset.tab);
    const list = document.createElement("div");
    list.setAttribute("role", "tablist");
    const buttons = panels.map((panel, i) => {
      const button = document.createElement("button");
      button.type = "button";
      button.id = `tab-${index}-${i}`;
      button.textContent = panel.dataset.tab;
      button.setAttribute("role", "tab");
      panel.setAttribute("role", "tabpanel");
      panel.setAttribute("aria-labelledby", button.id);
      button.addEventListener("click", () => select(i));
      list.append(button);
      return button;
    });
    function select(i) {
      panels.forEach((panel, j) => { panel.hidden = i !== j; });
      buttons.forEach((button, j) => {
        button.setAttribute("aria-selected", i === j);
        button.tabIndex = i === j ? 0 : -1;
      });
    }
    list.addEventListener("keydown", (event) => {
      const step = { ArrowRight: 1, ArrowLeft: -1 }[event.key];
      if (!step) return;
      const i = (buttons.indexOf(document.activeElement) + step + buttons.length) % buttons.length;
      select(i);
      buttons[i].focus();
    });
    tabs.prepend(list);
    if (panels.length) select(0);
  }

  document.querySelectorAll("pre[data-lang]").forEach((pre) => {
    highlight(pre.querySelector("code") || pre, pre.dataset.lang.toLowerCase());
    addCopyButton(pre);
  });
  document.querySelectorAll(".tabs").forEach(setUpTabs);
})();
