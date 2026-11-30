.PHONY: run test check vendor new-lesson update

# Uruchamia aplikację: http://127.0.0.1:8765
run:
	uv run main.py

# Wszystkie testy: aplikacja + walidacja treści kursu
test:
	uv run pytest

# Tylko walidacja treści: lekcje kursu i problemy (po dodaniu albo zmianie treści)
check:
	uv run pytest tests/test_course_content.py tests/test_problems_content.py

# Jednorazowo: lokalna kopia edytora Monaco, żeby działał bez internetu
vendor:
	./scripts/vendor_monaco.sh

# Szkielet nowej lekcji: make new-lesson MODULE=02 SLUG=listy TITLE="Listy"
new-lesson:
	uv run python scripts/new_lesson.py "$(MODULE)" "$(SLUG)" --title "$(TITLE)"

# Pobiera nowe lekcje z GitHuba (to samo robi przycisk w Ustawieniach)
update:
	git pull --ff-only
	uv sync
