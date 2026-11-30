# Playlista — uzupełnij metody oznaczone TODO.


class Song:
    """Utwór: tytuł, wykonawca i długość w sekundach."""

    def __init__(self, title, artist, seconds):
        """Tworzy utwór: Song("Hey Jude", "The Beatles", 431)."""
        # TODO: zapisz atrybuty title, artist i seconds
        pass

    def __repr__(self):
        """repr(Song("Hey Jude", "The Beatles", 431)) -> "Song('Hey Jude', 'The Beatles', 431)"."""
        # TODO
        pass

    def __str__(self):
        """str(Song("Hey Jude", "The Beatles", 431)) -> "The Beatles - Hey Jude (7:11)"."""
        # TODO
        pass

    def __eq__(self, other):
        """Równe, gdy zgadzają się tytuł, wykonawca i długość; NotImplemented dla nie-Song."""
        # TODO
        pass

    def __lt__(self, other):
        """Krótszy utwór jest mniejszy, remis rozstrzyga tytuł; NotImplemented dla nie-Song."""
        # TODO
        pass


class Playlist:
    """Playlista: nazwa i lista utworów."""

    def __init__(self, name):
        """Tworzy pustą playlistę: Playlist("Rock")."""
        # TODO: zapisz name i nową, pustą listę songs
        pass

    def add(self, song):
        """Dopisuje utwór na koniec playlisty. TypeError, gdy song nie jest Song."""
        # TODO
        pass

    def __len__(self):
        """Liczba utworów: len(Playlist("Rock")) -> 0."""
        # TODO
        pass

    def longest(self):
        """Zwraca najdłuższy utwór. ValueError dla pustej playlisty."""
        # TODO
        pass
