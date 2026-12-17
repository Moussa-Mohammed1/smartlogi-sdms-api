from pydantic import BaseModel, Field


class ZoneBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100, examples=["Casablanca Centre"])
    code_postal: str = Field(..., min_length=2, max_length=20, examples=["20000"])


class ZoneCreate(ZoneBase):
    pass


class ZoneUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    code_postal: str | None = Field(default=None, min_length=2, max_length=20)


class ZoneResponse(ZoneBase):
    id: int