import pytest

from solution import RateLimiter

# Testy z @pytest.mark.public to jawne przykłady z treści zadania — w Livecodingu można je
# uruchamiać w trakcie. Pozostałe (ukryte) sprawdza dopiero zatwierdzenie.


def check_steps(limiter, steps):
    """Wykonuje kolejne wywołania (metoda, klient, chwila, oczekiwany wynik) na jednym limiterze."""
    for number, (method, client_id, now, expected) in enumerate(steps, start=1):
        result = getattr(limiter, method)(client_id, now)
        call = f"{method}({client_id!r}, {now!r}) (krok {number})"
        assert result == expected, f"{call} powinno zwrócić {expected!r}, a zwróciło {result!r}"


@pytest.mark.public
def test_example_allow():
    check_steps(
        RateLimiter(limit=2, window=10),
        [
            ("allow", "anna", 0, True),
            ("allow", "anna", 3, True),
            ("allow", "anna", 5, False),
            ("allow", "bartek", 5, True),
            ("allow", "anna", 10, True),
            ("allow", "anna", 12, False),
        ],
    )


@pytest.mark.public
def test_example_remaining():
    check_steps(
        RateLimiter(limit=2, window=10),
        [
            ("allow", "anna", 0, True),
            ("allow", "anna", 3, True),
            ("allow", "anna", 5, False),
            ("allow", "bartek", 5, True),
            ("remaining", "anna", 9, 0),
            ("allow", "anna", 10, True),
            ("allow", "anna", 12, False),
            ("remaining", "anna", 13, 1),
        ],
    )


def test_request_stops_counting_exactly_after_window():
    check_steps(
        RateLimiter(limit=1, window=5),
        [("allow", "a", 0, True), ("allow", "a", 4.5, False), ("allow", "a", 5, True)],
    )


def test_rejected_requests_do_not_use_the_limit():
    # Gdyby odrzucone żądanie z chwili 5 się liczyło, w chwili 10 klient dalej byłby zablokowany.
    check_steps(
        RateLimiter(limit=1, window=10),
        [("allow", "a", 0, True), ("allow", "a", 5, False), ("allow", "a", 10, True)],
    )


def test_window_slides_instead_of_resetting():
    # Stałe okna [0, 10), [10, 20) przepuściłyby żądanie w chwili 11 — okno przesuwne nie.
    check_steps(
        RateLimiter(limit=2, window=10),
        [
            ("allow", "a", 8, True),
            ("allow", "a", 9, True),
            ("allow", "a", 11, False),
            ("allow", "a", 18, True),
            ("allow", "a", 19, True),
            ("allow", "a", 20, False),
        ],
    )


def test_fractional_times():
    check_steps(
        RateLimiter(limit=2, window=1.5),
        [
            ("allow", "a", 0.5, True),
            ("allow", "a", 1.0, True),
            ("allow", "a", 1.75, False),
            ("allow", "a", 2.0, True),  # 2.0 - 0.5 == 1.5: żądanie z 0.5 już się nie liczy
            ("allow", "a", 2.25, False),
            ("allow", "a", 2.5, True),
        ],
    )


def test_remaining_does_not_record_requests():
    check_steps(
        RateLimiter(limit=2, window=10),
        [
            ("remaining", "a", 0, 2),  # nowy klient ma cały limit
            ("remaining", "a", 0, 2),  # pytanie nie zużywa limitu
            ("allow", "a", 0, True),
            ("remaining", "a", 0, 1),
            ("allow", "a", 1, True),
            ("remaining", "a", 1, 0),
            ("allow", "a", 2, False),
            ("remaining", "a", 2, 0),
            ("remaining", "a", 10, 1),
            ("remaining", "a", 11, 2),
        ],
    )


def test_same_moment_is_allowed():
    check_steps(
        RateLimiter(limit=2, window=10),
        [("allow", "a", 10, True), ("allow", "a", 10, True), ("allow", "a", 10, False)],
    )


def test_clients_have_separate_limits():
    check_steps(
        RateLimiter(limit=1, window=10),
        [
            ("allow", "a", 0, True),
            ("allow", "b", 0, True),
            ("allow", "a", 1, False),
            ("allow", "b", 1, False),
            ("allow", "c", 1, True),
        ],
    )


def test_one_request_per_second_for_a_long_time():
    limiter = RateLimiter(limit=10, window=100)
    result = [now for now in range(1000) if limiter.allow("x", now)]
    expected = [start + offset for start in range(0, 1000, 100) for offset in range(10)]
    assert result == expected, (
        f"chwile przyjętych żądań dla allow('x', now), now = 0..999, przy limit=10, window=100 "
        f"powinno zwrócić {expected!r}, a zwróciło {result!r}"
    )


def test_many_clients():
    limiter = RateLimiter(limit=2, window=60)
    for now in range(3):
        expected = now < 2  # trzecie żądanie każdego klienta przekracza limit
        for number in range(100):
            client_id = f"client-{number}"
            result = limiter.allow(client_id, now)
            assert result == expected, (
                f"allow({client_id!r}, {now!r}) przy 100 klientach powinno zwrócić {expected!r}, a zwróciło {result!r}"
            )


def test_time_cannot_go_back_for_allow():
    limiter = RateLimiter(limit=2, window=10)
    limiter.allow("a", 10)
    with pytest.raises(ValueError):
        limiter.allow("b", 5)  # inny klient, ale czas jest wspólny


def test_time_cannot_go_back_for_remaining():
    limiter = RateLimiter(limit=2, window=10)
    limiter.allow("a", 10)
    with pytest.raises(ValueError):
        limiter.remaining("a", 3)


@pytest.mark.parametrize(("limit", "window"), [(0, 10), (-1, 10), (2, 0), (2, -5)])
def test_rejects_non_positive_settings(limit, window):
    with pytest.raises(ValueError):
        RateLimiter(limit, window)


@pytest.mark.parametrize(("limit", "window"), [("3", 10), (2.5, 10), (None, 10), (2, "10"), (2, None)])
def test_rejects_wrong_types(limit, window):
    with pytest.raises(TypeError):
        RateLimiter(limit, window)
