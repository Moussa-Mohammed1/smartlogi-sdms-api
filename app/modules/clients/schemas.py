from pydantic import BaseModel, EmailStr, Field


class PersonneBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100, examples=["Benali"])
    prenom: str = Field(..., min_length=2, max_length=100, examples=["Karim"])
    email: EmailStr = Field(..., examples=["karim.benali@example.com"])
    telephone: str = Field(..., min_length=6, max_length=30, examples=["+212661234567"])
    adresse: str = Field(..., min_length=5, max_length=255, examples=["12 Rue Mohammed V, Casablanca"])


class ClientExpediteurCreate(PersonneBase):
    pass


class ClientExpediteurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, min_length=6, max_length=30)
    adresse: str | None = Field(default=None, min_length=5, max_length=255)


class ClientExpediteurResponse(PersonneBase):
    id: int


class DestinataireCreate(PersonneBase):
    pass


class DestinataireUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    email: EmailStr | None = None
    telephone: str | None = Field(default=None, min_length=6, max_length=30)
    adresse: str | None = Field(default=None, min_length=5, max_length=255)


class DestinataireResponse(PersonneBase):
    id: int