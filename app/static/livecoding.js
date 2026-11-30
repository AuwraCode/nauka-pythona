"use strict";

const SAMPLE_LABEL = "Uruchom testy przykładowe";
const STATE_LABELS = {
  passed: "zaliczone",
  failed: "niezaliczone",
  in_progress: "w trakcie",
  abandoned: "przerwana",
};

let editor = null;
let task = null;
let deadline = 0;
let timerId = null;
let submitted = false;

// --- ekran startowy: historia prób ---

function renderHistory(attempts) {
  const container = $("#history");
  if (!attempts.length) {
    container.replaceChildren(el("p", "empty", "Jeszcze nie było żadnej próby. Pierwsza zacznie się po „Rozpocznij”."));
    return;
  }
  const passed = attempts.filter((attempt) => attempt.state === "passed").length;
  const table = el("table", "history");
  const header = el("tr");
  for (const label of ["Kiedy", "Zadanie", "Wynik", "Testy", "Czas", "Testy przykładowe"]) {
    header.append(el("th", null, label));
  }
  table.append(header);
  for (const attempt of attempts) {
    const row = el("tr", attempt.state);
    row.append(
      el("td", null, formatDateTime(attempt.started_at)),
      el("td", null, attempt.title),
      el("td", "state", STATE_LABELS[attempt.state] + (attempt.time_up ? " (koniec czasu)" : "")),
      el("td", null, attempt.finished ? `${attempt.tests_passed}/${attempt.tests_total}` : "—"),
      el("td", null, attempt.duration_s === null ? "—" : formatClock(attempt.duration_s)),
      el("td", null, `${attempt.sample_runs}×`),
    );
    table.append(row);
  }
  const summary = el("p", "history-summary", `Ostatnie próby: ${attempts.length}, zaliczone: ${passed}.`);
  container.replaceChildren(summary, table);
}

async function loadIntro() {
  try {
    const data = await api("/api/livecoding/history");
    renderHistory(data.attempts);
    const start = $("#start");
    start.textContent = `Rozpocznij (${Math.round(data.duration_s / 60)} min)`;
    if (data.available) start.disabled = false;
    else $("#start-status").textContent = "Moduł 10 nie ma jeszcze zadań — dodaj je przez make new-lesson MODULE=10.";
  } catch (error) {
    $("#history").replaceChildren(el("p", "summary error", error.message));
  }
}

// --- próba ---

// Czas liczony od deadline'u z serwera, a nie z liczby tyknięć — przeglądarka
// spowalnia timery w kartach w tle, więc licznik oparty na setInterval by się rozjechał.
function tick() {
  if (submitted) return;
  const left = deadline - Date.now();
  const timer = $("#timer");
  timer.textContent = formatClock(Math.ceil(Math.max(0, left) / 1000));
  timer.classList.toggle("urgent", left <= 5 * 60 * 1000);
  if (left <= 0) submit(true);
}

async function start() {
  const button = $("#start");
  button.disabled = true;
  try {
    task = await api("/api/livecoding/start", { method: "POST" });
  } catch (error) {
    $("#start-status").textContent = error.message;
    button.disabled = false;
    return;
  }
  deadline = Date.parse(task.deadline);
  $("#intro").hidden = true;
  $("#session").hidden = false;
  document.body.classList.add("workspace");
  document.title = `Livecoding: ${task.title} — Nauka Pythona`;
  // W trakcie próby zamiast zakładek: nazwa zadania (wyjście ze strony przerywa próbę).
  document.querySelector("nav.tabs").hidden = true;
  $("#session-crumbs").hidden = false;
  $("#title").textContent = task.title;
  const theory = $("#theory");
  theory.innerHTML = task.theory_html; // HTML z serwera: Markdown z wyłączonym surowym HTML
  markTask(theory);
  $("#timer").hidden = false;
  tick();
  timerId = setInterval(tick, 1000);
  document.addEventListener("visibilitychange", tick);

  editor = await createEditor($("#editor"), task.starter_code);
  if (!editor) {
    clearInterval(timerId); // bez edytora nie ma czego zatwierdzać — próba zostanie „przerwana”
    $("#submit").disabled = true;
    return;
  }
  colorizeCode(theory);
  $("#submit").addEventListener("click", () => submit(false));
  if (task.has_public_tests) {
    $("#sample").hidden = false;
    $("#sample").addEventListener("click", runSample);
    bindRunShortcut(editor, runSample);
  }
  editor.focus();
}

async function runSample() {
  const button = $("#sample");
  if (submitted || !editor || button.disabled) return; // ⌘↵ w trakcie biegu nic nie robi
  const label = button.querySelector(".label");
  button.disabled = true;
  label.textContent = "Uruchamiam…";
  const results = $("#results");
  try {
    const result = await api(`/api/livecoding/${task.attempt_id}/run`, {
      method: "POST",
      body: { code: editor.getValue() },
    });
    renderResults(results, result, { onLine: (line) => revealLine(editor, line) });
    results.prepend(el("p", "note", "Testy przykładowe (jawne). Pełny zestaw, z testami ukrytymi, sprawdzi „Zatwierdź”."));
  } catch (error) {
    results.replaceChildren(el("p", "summary error", `Błąd: ${error.message}`));
  } finally {
    label.textContent = SAMPLE_LABEL;
    button.disabled = submitted;
  }
}

async function submit(timeUp) {
  if (submitted || !editor) return; // auto-submit i kliknięcie naraz → tylko jedno zatwierdzenie
  submitted = true;
  clearInterval(timerId);
  editor.updateOptions({ readOnly: true });
  $("#submit").disabled = true;
  $("#sample").disabled = true;

  const reason = timeUp ? "Czas minął." : "Zatwierdzono.";
  $("#status").textContent = `${reason} Sprawdzam wszystkie testy…`;
  try {
    const result = await api(`/api/livecoding/${task.attempt_id}/submit`, {
      method: "POST",
      body: { code: editor.getValue(), time_up: timeUp },
    });
    renderResults($("#results"), result, { onLine: (line) => revealLine(editor, line) });
    if (result.newly_completed) {
      $("#results").prepend(el("p", "congrats", "Zadanie zaliczone — także jako lekcja w module 10."));
    }
    $("#status").textContent = `${reason} Czas: ${formatClock(result.attempt.duration_s)}.`;
  } catch (error) {
    $("#results").replaceChildren(el("p", "summary error", `Błąd: ${error.message}`));
    $("#status").textContent = reason;
  }
  $("#again").hidden = false;
}

$("#start").addEventListener("click", start);
loadIntro();
