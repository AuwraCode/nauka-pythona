"use strict";

// Menu główne: seria dni, mapa aktywności, skróty do sekcji i ostatnie zaliczenia.

const WEEKS = 26; // pół roku w mapie aktywności
const MONTHS = ["sty", "lut", "mar", "kwi", "maj", "cze", "lip", "sie", "wrz", "paź", "lis", "gru"];
const KIND_LABELS = { lesson: "Lekcja", problem: "Problem", ai: "Od AI" };

function moduleName(title) {
  const match = /^\d+\s*[—–-]\s*(.+)$/.exec(title);
  return match ? match[1] : title;
}

function parseDay(iso) {
  const [year, month, day] = iso.split("-").map(Number);
  return new Date(year, month - 1, day);
}

function addDays(date, days) {
  return new Date(date.getFullYear(), date.getMonth(), date.getDate() + days);
}

// --- seria dni ---

function renderStreak(streak) {
  const title = $("#streak-title");
  if (streak.current > 0) {
    const [number, ...words] = plural(streak.current, "dzień", "dni", "dni").split(" ");
    title.replaceChildren(el("span", "streak-number", number), ` ${words.join(" ")} nauki z rzędu`);
    $("#streak-note").textContent = streak.active_today
      ? "Dzisiejszy dzień już się liczy."
      : "Uruchom dziś testy, żeby przedłużyć serię.";
  } else {
    title.textContent = "Zacznij serię dni nauki";
    $("#streak-note").textContent = "Każdy dzień z choćby jednym uruchomieniem testów przedłuża serię.";
  }
  $("#streak-best").textContent = streak.longest > 0 ? `Najdłuższa seria: ${plural(streak.longest, "dzień", "dni", "dni")}.` : "";
}

// --- mapa aktywności: kolumna = tydzień (pn–nd), kratka = dzień ---

function activityLevel(runs) {
  if (runs === undefined) return 0;
  if (runs <= 2) return 1; // także dni sprzed licznika uruchomień (0, ale aktywne)
  if (runs <= 5) return 2;
  if (runs <= 10) return 3;
  return 4;
}

function renderHeatmap(activity, todayIso) {
  const today = parseDay(todayIso);
  const mondayOffset = (today.getDay() + 6) % 7; // 0 = poniedziałek
  const start = addDays(today, -mondayOffset - (WEEKS - 1) * 7);
  const grid = $("#heatmap");
  grid.style.setProperty("--weeks", WEEKS);
  const nodes = [];

  for (const [row, label] of [[0, "pn"], [2, "śr"], [4, "pt"]]) {
    const node = el("span", "heatmap-day", label);
    node.style.gridArea = `${row + 2} / 1`;
    nodes.push(node);
  }
  let previousMonth = null;
  for (let week = 0; week < WEEKS; week++) {
    const firstDay = addDays(start, week * 7);
    // Podpis miesiąca nad tygodniem, w którym miesiąc się zaczyna (i nad pierwszą kolumną).
    if (firstDay.getMonth() !== previousMonth && week <= WEEKS - 3) {
      const label = el("span", "heatmap-month", MONTHS[firstDay.getMonth()]);
      label.style.gridArea = `1 / ${week + 2} / 2 / span 3`;
      nodes.push(label);
    }
    previousMonth = firstDay.getMonth();
    for (let day = 0; day < 7; day++) {
      const date = addDays(start, week * 7 + day);
      if (date > today) continue;
      const iso = isoDay(date);
      const runs = activity.days[iso];
      const cell = el("span", `cell l${activityLevel(runs)}`);
      if (iso === todayIso) cell.classList.add("today");
      const when = date.toLocaleDateString("pl-PL", { day: "numeric", month: "long", year: "numeric" });
      cell.title = runs ? `${when}: ${plural(runs, "uruchomienie", "uruchomienia", "uruchomień")} testów` : runs === 0 ? `${when}: nauka` : when;
      cell.style.gridArea = `${day + 2} / ${week + 2}`;
      nodes.push(cell);
    }
  }
  grid.replaceChildren(...nodes);
  const summary = activity.active_days
    ? `${plural(activity.runs, "uruchomienie", "uruchomienia", "uruchomień")} testów w ${plural(activity.active_days, "dniu", "dniach", "dniach")}`
    : "Tu zobaczysz dni, w których uruchamiasz testy.";
  $("#activity-summary").textContent = summary;
  grid.setAttribute("aria-label", `Aktywność w ostatnich ${WEEKS} tygodniach: ${summary}`);
  // Na wąskim ekranie mapa się przewija — zaczynamy od najnowszych tygodni.
  const scroller = grid.parentElement;
  scroller.scrollLeft = scroller.scrollWidth;
}

// --- następna lekcja i kafelki sekcji ---

