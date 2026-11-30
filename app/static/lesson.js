"use strict";

// Ta sama strona obsługuje lekcje (?id=), problemy (?problem=) i zadania od AI (?ai=).
const params = new URLSearchParams(location.search);
const basePath = params.has("problem")
  ? `/api/problems/${encodeURIComponent(params.get("problem"))}`
  : params.has("ai")
    ? `/api/ai/tasks/${encodeURIComponent(params.get("ai"))}`
    : lessonApiPath(params.get("id") || "");
const KIND_TEXTS = {
  lesson: { badge: "Zaliczona", done: "Lekcja zaliczona" },
  problem: { badge: "Rozwiązany", done: "Problem rozwiązany" },
  ai: { badge: "Zaliczone", done: "Zadanie zaliczone" },
};
const RUN_LABEL = "Uruchom testy";
const SAVE_DELAY_MS = 800;

let lesson = null;
let editor = null;
let revealedHints = [];
let solutionCode = null;
let saveTimer = null;
let savedCode = null; // ostatnio zapisana treść — nie wysyłamy dwa razy tego samego

function showCompleted(completed) {
  $("#badge").hidden = !completed;
  $("#solution").hidden = !completed; // rozwiązanie i porównanie istnieją dopiero po zaliczeniu
  const next = $("#next");
  if (lesson.next) {
    next.href = lesson.next.href;
    next.title = lesson.next.title;
    next.textContent = lesson.next.label;
  }
  next.hidden = !(completed && lesson.next);
}

// Nad treścią problemu albo zadania od AI: tematy (i skąd się wzięło zadanie od AI).
function renderMeta() {
  const meta = $("#exercise-meta");
  const tags = lesson.tags || lesson.topics || [];
  for (const tag of tags) meta.append(el("span", "tag", tag));
  if (lesson.kind === "ai") {
    meta.append(el("span", "ai-origin", "Zadanie ułożył Claude. Aplikacja sprawdziła, że rozwiązanie wzorcowe przechodzi testy."));
  }
  meta.hidden = !meta.childElementCount;
}

// --- autozapis wersji roboczej ---

function setSaveStatus(text) {
  $("#save-status").textContent = text;
}

async function saveDraft({ keepalive = false } = {}) {
  clearTimeout(saveTimer);
  saveTimer = null;
  if (!editor) return;
  const code = editor.getValue();
  if (code === savedCode) return;
  try {
    await api(`${basePath}/draft`, { method: "PUT", body: { code }, keepalive });
    savedCode = code;
    setSaveStatus(`Zapisano ${new Date().toLocaleTimeString("pl-PL")}`);
  } catch (error) {
    setSaveStatus(`Nie zapisano: ${error.message}`);
  }
}

function scheduleSave() {
  setSaveStatus("Zapisywanie…");
  clearTimeout(saveTimer);
  saveTimer = setTimeout(saveDraft, SAVE_DELAY_MS);
}

// Dokończ zapis, gdy karta znika z widoku albo strona jest zamykana.
document.addEventListener("visibilitychange", () => {
  if (document.visibilityState === "hidden") saveDraft({ keepalive: true });
});
window.addEventListener("pagehide", () => saveDraft({ keepalive: true }));

// Zamiana całej treści jako jedna edycja — ⌘Z ją cofa.
function resetToStarter() {
  const model = editor.getModel();
  editor.pushUndoStop();
  editor.executeEdits("reset-starter", [{ range: model.getFullModelRange(), text: lesson.starter_code }]);
  editor.pushUndoStop();
  editor.focus();
  $("#results").replaceChildren(
    el("p", "muted", keys("Przywrócono kod startowy. Jeśli to pomyłka, cofnij zmianę w edytorze: ⌘Z.")),
  );
}

// --- podpowiedzi ---

function renderHints(hints, total) {
  revealedHints = hints;
  $("#hints").hidden = total === 0;
  const list = $("#hints-list");
  list.replaceChildren();
  hints.forEach((html, index) => {
    const box = el("div", "hint");
    const body = el("div");
    body.innerHTML = html; // HTML z serwera: Markdown z wyłączonym surowym HTML
    box.append(el("strong", null, `Podpowiedź ${index + 1}`), body);
    list.append(box);
  });
  colorizeCode(list);
  const button = $("#hint-btn");
  const left = total - hints.length;
  button.disabled = left === 0;
  button.textContent =
    left === 0
      ? `Wykorzystano wszystkie podpowiedzi (${total}/${total})`
      : `Pokaż podpowiedź (${hints.length + 1}/${total})`;
}

async function revealHint() {
  const button = $("#hint-btn");
  button.disabled = true;
  try {
    const data = await api(`${basePath}/hints/${revealedHints.length + 1}`, { method: "POST" });
    renderHints(data.hints, data.hints_total);
  } catch (error) {
    button.disabled = false;
    button.textContent = `Błąd: ${error.message}`;
  }
}

// --- rozwiązanie wzorcowe i porównanie ---

async function getSolution() {
  if (solutionCode === null) solutionCode = (await api(`${basePath}/solution`)).code;
  return solutionCode;
}

async function showSolution() {
  const button = $("#solution-btn");
  try {
    const pre = $("#solution-code");
    pre.textContent = await getSolution();
    pre.hidden = false;
    button.hidden = true;
  } catch (error) {
    button.textContent = `Błąd: ${error.message}`;
  }
}

