"use strict";

// Tytuły modułów z README mają postać „01 — Podstawy”: numer to kolejność w kursie.
function splitModuleTitle(title) {
  const match = /^(\d+)\s*[—–-]\s*(.+)$/.exec(title);
  return match ? { number: match[1], name: match[2] } : { number: "", name: title };
}

// Ikona modułu (icon.svg z jego folderu) — ozdobnik obok nazwy, więc pusty alt.
function moduleIcon(module, className) {
  const img = el("img", className);
  img.src = module.icon;
  img.alt = "";
  return img;
}

function lessonHref(id) {
  return `lesson.html?id=${encodeURIComponent(id)}`;
}

function renderHero(data, next, nextModule) {
  const { completed, total } = data.stats;
  $("#progress-title").textContent =
    total > 0 && completed === total ? `Zaliczono wszystkie ${total} lekcji` : `Zaliczono ${completed} z ${total} lekcji`;

  // Kratka = lekcja, grupy = moduły (pomijamy moduły bez lekcji).
  const strip = $("#course-strip");
  strip.replaceChildren(
    ...data.modules
      .filter((module) => module.lessons.length)
      .map((module) => {
        const group = el("div", "group");
        for (const lesson of module.lessons) {
          const state = lesson.completed ? "done" : lesson === next ? "next" : "todo";
          const cell = el("span", `cell ${state}`);
          cell.title = lesson.title;
          group.append(cell);
        }
        return group;
      }),
  );

  if (next) {
    $("#next-title").textContent = next.title;
    $("#next-module").textContent = splitModuleTitle(nextModule.title).name;
    $("#next-link").href = lessonHref(next.id);
    if (nextModule.icon) {
      $("#next-icon").src = nextModule.icon;
      $("#next-icon").hidden = false;
    }
    $("#next-up").hidden = false;
  } else if (total > 0) {
    $("#course-note").textContent = "Cały kurs zaliczony. Nowe lekcje dodasz przez make new-lesson.";
  }
}

function renderModule(module, next) {
  const { number, name } = splitModuleTitle(module.title);
  const done = module.lessons.filter((lesson) => lesson.completed).length;
  const article = el("article", "module");
  article.id = module.slug; // kotwica: course.html#podstawy (okruszek w lekcji)
  if (!module.lessons.length) article.classList.add("planned");
  if (done > 0 || module.lessons.includes(next)) article.classList.add("has-progress");

  const body = el("div", "module-body");
  const head = el("header", "module-head");
  if (module.icon) head.append(moduleIcon(module, "module-icon"));
  head.append(
    el("h2", null, name),
    el("span", "module-count", module.lessons.length ? `${done} z ${module.lessons.length}` : "W przygotowaniu"),
  );
  body.append(head);

  if (module.lessons.length) {
    const list = el("ol", "lessons");
    for (const lesson of module.lessons) {
      const state = lesson.completed ? "done" : lesson === next ? "next" : "todo";
      const item = el("li", state);
      const mark = el("span", `mark ${state}`);
      mark.setAttribute("aria-hidden", "true");
      const link = el("a", null, lesson.title);
      link.href = lessonHref(lesson.id);
      if (state === "done") link.title = "Zaliczona";
      if (state === "next") link.title = "Następna do zrobienia";
      item.append(mark, link);
      list.append(item);
    }
    body.append(list);
  }

  article.append(el("div", "module-number", number), body);
  return article;
}

async function init() {
  let data;
  try {
    data = await api("/api/course");
  } catch (error) {
    $("#progress-title").textContent = `Nie udało się wczytać kursu: ${error.message}`;
    return;
  }

  // Następna lekcja = pierwsza niezaliczona w kolejności kursu.
  let next = null;
  let nextModule = null;
  for (const module of data.modules) {
    next = module.lessons.find((lesson) => !lesson.completed) || null;
    if (next) {
      nextModule = module;
      break;
    }
  }

  renderHero(data, next, nextModule);
  $("#modules").replaceChildren(...data.modules.map((module) => renderModule(module, next)));
  // Kotwica z adresu (np. z okruszka w lekcji) — moduły powstają dopiero teraz.
  if (location.hash) document.getElementById(decodeURIComponent(location.hash.slice(1)))?.scrollIntoView();
}

init();
