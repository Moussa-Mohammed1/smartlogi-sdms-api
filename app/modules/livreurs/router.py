from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import PaginatedResponse
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from app.modules.livreurs.service import LivreurService
from app.modules.zones.repository import ZoneRepository

router = APIRouter(prefix="/livreurs", tags=["Livreurs"])


def get_livreur_service(db: Session = Depends(get_db)) -> LivreurService:
    return LivreurService(
        repository=LivreurRepository(db),
        zone_repository=ZoneRepository(db),
    )


@router.post(
    "",
    response_model=LivreurResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer un livreur",
)
def create_livreur(
    payload: LivreurCreate,
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.create_livreur(payload)


@router.get(
    "",
    response_model=PaginatedResponse[LivreurResponse],
    summary="Lister et rechercher les livreurs avec pagination et tri",
)
def list_livreurs(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(default="id", description="id, nom, prenom, vehicule, id_zone"),
    sort_order: str = Query(default="asc", description="asc ou desc"),
    search: str | None = Query(
        default=None,
        description="Recherche par mot-clé (nom, prénom, téléphone, véhicule)",
    ),
    id_zone: int | None = Query(default=None, ge=1, description="Filtrer par zone"),
    service: LivreurService = Depends(get_livreur_service),
) -> PaginatedResponse[LivreurResponse]:
    return service.list_livreurs(
        page=page,
        size=size,
        sort_by=sort_by,
        sort_order=sort_order,
        search=search,
        id_zone=id_zone,
    )


@router.get(
    "/{livreur_id}",
    response_model=LivreurResponse,
    summary="Consulter un livreur par son identifiant",
)
def get_livreur(
    livreur_id: int,
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.get_livreur(livreur_id)


@router.patch(
    "/{livreur_id}",
    response_model=LivreurResponse,
    summary="Modifier un livreur",
)
def update_livreur(
    livreur_id: int,
    payload: LivreurUpdate,
    service: LivreurService = Depends(get_livreur_service),
) -> LivreurResponse:
    return service.update_livreur(livreur_id, payload)


@router.delete(
    "/{livreur_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer un livreur",
)
def delete_livreur(
    livreur_id: int,
    service: LivreurService = Depends(get_livreur_service),
) -> None:
    service.delete_livreur(livreur_id)