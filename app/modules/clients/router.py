from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import PaginatedResponse
from app.modules.clients.repository import ClientExpediteurRepository, DestinataireRepository
from app.modules.clients.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurResponse,
    ClientExpediteurUpdate,
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)
from app.modules.clients.service import ClientExpediteurService, DestinataireService

router = APIRouter()

expediteurs_router = APIRouter(prefix="/clients-expediteurs", tags=["Clients Expéditeurs"])
destinataires_router = APIRouter(prefix="/destinataires", tags=["Destinataires"])


def get_client_expediteur_service(db: Session = Depends(get_db)) -> ClientExpediteurService:
    return ClientExpediteurService(ClientExpediteurRepository(db))


def get_destinataire_service(db: Session = Depends(get_db)) -> DestinataireService:
    return DestinataireService(DestinataireRepository(db))


# --- Clients Expéditeurs ---


@expediteurs_router.post(
    "",
    response_model=ClientExpediteurResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un client expéditeur",
)
def create_client_expediteur(
    payload: ClientExpediteurCreate,
    service: ClientExpediteurService = Depends(get_client_expediteur_service),
) -> ClientExpediteurResponse:
    return service.create_client(payload)


@expediteurs_router.get(
    "",
    response_model=PaginatedResponse[ClientExpediteurResponse],
    summary="Lister et rechercher les clients expéditeurs",
)
def list_clients_expediteurs(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(default="id", description="id, nom, prenom, email"),
    sort_order: str = Query(default="asc", description="asc ou desc"),
    search: str | None = Query(
        default=None,
        description="Recherche par mot-clé (nom, prénom, téléphone, email)",
    ),
    service: ClientExpediteurService = Depends(get_client_expediteur_service),
) -> PaginatedResponse[ClientExpediteurResponse]:
    return service.list_clients(
        page=page,
        size=size,
        sort_by=sort_by,
        sort_order=sort_order,
        search=search,
    )


@expediteurs_router.get(
    "/{client_id}",
    response_model=ClientExpediteurResponse,
    summary="Consulter un client expéditeur par son identifiant",
)
def get_client_expediteur(
    client_id: int,
    service: ClientExpediteurService = Depends(get_client_expediteur_service),
) -> ClientExpediteurResponse:
    return service.get_client(client_id)


@expediteurs_router.patch(
    "/{client_id}",
    response_model=ClientExpediteurResponse,
    summary="Modifier un client expéditeur",
)
def update_client_expediteur(
    client_id: int,
    payload: ClientExpediteurUpdate,
    service: ClientExpediteurService = Depends(get_client_expediteur_service),
) -> ClientExpediteurResponse:
    return service.update_client(client_id, payload)


@expediteurs_router.delete(
    "/{client_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un client expéditeur",
)
def delete_client_expediteur(
    client_id: int,
    service: ClientExpediteurService = Depends(get_client_expediteur_service),
) -> None:
    service.delete_client(client_id)


# --- Destinataires ---


@destinataires_router.post(
    "",
    response_model=DestinataireResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un destinataire",
)
def create_destinataire(
    payload: DestinataireCreate,
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.create_destinataire(payload)


@destinataires_router.get(
    "",
    response_model=PaginatedResponse[DestinataireResponse],
    summary="Lister et rechercher les destinataires",
)
def list_destinataires(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(default="id", description="id, nom, prenom, email"),
    sort_order: str = Query(default="asc", description="asc ou desc"),
    search: str | None = Query(
        default=None,
        description="Recherche par mot-clé (nom, prénom, téléphone, email)",
    ),
    service: DestinataireService = Depends(get_destinataire_service),
) -> PaginatedResponse[DestinataireResponse]:
    return service.list_destinataires(
        page=page,
        size=size,
        sort_by=sort_by,
        sort_order=sort_order,
        search=search,
    )


@destinataires_router.get(
    "/{destinataire_id}",
    response_model=DestinataireResponse,
    summary="Consulter un destinataire par son identifiant",
)
def get_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.get_destinataire(destinataire_id)


@destinataires_router.patch(
    "/{destinataire_id}",
    response_model=DestinataireResponse,
    summary="Modifier un destinataire",
)
def update_destinataire(
    destinataire_id: int,
    payload: DestinataireUpdate,
    service: DestinataireService = Depends(get_destinataire_service),
) -> DestinataireResponse:
    return service.update_destinataire(destinataire_id, payload)


@destinataires_router.delete(
    "/{destinataire_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un destinataire",
)
def delete_destinataire(
    destinataire_id: int,
    service: DestinataireService = Depends(get_destinataire_service),
) -> None:
    service.delete_destinataire(destinataire_id)


router.include_router(expediteurs_router)
router.include_router(destinataires_router)