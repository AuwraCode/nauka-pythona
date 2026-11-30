// Wspólne funkcje wszystkich stron: API, edytor Monaco, wyniki testów.
"use strict";

const $ = (selector) => document.querySelector(selector);

// Skróty w konwencji systemu: ⌘ na Macu, Ctrl na Windowsie i Linuksie (Monaco i tak mapuje je tak samo).
const IS_MAC = /Mac|iPhone|iPad/.test(navigator.userAgentData?.platform || navigator.platform);

function keys(text) {
  return IS_MAC ? text : text.replaceAll("⌘↵", "Ctrl+Enter").replaceAll("⌘Z", "Ctrl+Z").replaceAll("⌘", "Ctrl+");
}

document.addEventListener("DOMContentLoaded", () => {
  if (IS_MAC) return;
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  for (let node = walker.nextNode(); node; node = walker.nextNode()) {
    if (node.nodeValue.includes("⌘")) node.nodeValue = keys(node.nodeValue);
  }
});

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function lessonApiPath(id) {
  return "/api/lessons/" + id.split("/").map(encodeURIComponent).join("/");
}

// --- zakładki w górnym pasku (wszystkie strony poza ekranem pracy) ---

const TABS = [
  { href: "/", page: "index.html", label: "Start" },
  { href: "course.html", label: "Kurs" },
  { href: "problems.html", label: "Problemy" },
  { href: "ai.html", label: "Zadania od AI" },
  { href: "livecoding.html", label: "Livecoding" },
  { href: "settings.html", label: "Ustawienia", end: true },
];

function renderTabs() {
  const nav = document.querySelector("nav.tabs");
  if (!nav) return;
  const current = location.pathname.split("/").pop() || "index.html";
  for (const tab of TABS) {
    if (tab.end) nav.append(el("span", "spacer"));
    const link = el("a", "tab", tab.label);
    link.href = tab.href;
    if ((tab.page || tab.href) === current) link.setAttribute("aria-current", "page");
    nav.append(link);
  }
}

renderTabs();

// --- liczebniki i daty po polsku ---

// plural(5, "dzień", "dni", "dni") → "5 dni"; formy: 1, 2–4 (bez 12–14), reszta.
function plural(count, one, few, many) {
  const tens = count % 100;
  const units = count % 10;
  const form = count === 1 ? one : units >= 2 && units <= 4 && (tens < 12 || tens > 14) ? few : many;
  return `${count} ${form}`;
}

function isoDay(date) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

// „dziś, 14:02”, „wczoraj, 9:15”, dalej „28 lis”.
function formatWhen(iso) {
  const date = new Date(iso);
  const time = date.toLocaleTimeString("pl-PL", { hour: "numeric", minute: "2-digit" });
  const today = new Date();
  const yesterday = new Date(today.getFullYear(), today.getMonth(), today.getDate() - 1);
  if (isoDay(date) === isoDay(today)) return `dziś, ${time}`;
  if (isoDay(date) === isoDay(yesterday)) return `wczoraj, ${time}`;
  return date.toLocaleDateString("pl-PL", { day: "numeric", month: "short" });
}

// Poziom trudności jako kolorowa etykieta (łatwe / średnie / trudne).
function difficultyLabel(difficulty, label) {
  return el("span", `difficulty ${difficulty}`, label);
}

