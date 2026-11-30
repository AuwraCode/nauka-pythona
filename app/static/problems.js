"use strict";

// Lista problemów z filtrami. Filtry zostają w sessionStorage — po powrocie z problemu są takie same.

const STORAGE_KEY = "problems-filters";
const STATUSES = [
  { id: "", label: "Wszystkie" },
  { id: "todo", label: "Do zrobienia" },
  { id: "solved", label: "Rozwiązane" },
];

let data = null;
const filters = { difficulty: "", status: "", tag: "", ...JSON.parse(sessionStorage.getItem(STORAGE_KEY) || "{}") };

function moduleName(title) {
  const match = /^\d+\s*[—–-]\s*(.+)$/.exec(title);
  return match ? match[1] : title;
}

function segmented(container, options, key) {
  container.replaceChildren(
    ...options.map((option) => {
      const button = el("button", "segment", option.label);
      button.type = "button";
      button.setAttribute("aria-pressed", String(filters[key] === option.id));
      button.addEventListener("click", () => {
        filters[key] = option.id;
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(filters));
        for (const other of container.children) other.setAttribute("aria-pressed", String(other === button));
        renderList();
      });
      return button;
    }),
  );
}

function renderSummary() {
  $("#level-summary").replaceChildren(
    ...data.difficulties.map((level) => {
      const items = data.problems.filter((problem) => problem.difficulty === level.id);
      const solved = items.filter((problem) => problem.solved).length;
      const box = el("div", "level");
      const bar = el("div", `bar ${level.id}`);
      bar.setAttribute("aria-hidden", "true");
      const fill = el("span");
      fill.style.width = items.length ? `${Math.round((solved / items.length) * 100)}%` : "0";
      bar.append(fill);
      box.append(difficultyLabel(level.id, level.label), el("span", "count", `${solved} z ${items.length}`), bar);
      return box;
    }),
  );
}

function matches(problem) {
  if (filters.difficulty && problem.difficulty !== filters.difficulty) return false;
  if (filters.status === "solved" && !problem.solved) return false;
  if (filters.status === "todo" && problem.solved) return false;
  return !filters.tag || problem.tags.includes(filters.tag);
}

function renderProblem(problem) {
  const item = el("li", problem.solved ? "solved" : "");
  const mark = el("span", `mark ${problem.solved ? "done" : "todo"}`);
  mark.setAttribute("aria-hidden", "true");
  const main = el("div", "problem-main");
  const link = el("a", "problem-title", problem.title);
  link.href = problem.href;
  if (problem.solved) link.title = "Rozwiązany";
  const meta = el("div", "problem-meta");
  for (const tag of problem.tags) meta.append(el("span", "tag", tag));
  if (problem.requires && !problem.requires.completed) {
    meta.append(el("span", "requires", `Przyda się: ${moduleName(problem.requires.title)}`));
  }
  main.append(link, meta);
  item.append(mark, el("span", "problem-number", String(problem.number).padStart(2, "0")), main);
  item.append(difficultyLabel(problem.difficulty, problem.difficulty_label));
  return item;
}

function renderList() {
  const visible = data.problems.filter(matches);
  const list = $("#problem-list");
  if (!data.problems.length) {
    list.replaceChildren(el("li", "empty", "Nie ma jeszcze żadnych problemów — dodaj je w folderze problems/."));
  } else if (!visible.length) {
    list.replaceChildren(el("li", "empty", "Żaden problem nie pasuje do wybranych filtrów."));
  } else {
    list.replaceChildren(...visible.map(renderProblem));
  }
  const solved = visible.filter((problem) => problem.solved).length;
  $("#filter-count").textContent = data.problems.length
    ? `Widać ${plural(visible.length, "problem", "problemy", "problemów")}, rozwiązane: ${solved}.`
    : "";
}

async function init() {
  try {
    data = await api("/api/problems");
  } catch (error) {
    $("#problem-list").replaceChildren(el("li", "empty", `Nie udało się wczytać problemów: ${error.message}`));
    return;
  }
  if (filters.tag && !data.tags.includes(filters.tag)) filters.tag = "";
  renderSummary();
  segmented($("#filter-difficulty"), [{ id: "", label: "Wszystkie" }, ...data.difficulties], "difficulty");
  segmented($("#filter-status"), STATUSES, "status");
  const select = $("#filter-tag");
  for (const tag of data.tags) select.append(new Option(tag, tag));
  select.value = filters.tag;
  select.addEventListener("change", () => {
    filters.tag = select.value;
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(filters));
    renderList();
  });
  renderList();
}

init();
