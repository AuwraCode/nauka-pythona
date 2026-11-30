## Podpowiedź 1

`contact_to_dict` to sprawdzenie `isinstance(contact, Contact)` i jeden słownik z trzema kluczami —
tagi zamień przez `sorted(contact.tags)`. W `contact_from_dict` po sprawdzeniu typu zbierz brakujące klucze
(`[key for key in ("name", "phone") if key not in data]`) i, jeśli jakieś są, zgłoś `ValueError`.
Obiekt utwórz z nazwanymi argumentami, a nie przez `Contact(**data)` — tagi weź przez
`set(data.get("tags", []))`.

## Podpowiedź 2

W `save_contacts` kolejność jest ważna: sprawdź `path`, potem zamień wszystkie kontakty na słowniki
(lista z `contact_to_dict` — tu poleci `TypeError` dla złego elementu), potem
`path.parent.mkdir(parents=True, exist_ok=True)`, a dopiero na końcu otwórz plik w trybie `"w"`
i wywołaj `json.dump(data, file, ensure_ascii=False, indent=2)`.

## Podpowiedź 3

W `load_contacts` po sprawdzeniu typu: `if not path.exists(): return []`. Potem `json.load(file)` —
błędny JSON sam zgłosi `JSONDecodeError`, czyli `ValueError`. Wynik sprawdź przez `isinstance(data, list)`,
a na koniec zamień każdy element listy przez `contact_from_dict`.
