import json

import pytest

from solution import Contact, contact_from_dict, contact_to_dict, load_contacts, save_contacts

LUKASZ = Contact("Łukasz Żak", "+48 600 100 200", {"vip", "praca", "żeglarstwo"})
ANNA = Contact("Anna Nowak", "512 345 678")

# Tak ma wyglądać plik po save_contacts(path, [LUKASZ, ANNA]) — wynik json.dump z indent=2.
EXPECTED_FILE = """[
  {
    "name": "Łukasz Żak",
    "phone": "+48 600 100 200",
    "tags": [
      "praca",
      "vip",
      "żeglarstwo"
    ]
  },
  {
    "name": "Anna Nowak",
    "phone": "512 345 678",
    "tags": []
  }
]"""


def write(path, text):
    path.write_text(text, encoding="utf-8")
    return path


def read_created(path, call):
    """Czyta plik zapisany przez funkcję — najpierw sprawdza, czy w ogóle powstał."""
    created = path.exists()
    assert created == True, f"exists() po {call} powinno zwrócić True, a zwróciło {created!r}"
    return path.read_text(encoding="utf-8")


# --- contact_to_dict --------------------------------------------------------


@pytest.mark.parametrize(
    ("contact", "expected"),
    [
        (LUKASZ, {"name": "Łukasz Żak", "phone": "+48 600 100 200", "tags": ["praca", "vip", "żeglarstwo"]}),
        (ANNA, {"name": "Anna Nowak", "phone": "512 345 678", "tags": []}),  # bez tagów -> pusta lista
        (Contact("Jan", "1", {"b", "a"}), {"name": "Jan", "phone": "1", "tags": ["a", "b"]}),  # zawsze posortowane
    ],
)
def test_contact_to_dict(contact, expected):
    result = contact_to_dict(contact)
    assert result == expected, f"contact_to_dict({contact!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_contact_to_dict_is_json_serializable():
    result = json.loads(json.dumps(contact_to_dict(LUKASZ), ensure_ascii=False))
    expected = {"name": "Łukasz Żak", "phone": "+48 600 100 200", "tags": ["praca", "vip", "żeglarstwo"]}
    assert result == expected, f"json.loads(json.dumps(contact_to_dict(...))) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("value", [{"name": "Anna", "phone": "512"}, None, "Anna Nowak"])
def test_contact_to_dict_rejects_non_contact(value):
    with pytest.raises(TypeError):
        contact_to_dict(value)


# --- contact_from_dict ------------------------------------------------------


@pytest.mark.parametrize(
    ("data", "expected"),
    [
        ({"name": "Łukasz Żak", "phone": "+48 600 100 200", "tags": ["vip", "praca", "żeglarstwo"]}, LUKASZ),
        ({"name": "Anna Nowak", "phone": "512 345 678"}, ANNA),  # brak "tags" -> pusty zbiór
        ({"name": "Anna Nowak", "phone": "512 345 678", "tags": []}, ANNA),
        ({"name": "Jan", "phone": "1", "tags": ["a", "a", "b"]}, Contact("Jan", "1", {"a", "b"})),  # duplikaty znikają
        ({"name": "Jan", "phone": "1", "email": "jan@example.com"}, Contact("Jan", "1")),  # nieznany klucz pomijamy
    ],
    ids=["full", "no-tags", "empty-tags", "duplicate-tags", "extra-key"],
)
def test_contact_from_dict(data, expected):
    result = contact_from_dict(data)
    assert result == expected, f"contact_from_dict({data!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("data", [{"name": "Anna"}, {"phone": "512 345 678"}, {}])
def test_contact_from_dict_rejects_missing_keys(data):
    with pytest.raises(ValueError):
        contact_from_dict(data)


@pytest.mark.parametrize("data", [None, "Anna Nowak", ["Anna Nowak", "512 345 678"]])
def test_contact_from_dict_rejects_non_dict(data):
    with pytest.raises(TypeError):
        contact_from_dict(data)


# --- save_contacts ----------------------------------------------------------


def test_save_contacts_writes_readable_json(tmp_path):
    path = tmp_path / "kontakty.json"
    count = save_contacts(path, [LUKASZ, ANNA])
    assert count == 2, f"save_contacts('kontakty.json', [LUKASZ, ANNA]) powinno zwrócić 2, a zwróciło {count!r}"
    result = read_created(path, "save_contacts('kontakty.json', [LUKASZ, ANNA])").rstrip("\n")
    assert result == EXPECTED_FILE, (
        f"read_text() po save_contacts('kontakty.json', [LUKASZ, ANNA]) powinno zwrócić {EXPECTED_FILE!r}, a zwróciło {result!r}"
    )


