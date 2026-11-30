# Rozwiązanie wzorcowe — książka adresowa (CRUD w pamięci).

from itertools import count

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+$"  # coś@coś, bez spacji


class ContactIn(BaseModel):
    """Dane nowego kontaktu."""

    name: str = Field(min_length=1, max_length=50)
    email: str = Field(pattern=EMAIL_PATTERN)
    favorite: bool = False


class ContactUpdate(BaseModel):
    """Częściowa zmiana kontaktu — każde pole opcjonalne, z tymi samymi regułami co w ContactIn."""

    name: str | None = Field(default=None, min_length=1, max_length=50)
    email: str | None = Field(default=None, pattern=EMAIL_PATTERN)
    favorite: bool | None = None


class Contact(BaseModel):
    """Kontakt w odpowiedziach API."""

    id: int
    name: str
    email: str
    favorite: bool


def create_app() -> FastAPI:
    """Tworzy nową aplikację książki adresowej."""
    app = FastAPI()
    contacts: dict[int, dict] = {}
    ids = count(1)  # usunięte numery nie wracają

    def get_contact_or_404(contact_id: int) -> dict:
        if contact_id not in contacts:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Kontakt {contact_id} nie istnieje")
        return contacts[contact_id]

    def ensure_email_free(email: str, owner_id: int | None = None) -> None:
        """409, jeśli adres (bez względu na wielkość liter) ma już inny kontakt niż owner_id."""
        for contact in contacts.values():
            if contact["email"].lower() == email.lower() and contact["id"] != owner_id:
                raise HTTPException(
                    status_code=status.HTTP_409_CONFLICT, detail="Kontakt z tym adresem e-mail już istnieje"
                )

    @app.post("/contacts", status_code=status.HTTP_201_CREATED, response_model=Contact)
    def create_contact(data: ContactIn):
        ensure_email_free(data.email)  # najpierw sprawdzenie, dopiero potem zapis
        contact = {"id": next(ids), **data.model_dump()}
        contacts[contact["id"]] = contact
        return contact

    @app.get("/contacts", response_model=list[Contact])
    def list_contacts(favorite: bool | None = None):
        # Słownik pamięta kolejność dodawania, a id rosną — więc to kolejność według id.
        result = list(contacts.values())
        if favorite is not None:
            result = [contact for contact in result if contact["favorite"] == favorite]
        return result

    @app.get("/contacts/{contact_id}", response_model=Contact)
    def read_contact(contact_id: int):
        return get_contact_or_404(contact_id)

    @app.patch("/contacts/{contact_id}", response_model=Contact)
    def update_contact(contact_id: int, data: ContactUpdate):
        contact = get_contact_or_404(contact_id)
        changes = data.model_dump(exclude_unset=True)  # tylko pola, które klient naprawdę przysłał
        if "email" in changes:
            ensure_email_free(changes["email"], owner_id=contact_id)  # własny adres wolno zostawić
        contact.update(changes)
        return contact

    @app.delete("/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
    def delete_contact(contact_id: int) -> None:
        get_contact_or_404(contact_id)
        del contacts[contact_id]

    return app
