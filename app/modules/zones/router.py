from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import PaginatedResponse
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate
from app.modules.zones.service import ZoneService

router = APIRouter(prefix="/zones", tags=["Zones"])


def get_zone_service(db: Session = Depends(get_db)) -> ZoneService:
    return ZoneService(ZoneRepository(db))


@router.post(
    "",
    response_model=ZoneResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créer une zone de livraison",
)
def create_zone(
    payload: ZoneCreate,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.create_zone(payload)


@router.get(
    "",
    response_model=PaginatedResponse[ZoneResponse],
    summary="Lister les zones avec pagination, tri et recherche",
)
def list_zones(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=10, ge=1, le=100),
    sort_by: str = Query(default="id", description="id, nom, code_postal"),
    sort_order: str = Query(default="asc", description="asc ou desc"),
    search: str | None = Query(default=None, description="Recherche par nom ou code postal"),
    service: ZoneService = Depends(get_zone_service),
) -> PaginatedResponse[ZoneResponse]:
    return service.list_zones(
        page=page,
        size=size,
        sort_by=sort_by,
        sort_order=sort_order,
        search=search,
    )


@router.get(
    "/{zone_id}",
    response_model=ZoneResponse,
    summary="Consulter une zone par son identifiant",
)
def get_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.get_zone(zone_id)


@router.patch(
    "/{zone_id}",
    response_model=ZoneResponse,
    summary="Modifier une zone de livraison",
)
def update_zone(
    zone_id: int,
    payload: ZoneUpdate,
    service: ZoneService = Depends(get_zone_service),
) -> ZoneResponse:
    return service.update_zone(zone_id, payload)


@router.delete(
    "/{zone_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Supprimer une zone de livraison",
)
def delete_zone(
    zone_id: int,
    service: ZoneService = Depends(get_zone_service),
) -> None:
    service.delete_zone(zone_id)