# Rozwiązanie wzorcowe — testy TodoList z fixture'ami i tmp_path.
import pytest

from target import TodoList


@pytest.fixture
def todo_path(tmp_path):
    # każdy test dostaje własny, pusty katalog — pliki nie mieszają się między testami
    return tmp_path / "todo.txt"


@pytest.fixture
def todo(todo_path):
    # gotowa lista z trzema zadaniami — wspólny punkt wyjścia wielu testów
    todo = TodoList(todo_path)
    todo.add("Kupić mleko")
    todo.add("Wynieść śmieci")
    todo.add("Zadzwonić do mamy")
    return todo


def test_list_without_file_starts_empty(todo_path):
    assert TodoList(todo_path).pending() == []


def test_added_tasks_are_pending_in_order(todo):
    assert todo.pending() == ["Kupić mleko", "Wynieść śmieci", "Zadzwonić do mamy"]


def test_title_is_stripped(todo_path):
    todo = TodoList(todo_path)
    todo.add("  Podlać kwiatki  ")
    assert todo.pending() == ["Podlać kwiatki"]


def test_completed_task_is_not_pending(todo):
    todo.complete("Wynieść śmieci")
    assert todo.pending() == ["Kupić mleko", "Zadzwonić do mamy"]


def test_save_writes_documented_format(todo, todo_path):
    todo.complete("Kupić mleko")
    todo.save()
    content = todo_path.read_text(encoding="utf-8")
    assert content == "[x] Kupić mleko\n[ ] Wynieść śmieci\n[ ] Zadzwonić do mamy\n"


def test_saved_list_can_be_loaded_again(todo, todo_path):
    todo.complete("Kupić mleko")
    todo.save()
    assert TodoList(todo_path).pending() == ["Wynieść śmieci", "Zadzwonić do mamy"]


def test_loads_file_written_by_hand(todo_path):
    # plik w formacie z opisu — tak, jakby zapisał go inny program
    todo_path.write_text("[x] Zrobione\n\n[ ] Do zrobienia\n", encoding="utf-8")
    assert TodoList(todo_path).pending() == ["Do zrobienia"]


def test_lists_do_not_share_tasks(tmp_path):
    first = TodoList(tmp_path / "first.txt")
    first.add("Tylko w pierwszej")
    second = TodoList(tmp_path / "second.txt")
    assert second.pending() == []


@pytest.mark.parametrize("title", ["", "   "])
def test_empty_title_is_rejected(todo, title):
    with pytest.raises(ValueError):
        todo.add(title)


def test_duplicate_title_is_rejected(todo):
    with pytest.raises(ValueError):
        todo.add("Kupić mleko")


def test_completing_unknown_task_is_rejected(todo):
    with pytest.raises(ValueError):
        todo.complete("Nie ma takiego zadania")
