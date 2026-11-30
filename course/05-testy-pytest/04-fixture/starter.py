# Fixture'y — napisz testy klasy TodoList; pliki twórz wyłącznie w tmp_path.
import pytest

from target import TodoList


def test_list_without_file_starts_empty(tmp_path):
    assert TodoList(tmp_path / "todo.txt").pending() == []


# TODO: zdefiniuj własne fixture'y (@pytest.fixture), np. ścieżkę do pliku w tmp_path
# i listę z kilkoma zadaniami, a potem dopisz testy (razem co najmniej 7):
# add, complete, pending, save, wczytywanie pliku i błędy (ValueError).