async function openDiff() {
  try {
    const solution = await getSolution();
    $("#diff-overlay").hidden = false; // najpierw widoczny kontener, potem edytor (inaczej ma 0 px)
    await showDiff($("#diff-editor"), editor.getValue(), solution);
  } catch (error) {
    $("#diff-overlay").hidden = true;
    $("#diff-btn").textContent = `Błąd: ${error.message}`;
  }
}

function closeDiff() {
  $("#diff-overlay").hidden = true;
  if (editor) editor.focus();
}

document.addEventListener("keydown", (event) => {
  if (event.key === "Escape" && !$("#diff-overlay").hidden) closeDiff();
});

// --- „Wyjaśnij mój błąd” (Claude) ---

function addExplainButton(results) {
  const bar = el("div", "explain-bar");
  const button = el("button", "explain-btn", "Wyjaśnij mój błąd");
  button.type = "button";
  bar.append(button, el("span", "muted", "Claude przeanalizuje Twój kod i nieudane testy."));
  button.addEventListener("click", () => explainMistake(bar, button));
  results.prepend(bar);
}

async function explainMistake(bar, button) {
  button.disabled = true;
  button.textContent = "Claude analizuje Twój kod…";
  let box = bar.nextElementSibling;
  if (!box || !box.classList.contains("ai-explanation")) {
    box = el("section", "ai-explanation");
    bar.after(box);
  }
  box.classList.remove("error");
  box.replaceChildren(el("p", "muted", "To zwykle trwa kilka sekund."));
  try {
    const data = await api(`${basePath}/explain`, { method: "POST", body: { code: editor.getValue() } });
    const body = el("div", "ai-body");
    body.innerHTML = data.html; // Markdown z serwera z wyłączonym surowym HTML
    box.replaceChildren(
      el("h3", null, "Wyjaśnienie"),
      body,
      el("p", "ai-note", "Wygenerował Claude i może się mylić. Rozwiązania wzorcowego nie widział."),
    );
    colorizeCode(body);
    button.textContent = "Wyjaśnij ponownie";
  } catch (error) {
    box.classList.add("error");
    box.replaceChildren(el("p", null, error.message));
    if (error.message.includes("Ustawieniach")) {
      const link = el("a", null, "Otwórz Ustawienia");
      link.href = "settings.html";
      box.append(link);
    }
    button.textContent = "Spróbuj ponownie";
  } finally {
    button.disabled = false;
  }
}

// --- testy ---

async function runTests() {
  const button = $("#run");
  if (!editor || button.disabled) return; // ⌘↵ w trakcie biegu nic nie robi
  const results = $("#results");
  const label = button.querySelector(".label");
  button.disabled = true;
  label.textContent = "Uruchamiam…";
  saveDraft(); // przy okazji zapisz wersję roboczą
  results.replaceChildren(el("p", "muted", "Uruchamiam testy…"));
  try {
    const result = await api(`${basePath}/run`, { method: "POST", body: { code: editor.getValue() } });
    renderResults(results, result, { onLine: (line) => revealLine(editor, line) });
    if (result.status !== "passed") addExplainButton(results);
    if (result.newly_completed) {
      const done = KIND_TEXTS[lesson.kind].done;
      const message = lesson.next
        ? `${done}. Rozwiązanie wzorcowe czeka po lewej, a „${lesson.next.label}” — na górze.`
        : `${done}. Rozwiązanie wzorcowe czeka po lewej.`;
      results.prepend(el("p", "congrats", message));
    }
    showCompleted(result.completed);
  } catch (error) {
    results.replaceChildren(el("p", "summary error", `Błąd: ${error.message}`));
  } finally {
    button.disabled = false;
    label.textContent = RUN_LABEL;
  }
}

async function init() {
  try {
    lesson = await api(basePath);
  } catch (error) {
    $("#title").textContent = `Błąd: ${error.message}`;
    return;
  }
  document.title = `${lesson.title} — Nauka Pythona`;
  $("#title").textContent = lesson.title;
  const section = $("#section");
  section.textContent = lesson.section.title.replace(/^\d+\s*[—–-]\s*/, "");
  section.href = lesson.section.href;
  if (lesson.difficulty) $("#difficulty-slot").replaceWith(difficultyLabel(lesson.difficulty, lesson.difficulty_label));
  $("#badge").textContent = KIND_TEXTS[lesson.kind].badge;
  renderMeta();
  const theory = $("#theory");
  theory.innerHTML = lesson.theory_html; // HTML z serwera: Markdown z wyłączonym surowym HTML
  markTask(theory);
  renderHints(lesson.hints, lesson.hints_total);
  showCompleted(lesson.completed);
  $("#hint-btn").addEventListener("click", revealHint);
  $("#solution-btn").addEventListener("click", showSolution);
  $("#diff-btn").addEventListener("click", openDiff);
  $("#diff-close").addEventListener("click", closeDiff);

  const initialCode = lesson.draft_code ?? lesson.starter_code;
  editor = await createEditor($("#editor"), initialCode);
  if (!editor) return;
  colorizeCode(theory);
  savedCode = initialCode;
  if (lesson.draft_code !== null && lesson.draft_code !== lesson.starter_code) {
    setSaveStatus("Wczytano zapisaną wersję roboczą");
  }
  editor.onDidChangeModelContent(scheduleSave);
  bindRunShortcut(editor, runTests);
  for (const id of ["#run", "#reset"]) $(id).disabled = false;
  $("#run").addEventListener("click", runTests);
  $("#reset").addEventListener("click", resetToStarter);
}

init();
