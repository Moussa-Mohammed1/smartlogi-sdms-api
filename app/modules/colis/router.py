from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import PaginatedResponse
from app.modules.clients.repository import ClientExpediteurRepository, DestinataireRepository
from app.modules.colis.models import PrioriteColis, StatutColis
from app.modules.colis.repository import ColisRepository
from app.modules.colis.schemas import (
    ColisAssignLivreur,
    ColisCreate,
    ColisDetailResponse,
    ColisResponse,
    ColisSuiviDestinataireResponse,
    ColisUpdate,
    ColisUpdateStatut,
    HistoriqueLivraisonResponse,
)
from app.modules.colis.service import ColisService
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository

router = APIRouter(prefix="/colis", tags=["Colis & Suivi"])


def get_colis_service(db: Session = Depends(get_db)) -> ColisService:
    return ColisService(
        repository=ColisRepository(db),
        client_repository=ClientExpediteurRepository(db),
        destinataire_repository=DestinataireRepository(db),
        zone_repository=ZoneRepository(db),
        livreur_repository=LivreurRepository(db),
    )


@router.post(
    "",
    response_model=ColisDetailResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une demande de livraison (Client expéditeur)",
)
def create_colis(
    payload: ColisCreate,
    service: ColisService = Depends(get_colis_service),
) -> ColisDetailResponse:
    return service.create_colis(payload)


@router.get(
    "",
    response_model=PaginatedResponse[ColisResponse],
    summary="Lister, filtrer, rechercher et paginer les colis (Gestionnaire)",
)
def list_colis(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(
        default="date_creation",
        description="id, date_creation, poids, statut, priorite, ville_destination",
    ),
    sort_order: str = Query(default="desc", description="asc ou desc"),
    statut: StatutColis | None = Query(default=None),
    priorite: PrioriteColis | None = Query(default=None),
    id_zone: int | None = Query(default=None, ge=1),
    ville_destination: str | None = Query(default=None),
    id_livreur: int | None = Query(default=None, ge=1),
    id_client_expediteur: int | None = Query(default=None, ge=1),
    id_destinataire: int | None = Query(default=None, ge=1),
    search: str | None = Query(
        default=None,
        description="Mot-clé (description, ville, nom/téléphone client, destinataire ou livreur)",
    ),
    service: ColisService = Depends(get_colis_service),
) -> PaginatedResponse[ColisResponse]:
    return service.list_colis(
        page=page,
        size=size,
        sort_by=sort_by,
        sort_order=sort_order,
        statut=statut,
        priorite=priorite,
        id_zone=id_zone,
        ville_destination=ville_destination,
        id_livreur=id_livreur,
        id_client_expediteur=id_client_expediteur,
        id_destinataire=id_destinataire,
        search=search,
    )


@router.get(
    "/livreur/{livreur_id}",
    response_model=PaginatedResponse[ColisResponse],
    summary="Consulter les colis assignés à un livreur",
)
def list_colis_livreur(
    livreur_id: int,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    statut: StatutColis | None = Query(default=None),
    priorite: PrioriteColis | None = Query(default=None),
    service: ColisService = Depends(get_colis_service),
) -> PaginatedResponse[ColisResponse]:
    return service.list_colis_by_livreur(
        livreur_id,
        page=page,
        size=size,
        statut=statut,
        priorite=priorite,
    )


@router.get(
    "/expediteur/{client_id}",
    response_model=PaginatedResponse[ColisResponse],
    summary="Consulter les colis d'un client expéditeur",
)
def list_colis_expediteur(
    client_id: int,
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    statut: StatutColis | None = Query(default=None),
    service: ColisService = Depends(get_colis_service),
) -> PaginatedResponse[ColisResponse]:
    return service.list_colis_by_client_expediteur(
        client_id,
        page=page,
        size=size,
        statut=statut,
    )


@router.get(
    "/{colis_id}/suivi",
    response_model=ColisSuiviDestinataireResponse,
    summary="Suivre le statut d'un colis (Destinataire)",
)
def suivre_colis_destinataire(
    colis_id: int,
    id_destinataire: int | None = Query(
        default=None,
        ge=1,
        description="Optionnel : vérifier que le colis appartient bien à ce destinataire",
    ),
    service: ColisService = Depends(get_colis_service),
) -> ColisSuiviDestinataireResponse:
    return service.get_suivi_destinataire(colis_id, id_destinataire=id_destinataire)


@router.get(
    "/{colis_id}/historique",
    response_model=list[HistoriqueLivraisonResponse],
    summary="Consulter l'historique complet d'un colis (Gestionnaire)",
)
def get_historique_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
) -> list[HistoriqueLivraisonResponse]:
    return service.get_historique_colis(colis_id)


@router.get(
    "/{colis_id}",
    response_model=ColisDetailResponse,
    summary="Consulter un colis par son identifiant avec son historique",
)
def get_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
) -> ColisDetailResponse:
    return service.get_colis(colis_id)


@router.patch(
    "/{colis_id}/assign",
    response_model=ColisDetailResponse,
    summary="Affecter un colis à un livreur selon la zone (Gestionnaire)",
)
def assign_livreur(
    colis_id: int,
    payload: ColisAssignLivreur,
    service: ColisService = Depends(get_colis_service),
) -> ColisDetailResponse:
    return service.assign_livreur(colis_id, payload)


@router.patch(
    "/{colis_id}/statut",
    response_model=ColisDetailResponse,
    summary="Mettre à jour le statut d'un colis (Livreur)",
)
def update_statut(
    colis_id: int,
    payload: ColisUpdateStatut,
    service: ColisService = Depends(get_colis_service),
) -> ColisDetailResponse:
    return service.update_statut(colis_id, payload)


@router.patch(
    "/{colis_id}",
    response_model=ColisDetailResponse,
    summary="Corriger les informations d'un colis (Gestionnaire)",
)
def update_colis(
    colis_id: int,
    payload: ColisUpdate,
    service: ColisService = Depends(get_colis_service),
) -> ColisDetailResponse:
    return service.update_colis(colis_id, payload)


@router.delete(
    "/{colis_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un colis (Gestionnaire)",
)
def delete_colis(
    colis_id: int,
    service: ColisService = Depends(get_colis_service),
) -> None:
    service.delete_colis(colis_id)