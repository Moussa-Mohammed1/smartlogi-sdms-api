from pydantic import BaseModel, Field

from app.modules.zones.schemas import ZoneResponse


class LivreurBase(BaseModel):
    nom: str = Field(..., min_length=2, max_length=100, examples=["El Amrani"])
    prenom: str = Field(..., min_length=2, max_length=100, examples=["Youssef"])
    telephone: str = Field(..., min_length=6, max_length=30, examples=["+212612345678"])
    vehicule: str = Field(..., min_length=2, max_length=100, examples=["Moto Honda 125cc"])
    id_zone: int = Field(..., ge=1, examples=[1])


class LivreurCreate(LivreurBase):
    pass


class LivreurUpdate(BaseModel):
    nom: str | None = Field(default=None, min_length=2, max_length=100)
    prenom: str | None = Field(default=None, min_length=2, max_length=100)
    telephone: str | None = Field(default=None, min_length=6, max_length=30)
    vehicule: str | None = Field(default=None, min_length=2, max_length=100)
    id_zone: int | None = Field(default=None, ge=1)


class LivreurResponse(LivreurBase):
    id: int
    zone: ZoneResponse | None = None