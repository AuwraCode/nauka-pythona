"use strict";

// --- klucz API ---

function renderKeyStatus(settings) {
  const { source, hint, stored_in_app: storedInApp } = settings.api_key;
  const status = $("#key-status");
  status.dataset.state = source ? "ok" : "missing";
  if (source === "env") {
    status.textContent = `Aktywny klucz: ${hint} — ze zmiennej środowiskowej ANTHROPIC_API_KEY (np. z .envrc). Ma pierwszeństwo przed kluczem zapisanym tutaj.`;
  } else if (source === "app") {
    status.textContent = `Aktywny klucz: ${hint} — zapisany w aplikacji.`;
  } else {
    status.textContent = "Brak klucza — wklej go poniżej.";
  }
  $("#key-check").disabled = !source;
  $("#key-delete").hidden = !storedInApp;
  $("#model").textContent = settings.model;
}

function showKeyMessage(text, kind = "") {
  const message = $("#key-message");
  message.textContent = text;
  message.dataset.kind = kind;
}

async function saveKey(event) {
  event.preventDefault();
  const input = $("#key-input");
  if (!input.value.trim()) {
    showKeyMessage("Wklej klucz w pole powyżej.", "error");
    return;
  }
  try {
    const settings = await api("/api/settings/api-key", { method: "PUT", body: { key: input.value } });
    input.value = ""; // klucz nie zostaje w polu ani w historii formularza
    renderKeyStatus(settings);
    showKeyMessage("Zapisano. Możesz go od razu sprawdzić.", "ok");
  } catch (error) {
    showKeyMessage(error.message, "error");
  }
}

async function checkKey() {
  const button = $("#key-check");
  button.disabled = true;
  showKeyMessage("Sprawdzam…");
  try {
    const data = await api("/api/settings/api-key/check", { method: "POST" });
    showKeyMessage(data.message, "ok");
  } catch (error) {
    showKeyMessage(error.message, "error");
  } finally {
    button.disabled = false;
  }
}

async function deleteKey() {
  try {
    const settings = await api("/api/settings/api-key", { method: "DELETE" });
    renderKeyStatus(settings);
    showKeyMessage("Usunięto klucz zapisany w aplikacji.", "ok");
  } catch (error) {
    showKeyMessage(error.message, "error");
  }
}

// --- aktualizacje ---

function updateSummary(data) {
  const parts = [`zmiany do pobrania: ${data.behind}`];
  if (data.new_lessons) parts.push(`nowe lekcje: ${data.new_lessons}`);
  if (data.new_problems) parts.push(`nowe problemy: ${data.new_problems}`);
  return parts.join(", ");
}

async function checkUpdates() {
  const button = $("#updates-check");
  const apply = $("#updates-apply");
  const result = $("#updates-result");
  button.disabled = true;
  apply.hidden = true;
  result.dataset.kind = "";
  result.replaceChildren(el("p", "muted", "Sprawdzam GitHuba…"));
  try {
    const data = await api("/api/updates/check", { method: "POST" });
    if (!data.behind) {
      result.dataset.kind = "ok";
      result.replaceChildren(el("p", null, "Masz najnowszą wersję."));
      return;
    }
    const list = el("ul", "commit-list");
    for (const subject of data.commits) list.append(el("li", null, subject));
    result.replaceChildren(el("p", null, `Jest coś nowego — ${updateSummary(data)}.`), list);
    if (data.needs_restart) {
      result.append(el("p", "muted", "Ta aktualizacja zmienia kod aplikacji — po pobraniu trzeba będzie zrestartować serwer."));
    }
    apply.hidden = false;
  } catch (error) {
    result.dataset.kind = "error";
    result.replaceChildren(el("p", null, error.message));
  } finally {
    button.disabled = false;
  }
}

async function applyUpdates() {
  const apply = $("#updates-apply");
  const result = $("#updates-result");
  apply.disabled = true;
  apply.textContent = "Pobieram…";
  try {
    const data = await api("/api/updates/apply", { method: "POST" });
    result.dataset.kind = "ok";
    if (!data.updated) {
      result.replaceChildren(el("p", null, "Nic nowego do pobrania."));
    } else if (data.needs_restart) {
      result.replaceChildren(
        el("p", null, "Pobrano. Zrestartuj serwer: w oknie terminala z aplikacją wciśnij Ctrl+C, a potem uruchom ją ponownie (uv run main.py)."),
      );
    } else {
      const lessons = data.new_lessons ? ` Nowe lekcje: ${data.new_lessons}.` : "";
      const problems = data.new_problems ? ` Nowe problemy: ${data.new_problems}.` : "";
      result.replaceChildren(el("p", null, `Pobrano.${lessons}${problems} Zmiany są już widoczne w aplikacji.`));
    }
    apply.hidden = true;
  } catch (error) {
    result.dataset.kind = "error";
    result.replaceChildren(el("p", null, error.message));
  } finally {
    apply.disabled = false;
    apply.textContent = "Pobierz aktualizację";
  }
}

async function init() {
  $("#key-form").addEventListener("submit", saveKey);
  $("#key-check").addEventListener("click", checkKey);
  $("#key-delete").addEventListener("click", deleteKey);
  $("#updates-check").addEventListener("click", checkUpdates);
  $("#updates-apply").addEventListener("click", applyUpdates);
  try {
    renderKeyStatus(await api("/api/settings"));
  } catch (error) {
    $("#key-status").textContent = `Nie udało się wczytać ustawień: ${error.message}`;
  }
}

init();
