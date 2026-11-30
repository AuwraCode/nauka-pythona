"use strict";

// Zadania od AI: wybór poziomu, generowanie (z licznikiem sekund) i historia ułożonych zadań.

const LEVEL_KEY = "ai-level";

function renderKnown(known) {
  const summary = $("#known-summary");
  if (!known.lessons) {
    summary.replaceChildren(
      "Nie ma jeszcze zaliczonej żadnej lekcji. ",
      Object.assign(el("a", null, "Zacznij od pierwszej"), { href: "course.html" }),
      " — Claude ułoży zadanie z tego, co w niej było.",
    );
    return false;
  }
  summary.textContent =
    `${plural(known.lessons, "zaliczona lekcja", "zaliczone lekcje", "zaliczonych lekcji")} ` +
    `z ${plural(known.modules.length, "modułu", "modułów", "modułów")}. ` +
    "Zadanie nie wymaga niczego spoza nich.";
  $("#known-list").replaceChildren(
    ...known.modules.map((module) => {
      const group = el("div", "known-module");
      const list = el("ul");
      for (const title of module.lessons) list.append(el("li", null, title));
      group.append(el("strong", null, module.title), list);
      return group;
    }),
  );
  $("#known-details").hidden = false;
  return true;
}

function renderLevels(levels) {
  const saved = localStorage.getItem(LEVEL_KEY);
  const chosen = levels.some((level) => level.id === saved) ? saved : levels[0].id;
  $("#level-options").replaceChildren(
    ...levels.map((level) => {
      const option = el("label", `level-option ${level.id}`);
      const input = el("input");
      input.type = "radio";
      input.name = "difficulty";
      input.value = level.id;
      input.checked = level.id === chosen;
      input.addEventListener("change", () => localStorage.setItem(LEVEL_KEY, level.id));
      const text = el("span", "level-text");
      text.append(el("strong", `difficulty-name ${level.id}`, level.label), el("span", "level-summary-text", level.summary));
      option.append(input, text);
      return option;
    }),
  );
}

function renderTasks(tasks) {
  const container = $("#tasks");
  if (!tasks.length) {
    container.replaceChildren(el("p", "empty", "Tu pojawią się zadania, które ułoży Claude."));
    return;
  }
  const table = el("table", "history");
  const header = el("tr");
  for (const label of ["Zadanie", "Poziom", "Ćwiczy", "Ułożone", "Status"]) header.append(el("th", null, label));
  table.append(header);
  for (const task of tasks) {
    const row = el("tr", task.completed ? "passed" : "todo");
    const link = el("a", null, task.title);
    link.href = task.href;
    const title = el("td");
    title.append(link);
    const level = el("td");
    level.append(difficultyLabel(task.difficulty, task.difficulty_label));
    row.append(
      title,
      level,
      el("td", "topics", task.topics.join(", ")),
      el("td", null, formatWhen(task.created_at)),
      el("td", "state", task.completed ? "zaliczone" : "do zrobienia"),
    );
    table.append(row);
  }
  const done = tasks.filter((task) => task.completed).length;
  container.replaceChildren(el("p", "history-summary", `Ułożone: ${tasks.length}, zaliczone: ${done}.`), table);
}

async function generate(event) {
  event.preventDefault();
  const button = $("#generate");
  const status = $("#generate-status");
  const difficulty = new FormData($("#generate-form")).get("difficulty");
  button.disabled = true;
  status.dataset.kind = "";
  const started = Date.now();
  const tick = () => {
    const seconds = Math.round((Date.now() - started) / 1000);
    status.textContent = `Claude układa zadanie, a aplikacja sprawdza je testami… ${seconds} s`;
  };
  tick();
  const timer = setInterval(tick, 1000);
  try {
    const task = await api("/api/ai/tasks", { method: "POST", body: { difficulty } });
    clearInterval(timer);
    status.textContent = "Gotowe — otwieram zadanie…";
    location.href = task.href;
  } catch (error) {
    clearInterval(timer);
    status.dataset.kind = "error";
    status.textContent = error.message;
    button.disabled = false;
  }
}

async function init() {
  let data;
  try {
    data = await api("/api/ai");
  } catch (error) {
    $("#known-summary").textContent = `Nie udało się wczytać: ${error.message}`;
    return;
  }
  const canGenerate = renderKnown(data.known);
  renderLevels(data.levels);
  renderTasks(data.tasks);
  $("#model").textContent = data.model;
  $("#key-warning").hidden = Boolean(data.key_source);
  $("#generate").disabled = !canGenerate;
  $("#generate-form").addEventListener("submit", generate);
}

init();