def test_save_contacts_creates_missing_folders(tmp_path):
    path = tmp_path / "dane" / "2026" / "kontakty.json"
    save_contacts(path, [ANNA])
    expected = [{"name": "Anna Nowak", "phone": "512 345 678", "tags": []}]
    result = json.loads(read_created(path, "save_contacts('dane/2026/kontakty.json', [ANNA])"))
    assert result == expected, f"json.loads(...) po save_contacts('dane/2026/kontakty.json', [ANNA]) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_save_contacts_empty_list(tmp_path):
    path = tmp_path / "kontakty.json"
    count = save_contacts(path, [])
    assert count == 0, f"save_contacts('kontakty.json', []) powinno zwrócić 0, a zwróciło {count!r}"
    expected = "[]"
    result = read_created(path, "save_contacts('kontakty.json', [])").rstrip("\n")
    assert result == expected, f"read_text() po save_contacts('kontakty.json', []) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_save_contacts_overwrites_file(tmp_path):
    path = write(tmp_path / "kontakty.json", '[{"name": "Stary", "phone": "0"}]')
    save_contacts(path, [ANNA])
    expected = [ANNA]
    result = load_contacts(path)
    assert result == expected, f"load_contacts() po save_contacts(..., [ANNA]) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_save_contacts_keeps_file_when_data_is_wrong(tmp_path):
    original = '[{"name": "Anna Nowak", "phone": "512 345 678", "tags": []}]'
    path = write(tmp_path / "kontakty.json", original)
    with pytest.raises(TypeError):
        save_contacts(path, [ANNA, {"name": "Jan", "phone": "1"}])  # słownik zamiast Contact
    result = path.read_text(encoding="utf-8")
    assert result == original, f"read_text() po nieudanym save_contacts powinno zwrócić {original!r} (plik bez zmian), a zwróciło {result!r}"


@pytest.mark.parametrize("path", ["kontakty.json", None])
def test_save_contacts_rejects_non_path(tmp_path, monkeypatch, path):
    monkeypatch.chdir(tmp_path)  # gdyby funkcja jednak coś zapisała, trafi to do katalogu tymczasowego
    with pytest.raises(TypeError):
        save_contacts(path, [ANNA])


# --- load_contacts ----------------------------------------------------------


def test_save_then_load_round_trip(tmp_path):
    path = tmp_path / "kontakty.json"
    save_contacts(path, [LUKASZ, ANNA])
    expected = [LUKASZ, ANNA]
    result = load_contacts(path)
    assert result == expected, f"load_contacts() po save_contacts(..., [LUKASZ, ANNA]) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_load_contacts_from_file(tmp_path):
    path = write(tmp_path / "kontakty.json", EXPECTED_FILE)
    expected = [LUKASZ, ANNA]
    result = load_contacts(path)
    assert result == expected, f"load_contacts('kontakty.json') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_load_contacts_missing_file(tmp_path):
    expected = []
    result = load_contacts(tmp_path / "nie-ma-mnie.json")
    assert result == expected, f"load_contacts('nie-ma-mnie.json') powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_load_contacts_empty_list(tmp_path):
    path = write(tmp_path / "kontakty.json", "[]")
    expected = []
    result = load_contacts(path)
    assert result == expected, f"load_contacts('kontakty.json') dla treści '[]' powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    "text",
    [
        '[{"name": "Anna", "phone": "512",}]',  # przecinek przed nawiasem
        "[{'name': 'Anna', 'phone': '512'}]",  # apostrofy zamiast cudzysłowów
        "",  # pusty plik to też niepoprawny JSON
        '{"name": "Anna", "phone": "512"}',  # poprawny JSON, ale obiekt zamiast listy
        '"Anna"',
        '[{"name": "Anna"}]',  # kontakt bez telefonu
    ],
    ids=["trailing-comma", "single-quotes", "empty-file", "object-not-list", "string-not-list", "missing-phone"],
)
def test_load_contacts_rejects_invalid_content(tmp_path, text):
    path = write(tmp_path / "kontakty.json", text)
    with pytest.raises(ValueError):
        load_contacts(path)


def test_load_contacts_rejects_non_dict_items(tmp_path):
    path = write(tmp_path / "kontakty.json", '["Anna Nowak"]')
    with pytest.raises(TypeError):
        load_contacts(path)


@pytest.mark.parametrize("path", ["kontakty.json", None])
def test_load_contacts_rejects_non_path(path):
    with pytest.raises(TypeError):
        load_contacts(path)
