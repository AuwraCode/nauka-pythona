import pytest

from solution import Playlist, Song

HEY_JUDE = ("Hey Jude", "The Beatles", 431)
YESTERDAY = ("Yesterday", "The Beatles", 125)
IMAGINE = ("Imagine", "John Lennon", 183)
BOHEMIAN = ("Bohemian Rhapsody", "Queen", 354)


def adds(songs):
    """Tekst wywołań p.add(...) do komunikatów, np. "p.add(Song('Hey Jude', 'The Beatles', 431))"."""
    return "".join(f"; p.add(Song{args!r})" for args in songs)


def test_song_stores_attributes():
    song = Song(*HEY_JUDE)
    result = (song.title, song.artist, song.seconds)
    assert result == HEY_JUDE, f"(title, artist, seconds) powinno zwrócić {HEY_JUDE!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (HEY_JUDE, "Song('Hey Jude', 'The Beatles', 431)"),
        (("Help!", "The Beatles", 138), "Song('Help!', 'The Beatles', 138)"),
        (("Don't Stop Me Now", "Queen", 209), "Song(\"Don't Stop Me Now\", 'Queen', 209)"),  # apostrof w tytule
    ],
)
def test_song_repr(args, expected):
    result = repr(Song(*args))
    assert result == expected, f"repr(Song{args!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_list_of_songs_shows_repr():
    result = repr([Song("Help!", "The Beatles", 138)])
    expected = "[Song('Help!', 'The Beatles', 138)]"
    assert result == expected, (
        f"repr([Song('Help!', 'The Beatles', 138)]) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    ("args", "expected"),
    [
        (HEY_JUDE, "The Beatles - Hey Jude (7:11)"),
        (("Intro", "The xx", 65), "The xx - Intro (1:05)"),  # zero przed sekundami
        (("Jingle", "Radio", 9), "Radio - Jingle (0:09)"),  # mniej niż minuta
        (("Suite", "Orchestra", 600), "Orchestra - Suite (10:00)"),  # pełne minuty
        (("Minute", "Clock", 60), "Clock - Minute (1:00)"),
    ],
)
def test_song_str(args, expected):
    result = str(Song(*args))
    assert result == expected, f"str(Song{args!r}) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        (HEY_JUDE, HEY_JUDE, True),
        (HEY_JUDE, ("Hey Jude", "The Beatles", 430), False),  # inna długość
        (HEY_JUDE, ("Hey Jude", "Wilson Pickett", 431), False),  # inny wykonawca
        (HEY_JUDE, ("Hey Judy", "The Beatles", 431), False),  # inny tytuł
    ],
)
def test_song_equality(first, second, expected):
    result = Song(*first) == Song(*second)
    assert result == expected, f"Song{first!r} == Song{second!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        (HEY_JUDE, HEY_JUDE, False),
        (HEY_JUDE, YESTERDAY, True),
    ],
)
def test_song_not_equal(first, second, expected):
    result = Song(*first) != Song(*second)
    assert result == expected, f"Song{first!r} != Song{second!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("other", ["Hey Jude", None, HEY_JUDE])
def test_song_is_not_equal_to_other_types(other):
    result = Song(*HEY_JUDE) == other
    expected = False
    assert result == expected, f"Song{HEY_JUDE!r} == {other!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("first", "second", "expected"),
    [
        (YESTERDAY, HEY_JUDE, True),  # 125 s < 431 s
        (HEY_JUDE, YESTERDAY, False),
        (("Alpha", "X", 200), ("Beta", "Y", 200), True),  # równa długość — decyduje tytuł
        (("Beta", "Y", 200), ("Alpha", "X", 200), False),
        (HEY_JUDE, HEY_JUDE, False),  # ten sam utwór nie jest mniejszy od siebie
    ],
)
def test_song_less_than(first, second, expected):
    result = Song(*first) < Song(*second)
    assert result == expected, f"Song{first!r} < Song{second!r} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_greater_than_works_thanks_to_less_than():
    result = Song(*HEY_JUDE) > Song(*YESTERDAY)
    expected = True
    call = f"Song{HEY_JUDE!r} > Song{YESTERDAY!r}"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_sorted_songs_go_from_shortest():
    songs = [Song(*HEY_JUDE), Song(*YESTERDAY), Song(*IMAGINE), Song(*BOHEMIAN), Song("Alpha", "X", 183)]
    result = [song.title for song in sorted(songs)]
    expected = ["Yesterday", "Alpha", "Imagine", "Bohemian Rhapsody", "Hey Jude"]
    assert result == expected, f"tytuły z sorted(songs) powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("other", [5, "Hey Jude", None])
