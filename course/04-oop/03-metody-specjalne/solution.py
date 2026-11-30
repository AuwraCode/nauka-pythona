# Rozwiązanie wzorcowe — playlista.


class Song:
    """Utwór: tytuł, wykonawca i długość w sekundach."""

    def __init__(self, title, artist, seconds):
        self.title = title
        self.artist = artist
        self.seconds = seconds

    def __repr__(self):
        # !r dodaje cudzysłowy do napisów (i sam dobiera ich rodzaj, gdy w tytule jest apostrof).
        return f"Song({self.title!r}, {self.artist!r}, {self.seconds!r})"

    def __str__(self):
        minutes = self.seconds // 60
        rest = self.seconds % 60
        return f"{self.artist} - {self.title} ({minutes}:{rest:02})"

    def __eq__(self, other):
        if not isinstance(other, Song):
            return NotImplemented  # Python spróbuje drugiej strony, a w końcu da False
        return (self.title, self.artist, self.seconds) == (other.title, other.artist, other.seconds)

    def __lt__(self, other):
        if not isinstance(other, Song):
            return NotImplemented  # dla < skończy się to TypeError
        # Krotki porównują się element po elemencie: najpierw długość, przy remisie tytuł.
        return (self.seconds, self.title) < (other.seconds, other.title)


class Playlist:
    """Playlista: nazwa i lista utworów."""

    def __init__(self, name):
        self.name = name
        self.songs = []  # osobna lista dla każdej playlisty

    def add(self, song):
        if not isinstance(song, Song):
            raise TypeError(f"do playlisty można dodać tylko Song, a nie {type(song).__name__}")
        self.songs.append(song)

    def __len__(self):
        return len(self.songs)  # dzięki temu pusta playlista jest „fałszywa”

    def longest(self):
        if not self.songs:
            raise ValueError("playlista jest pusta")
        return max(self.songs)  # max porównuje utwory przez __lt__