// Każde żądanie niesie nagłówek X-Learn — serwer odrzuca bez niego wszystko poza GET.
// keepalive pozwala dokończyć zapis, gdy strona jest właśnie zamykana.
async function api(path, { method = "GET", body, keepalive = false } = {}) {
  const options = { method, headers: { "X-Learn": "1" }, keepalive };
  if (body !== undefined) {
    options.headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  let data = null;
  try {
    data = await response.json();
  } catch {
    // odpowiedź bez JSON
  }
  if (!response.ok) {
    const detail = data && data.detail;
    const message = Array.isArray(detail)
      ? detail.map((item) => item.msg).join("; ")
      : typeof detail === "string" ? detail : `Błąd serwera (${response.status})`;
    const error = new Error(message);
    error.status = response.status;
    throw error;
  }
  return data;
}

function formatClock(seconds) {
  const total = Math.max(0, Math.round(seconds));
  return `${String(Math.floor(total / 60)).padStart(2, "0")}:${String(total % 60).padStart(2, "0")}`;
}

function formatDateTime(iso) {
  return new Date(iso).toLocaleString("pl-PL", { dateStyle: "short", timeStyle: "short" });
}

// --- Monaco ---

const EDITOR_THEME = "nauka";

// Motyw edytora w barwach strony: granat + żółć Pythona.
function defineEditorTheme(monaco) {
  monaco.editor.defineTheme(EDITOR_THEME, {
    base: "vs-dark",
    inherit: true,
    rules: [
      { token: "", foreground: "E5ECF6" },
      { token: "keyword", foreground: "FFD43B" },
      { token: "string", foreground: "9FD8A8" },
      { token: "string.escape", foreground: "F5C27A" },
      { token: "number", foreground: "F5A97F" },
      { token: "comment", foreground: "6E84A8", fontStyle: "italic" },
      { token: "delimiter", foreground: "A9B8CF" },
      { token: "type", foreground: "7CC4F5" },
    ],
    colors: {
      "editor.background": "#0B1422",
      "editor.foreground": "#E5ECF6",
      "editor.lineHighlightBackground": "#122036",
      "editor.lineHighlightBorder": "#122036",
      "editorLineNumber.foreground": "#3F5374",
      "editorLineNumber.activeForeground": "#FFD43B",
      "editorCursor.foreground": "#FFD43B",
      "editor.selectionBackground": "#2A4672",
      "editor.inactiveSelectionBackground": "#21385C",
      "editorIndentGuide.background1": "#18283F",
      "editorIndentGuide.activeBackground1": "#2F466B",
      "editorGutter.background": "#0B1422",
      "editorWidget.background": "#13213A",
      "scrollbarSlider.background": "#22344F99",
      "scrollbarSlider.hoverBackground": "#2F466BCC",
      "diffEditor.insertedTextBackground": "#3FB27F40",
      "diffEditor.removedTextBackground": "#F0616D40",
      "diffEditor.insertedLineBackground": "#3FB27F1F",
      "diffEditor.removedLineBackground": "#F0616D1F",
      "diffEditor.diagonalFill": "#22344F",
    },
  });
  monaco.editor.setTheme(EDITOR_THEME);
}

let monacoPromise = null;

// Serwer mówi, skąd wziąć Monaco: lokalna kopia z `make vendor` (offline) albo CDN.
function loadMonaco() {
  if (!monacoPromise) {
    monacoPromise = api("/api/config").then(
      ({ monaco_vs }) =>
        new Promise((resolve, reject) => {
          const vs = new URL(monaco_vs, location.href).href.replace(/\/$/, "");
          const base = vs.slice(0, -"vs".length); // katalog nad vs/ (z ukośnikiem na końcu)
          // Worker startuje z data: URL i dociąga kod przez importScripts — działa
          // tak samo dla CDN (inna domena) i dla lokalnej kopii.
          window.MonacoEnvironment = {
            getWorkerUrl() {
              const source =
                `self.MonacoEnvironment = { baseUrl: "${base}" };` +
                `importScripts("${vs}/base/worker/workerMain.js");`;
              return "data:text/javascript;charset=utf-8," + encodeURIComponent(source);
            },
          };
          const script = document.createElement("script");
          script.src = `${vs}/loader.js`;
          script.onerror = () =>
            reject(new Error("Nie udało się załadować edytora Monaco. Bez internetu uruchom raz `make vendor`."));
          script.onload = () => {
            window.require.config({ paths: { vs } });
            window.require(
              ["vs/editor/editor.main"],
              () => {
                defineEditorTheme(window.monaco);
                resolve(window.monaco);
              },
              reject,
            );
          };
          document.head.append(script);
        }),
    );
  }
  return monacoPromise;
}

async function createEditor(container, code) {
  try {
    const monaco = await loadMonaco();
    return monaco.editor.create(container, {
      value: code,
      language: "python",
      theme: EDITOR_THEME,
      automaticLayout: true,
      fontFamily: "Menlo, Monaco, monospace",
      fontSize: 14,
      lineHeight: 22,
      padding: { top: 14 },
      minimap: { enabled: false },
      tabSize: 4,
      insertSpaces: true,
      detectIndentation: false,
      scrollBeyondLastLine: false,
      renderLineHighlight: "all",
      scrollbar: { verticalScrollbarSize: 10, horizontalScrollbarSize: 10 },
    });
  } catch (error) {
    container.classList.add("editor-error");
    container.textContent = (error && error.message) || String(error);
    return null;
  }
}

// ⌘↵ (Ctrl+Enter poza Makiem) — działa w edytorze i poza nim.
// Handler musi sam ignorować wywołania w trakcie biegu (oba nasłuchy mogą zadziałać naraz).
function bindRunShortcut(editor, handler) {
  editor.addCommand(window.monaco.KeyMod.CtrlCmd | window.monaco.KeyCode.Enter, handler);
  document.addEventListener("keydown", (event) => {
    if ((event.metaKey || event.ctrlKey) && event.key === "Enter") {
      event.preventDefault();
      handler();
    }
  });
}

// Przenosi do linii w edytorze i na chwilę ją podświetla (np. linia, w której poleciał wyjątek).
function revealLine(editor, line) {
  editor.revealLineInCenter(line);
  editor.setPosition({ lineNumber: line, column: 1 });
  editor.focus();
  const marks = editor.createDecorationsCollection([
    { range: new window.monaco.Range(line, 1, line, 1), options: { isWholeLine: true, className: "error-line" } },
  ]);
  setTimeout(() => marks.clear(), 2500);
}

// Edytor różnic: po lewej `original`, po prawej `modified`.
async function showDiff(container, original, modified) {
  const monaco = await loadMonaco();
  if (!container.diffEditor) {
    container.diffEditor = monaco.editor.createDiffEditor(container, {
      theme: EDITOR_THEME,
      readOnly: true,
      originalEditable: false,
      renderSideBySide: true,
      automaticLayout: true,
      fontFamily: "Menlo, Monaco, monospace",
      fontSize: 13,
      lineHeight: 20,
      minimap: { enabled: false },
      scrollBeyondLastLine: false,
    });
  }
  const previous = container.diffEditor.getModel();
  container.diffEditor.setModel({
    original: monaco.editor.createModel(original, "python"),
    modified: monaco.editor.createModel(modified, "python"),
  });
  if (previous) {
    previous.original.dispose();
    previous.modified.dispose();
  }
}

// --- teoria ---

// Przykłady w teorii i podpowiedziach kolorowane tym samym motywem co edytor.
async function colorizeCode(root) {
  const blocks = root.querySelectorAll("pre > code.language-python:not(.colorized)");
  if (!blocks.length) return;
  try {
    const monaco = await loadMonaco();
    for (const code of blocks) {
      // Bez końcowego \n — inaczej colorize dokleja pustą linię na dole bloku.
      const source = code.textContent.replace(/\n+$/, "");
      code.innerHTML = await monaco.editor.colorize(source, "python", { tabSize: 4 });
      code.classList.add("colorized");
    }
  } catch {
    // bez Monaco przykłady zostają zwykłym tekstem
  }
}

// Sekcję „## Zadanie” i wszystko po niej zbiera w wyróżniony blok.
function markTask(theory) {
  const heading = [...theory.querySelectorAll(":scope > h2")].find((h) => h.textContent.trim().startsWith("Zadanie"));
  if (!heading) return;
  const task = el("section", "task");
  heading.before(task);
  while (task.nextSibling) task.append(task.nextSibling);
}

// --- wyniki testów ---

const OUTCOME_LABELS = { passed: "zaliczony", failed: "niezaliczony", error: "błąd", skipped: "pominięty" };

function collapsible(label, text, open = false) {
  const details = el("details");
  details.open = open;
  details.append(el("summary", null, label), el("pre", null, text));
  return details;
}

// Kratka na test w kolejności uruchamiania — jak kropki `....F..` w pytest.
function testStrip(tests) {
  const passed = tests.filter((test) => test.outcome === "passed").length;
  const strip = el("div", "test-strip");
  strip.setAttribute("role", "img");
  strip.setAttribute("aria-label", `${passed} z ${tests.length} testów zaliczonych`);
  tests.forEach((test, index) => {
    const cell = el("span", `cell ${test.outcome}`);
    cell.title = `${test.name} — ${OUTCOME_LABELS[test.outcome] || test.outcome}`;
    cell.style.setProperty("--i", index);
    strip.append(cell);
  });
  return strip;
}

// Różnica znak po znaku (najdłuższy wspólny podciąg). Zwraca odcinki obu napisów
// z flagą `changed` albo null, gdy napisy są za długie albo nie mają nic wspólnego.
function charDiff(expected, actual) {
  const n = expected.length;
  const m = actual.length;
  if (!n || !m || n * m > 40000) return null;
  const lcs = Array.from({ length: n + 1 }, () => new Uint16Array(m + 1));
  for (let i = n - 1; i >= 0; i--) {
    for (let j = m - 1; j >= 0; j--) {
      lcs[i][j] = expected[i] === actual[j] ? lcs[i + 1][j + 1] + 1 : Math.max(lcs[i + 1][j], lcs[i][j + 1]);
    }
  }
  if (lcs[0][0] === 0) return null;
  const left = [];
  const right = [];
  const push = (segments, char, changed) => {
    const last = segments[segments.length - 1];
    if (last && last.changed === changed) last.text += char;
    else segments.push({ text: char, changed });
  };
  let i = 0;
  let j = 0;
  while (i < n && j < m) {
    if (expected[i] === actual[j]) {
      push(left, expected[i++], false);
      push(right, actual[j++], false);
    } else if (lcs[i + 1][j] >= lcs[i][j + 1]) {
      push(left, expected[i++], true);
    } else {
      push(right, actual[j++], true);
    }
  }
  while (i < n) push(left, expected[i++], true);
  while (j < m) push(right, actual[j++], true);
  return { expected: left, actual: right };
}

function verdictRow(label, text, segments, kind, typeName) {
  const row = el("div", `verdict-row ${kind}`);
  const value = el("code", "verdict-value");
  if (segments) {
    for (const segment of segments) {
      value.append(segment.changed ? el("mark", null, segment.text) : document.createTextNode(segment.text));
    }
  } else {
    value.textContent = text;
  }
  row.append(el("span", "verdict-label", label), value);
  if (typeName) row.append(el("span", "verdict-type", typeName));
  return row;
}

// „Oczekiwano / Otrzymano” zamiast diffu pytesta. Typy pokazujemy tylko, gdy się różnią.
function renderVerdict(test, onLine) {
  const box = el("div", "verdict");
  if (test.call) box.append(el("div", "verdict-call", test.call));
  const cmp = test.comparison;
  if (cmp) {
    const diff = charDiff(cmp.expected, cmp.actual);
    const types = cmp.expected_type !== cmp.actual_type;
    box.append(
      verdictRow("Oczekiwano", cmp.expected, diff && diff.expected, "expected", types ? cmp.expected_type : ""),
      verdictRow("Otrzymano", cmp.actual, diff && diff.actual, "actual", types ? cmp.actual_type : ""),
    );
    if (cmp.actual === "None" && cmp.expected !== "None") {
      box.append(el("p", "verdict-note", "None oznacza, że funkcja nic nie zwróciła — sprawdź, czy kończy się return (print tylko wypisuje)."));
    }
  } else if (test.missing_exception) {
    box.append(
      verdictRow("Oczekiwano", `zgłoszenia wyjątku ${test.missing_exception}`, null, "expected", ""),
      verdictRow("Otrzymano", "brak wyjątku — funkcja zakończyła się bez błędu", null, "actual", ""),
    );
  } else if (test.message) {
    box.append(el("pre", "message", test.message));
  }
  if (test.user_line && onLine) {
    const button = el("button", "line-link", `Pokaż linię ${test.user_line} w edytorze`);
    button.type = "button";
    button.addEventListener("click", () => onLine(test.user_line));
    box.append(button);
  }
  return box;
}

// Wszystko z wyników trafia na stronę przez textContent — output testów to nie HTML.
// Najpierw to, co trzeba poprawić; zaliczone testy niżej, bez komunikatów.
// `onLine(n)` (opcjonalnie) przenosi do linii n w edytorze.
function renderResults(container, result, { onLine } = {}) {
  container.replaceChildren();
  const head = el("div", "result-head");
  head.append(el("p", `summary ${result.status}`, result.summary));
  if (result.duration_s) head.append(el("span", "muted", `${result.duration_s.toFixed(1)} s`));
  container.append(head);

  if (result.tests.length) {
    container.append(testStrip(result.tests));
    const failing = result.tests.filter((test) => test.outcome !== "passed");
    const passing = result.tests.filter((test) => test.outcome === "passed");
    if (failing.length) {
      const list = el("ul", "tests");
      for (const test of failing) {
        const item = el("li", test.outcome);
        item.append(el("div", "test-name", test.name), renderVerdict(test, onLine));
        const structured = test.comparison || test.missing_exception;
        const details = structured ? [test.message, test.details].filter(Boolean).join("\n\n") : test.details;
        if (details) item.append(collapsible(structured ? "Szczegóły z pytesta" : "Traceback", details, false));
        list.append(item);
      }
      container.append(el("h3", "list-title", `Do poprawy (${failing.length})`), list);
    }
    if (passing.length) {
      const list = el("ul", "tests passed-list");
      for (const test of passing) {
        const item = el("li", "passed");
        item.append(el("div", "test-name", test.name));
        list.append(item);
      }
      container.append(el("h3", "list-title", `Zaliczone (${passing.length})`), list);
    }
  }
  if (result.output) {
    const open = result.status === "timeout" || !result.tests.length;
    container.append(collapsible("Pełny output pytest", result.output, open));
  }
}