def test_less_than_other_type_raises_type_error(other):
    with pytest.raises(TypeError):
        Song(*HEY_JUDE) < other  # samo porównanie ma zgłosić TypeError


def test_new_playlist_is_empty():
    playlist = Playlist("Rock")
    result = (playlist.name, playlist.songs, len(playlist))
    expected = ("Rock", [], 0)
    assert result == expected, (
        f"p = Playlist('Rock'); (p.name, p.songs, len(p)) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


@pytest.mark.parametrize(
    "songs",
    [
        [HEY_JUDE],
        [HEY_JUDE, YESTERDAY, IMAGINE],
        [HEY_JUDE, HEY_JUDE],  # ten sam utwór dwa razy to dwie pozycje
    ],
)
def test_playlist_len(songs):
    playlist = Playlist("Mix")
    for args in songs:
        playlist.add(Song(*args))
    result = len(playlist)
    expected = len(songs)
    call = f"p = Playlist('Mix'){adds(songs)}; len(p)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_playlist_truthiness():
    playlist = Playlist("Mix")
    result = bool(playlist)
    expected = False
    assert result == expected, f"bool(Playlist('Mix')) powinno zwrócić {expected!r}, a zwróciło {result!r}"
    playlist.add(Song(*YESTERDAY))
    result = bool(playlist)
    expected = True
    call = f"p = Playlist('Mix'){adds([YESTERDAY])}; bool(p)"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_add_keeps_order():
    songs = [IMAGINE, HEY_JUDE, YESTERDAY]
    playlist = Playlist("Mix")
    for args in songs:
        playlist.add(Song(*args))
    result = [song.title for song in playlist.songs]
    expected = ["Imagine", "Hey Jude", "Yesterday"]
    call = f"p = Playlist('Mix'){adds(songs)}; tytuły z p.songs"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.parametrize("item", ["Hey Jude", None, HEY_JUDE])
def test_add_rejects_non_song(item):
    with pytest.raises(TypeError):
        Playlist("Mix").add(item)


def test_playlists_do_not_share_songs():
    first = Playlist("Rock")
    second = Playlist("Jazz")
    first.add(Song(*HEY_JUDE))
    result = len(second)
    call = f"a = Playlist('Rock'); b = Playlist('Jazz'); a.add(Song{HEY_JUDE!r}); len(b)"
    assert result == 0, f"{call} powinno zwrócić 0, a zwróciło {result!r}"


@pytest.mark.parametrize(
    ("songs", "expected"),
    [
        ([YESTERDAY], "Yesterday"),
        ([YESTERDAY, HEY_JUDE, IMAGINE], "Hey Jude"),
        ([IMAGINE, BOHEMIAN, YESTERDAY], "Bohemian Rhapsody"),
    ],
)
def test_longest(songs, expected):
    playlist = Playlist("Mix")
    for args in songs:
        playlist.add(Song(*args))
    result = playlist.longest().title
    call = f"p = Playlist('Mix'){adds(songs)}; p.longest().title"
    assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


def test_longest_of_empty_playlist_raises_value_error():
    with pytest.raises(ValueError):
        Playlist("Pusta").longest()
