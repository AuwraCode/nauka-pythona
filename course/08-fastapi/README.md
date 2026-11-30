# 08 — FastAPI

Budowa API w FastAPI. Aplikacje z zadań są testowane przez `TestClient` — bez uruchamiania serwera.
Każde zadanie udostępnia fabrykę `create_app()`, więc każdy test dostaje świeżą aplikację z pustym stanem.

## Lekcje

1. `01-pierwszy-endpoint` — `FastAPI()`, `@app.get`, zwracanie JSON, 404 i 405, fabryka `create_app()` (menu kawiarni)
2. `02-parametry` — parametry ścieżki i zapytania, `Query`/`Path` z `Annotated`, `Literal` i `StrEnum`, błędy 422 (katalog książek)
3. `03-modele-pydantic` — `BaseModel`, `Field`, `@field_validator`, model żądania, `response_model` (rejestracja użytkowników)
4. `04-kody-i-bledy` — kody 201/204/404/409, `HTTPException`, walidacja przed kodem endpointu (portfel z kontami)
5. `05-zaleznosci` — `Depends`, nagłówki, zależności zależności, `dependency_overrides` w testach (tablica ogłoszeń)
6. `06-crud` — CRUD w pamięci: `POST`/`GET`/`PATCH`/`DELETE`, `exclude_unset`, konflikty 409 (książka adresowa)
7. `07-testowanie` — `TestClient`, fixture `client`, testy, które wykrywają błędy — tu Ty piszesz testy (koszyk)