function renderNext(next) {
  if (!next) return;
  $("#next-title").textContent = next.title;
  $("#next-module").textContent = moduleName(next.module_title);
  $("#next-link").href = next.href;
  if (next.icon) {
    $("#next-icon").src = next.icon;
    $("#next-icon").hidden = false;
  }
  $("#next-up").hidden = false;
}

function setBar(bar, done, total) {
  bar.style.width = total ? `${Math.round((done / total) * 100)}%` : "0";
}

function renderCourse(data) {
  const { completed, total, next, modules } = data.course;
  $("#course-count").textContent = completed;
  $("#course-total").textContent = `z ${total} lekcji`;
  setBar($("#course-bar"), completed, total);
  const current = next && modules.find((module) => module.title === next.module_title);
  $("#course-detail").textContent = current
    ? `W toku: ${moduleName(current.title)} (${current.completed} z ${current.total}).`
    : total ? "Cały kurs zaliczony." : "Kurs nie ma jeszcze lekcji.";

  const list = $("#module-progress");
  list.replaceChildren(
    ...modules.map((module) => {
      const item = el("li", module.total && module.completed === module.total ? "done" : "");
      const icon = el(module.icon ? "img" : "span", "module-icon-small");
      if (module.icon) {
        icon.src = module.icon;
        icon.alt = "";
      }
      item.append(icon);
      const link = el("a", "module-link", moduleName(module.title));
      link.href = `course.html#${module.slug}`;
      const bar = el("div", "bar");
      bar.setAttribute("aria-hidden", "true");
      const fill = el("span");
      setBar(fill, module.completed, module.total);
      bar.append(fill);
      const count = el("span", "count", module.total ? `${module.completed}/${module.total}` : "wkrótce");
      item.append(link, bar, count);
      return item;
    }),
  );
}

function renderProblems(problems) {
  $("#problems-count").textContent = problems.solved;
  $("#problems-total").textContent = `z ${problems.total} rozwiązanych`;
  $("#problem-levels").replaceChildren(
    ...problems.by_difficulty.map((level) => {
      const item = el("li");
      const bar = el("div", `bar ${level.difficulty}`);
      bar.setAttribute("aria-hidden", "true");
      const fill = el("span");
      setBar(fill, level.solved, level.total);
      bar.append(fill);
      item.append(difficultyLabel(level.difficulty, level.label), bar, el("span", "count", `${level.solved}/${level.total}`));
      return item;
    }),
  );
}

function renderAi(ai) {
  $("#ai-known").textContent = ai.known_lessons
    ? `Claude zna ${plural(ai.known_lessons, "zaliczoną lekcję", "zaliczone lekcje", "zaliczonych lekcji")} i układa zadania tylko z nich.`
    : "Zalicz pierwszą lekcję, a Claude ułoży zadanie z tego, co już umiesz.";
  $("#ai-stats").textContent = ai.generated
    ? `Ułożone: ${ai.generated}, zaliczone: ${ai.completed}.`
    : "Wybierasz poziom trudności, Claude pisze treść i testy.";
}

function renderLivecoding(livecoding) {
  const [count, ...words] = plural(livecoding.attempts, "próba", "próby", "prób").split(" ");
  $("#lc-count").textContent = count;
  $("#lc-total").textContent = words.join(" ");
  $("#lc-detail").textContent = livecoding.attempts
    ? `Zaliczone: ${livecoding.passed}.` + (livecoding.best_s ? ` Najlepszy czas: ${formatClock(livecoding.best_s)}.` : "")
    : "30 minut na zadanie z modułu 10, bez podpowiedzi.";
  if (!livecoding.available) {
    const link = $("#lc-link");
    link.removeAttribute("href");
    link.classList.add("disabled");
    link.title = "Moduł 10 nie ma jeszcze zadań";
  }
}

function renderRecent(recent) {
  const list = $("#recent");
  if (!recent.length) {
    list.replaceChildren(el("li", "empty", "Tu pojawią się zaliczone lekcje, problemy i zadania od AI."));
    return;
  }
  list.replaceChildren(
    ...recent.map((entry) => {
      const item = el("li");
      const link = el("a", null, entry.title);
      link.href = entry.href;
      item.append(el("span", `kind ${entry.kind}`, KIND_LABELS[entry.kind]), link, el("time", "when", formatWhen(entry.completed_at)));
      item.querySelector("time").dateTime = entry.completed_at;
      return item;
    }),
  );
}

async function init() {
  let data;
  try {
    data = await api("/api/dashboard");
  } catch (error) {
    $("#streak-title").textContent = `Nie udało się wczytać statystyk: ${error.message}`;
    return;
  }
  renderStreak(data.streak);
  renderHeatmap(data.activity, data.today);
  renderNext(data.course.next);
  renderCourse(data);
  renderProblems(data.problems);
  renderAi(data.ai);
  renderLivecoding(data.livecoding);
  renderRecent(data.recent);
}

init();
