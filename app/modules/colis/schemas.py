from datetime import datetime

from pydantic import BaseModel, Field

from app.modules.clients.schemas import ClientExpediteurResponse, DestinataireResponse
from app.modules.colis.models import PrioriteColis, StatutColis
from app.modules.livreurs.schemas import LivreurResponse
from app.modules.zones.schemas import ZoneResponse


class HistoriqueLivraisonResponse(BaseModel):
    id: int
    id_colis: int
    statut: StatutColis
    date_changement: datetime
    commentaire: str | None = None


class ColisCreate(BaseModel):
    description: str = Field(..., min_length=3, max_length=1000, examples=["Ordinateur portable 15 pouces"])
    poids: float = Field(..., gt=0, le=1000, examples=[2.5])
    priorite: PrioriteColis = Field(default=PrioriteColis.NORMALE)
    ville_destination: str = Field(..., min_length=2, max_length=100, examples=["Rabat"])
    id_client_expediteur: int = Field(..., ge=1, examples=[1])
    id_destinataire: int = Field(..., ge=1, examples=[1])
    id_zone: int = Field(..., ge=1, examples=[1])
    commentaire: str | None = Field(default=None, max_length=500, examples=["Fragile - manipuler avec soin"])


class ColisUpdate(BaseModel):
    description: str | None = Field(default=None, min_length=3, max_length=1000)
    poids: float | None = Field(default=None, gt=0, le=1000)
    priorite: PrioriteColis | None = None
    ville_destination: str | None = Field(default=None, min_length=2, max_length=100)
    id_zone: int | None = Field(default=None, ge=1)


class ColisAssignLivreur(BaseModel):
    id_livreur: int = Field(..., ge=1, examples=[1])


class ColisUpdateStatut(BaseModel):
    statut: StatutColis = Field(..., examples=[StatutColis.COLLECTE])
    commentaire: str | None = Field(default=None, max_length=500, examples=["Colis récupéré chez l'expéditeur"])


class ColisResponse(BaseModel):
    id: int
    description: str
    poids: float
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    date_creation: datetime
    id_client_expediteur: int
    id_destinataire: int
    id_zone: int
    id_livreur: int | None = None
    client_expediteur: ClientExpediteurResponse | None = None
    destinataire: DestinataireResponse | None = None
    zone: ZoneResponse | None = None
    livreur: LivreurResponse | None = None


class ColisDetailResponse(ColisResponse):
    historiques: list[HistoriqueLivraisonResponse] = []


class ColisSuiviDestinataireResponse(BaseModel):
    id: int
    description: str
    statut: StatutColis
    priorite: PrioriteColis
    ville_destination: str
    date_creation: datetime
    zone: ZoneResponse | None = None
    historiques: list[HistoriqueLivraisonResponse] = []