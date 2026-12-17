from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.logging import get_logger
from app.core.pagination import PaginatedResponse
from app.modules.zones.mapper import to_zone_response, to_zone_response_list
from app.modules.zones.models import Zone
from app.modules.zones.repository import ZoneRepository
from app.modules.zones.schemas import ZoneCreate, ZoneResponse, ZoneUpdate

logger = get_logger(__name__)

ALLOWED_SORT_FIELDS = {"id", "nom", "code_postal"}


class ZoneService:
    def __init__(self, repository: ZoneRepository) -> None:
        self.repository = repository

    def create_zone(self, payload: ZoneCreate) -> ZoneResponse:
        existing = self.repository.get_by_code_postal(payload.code_postal)
        if existing is not None:
            raise ConflictException(
                f"Une zone avec le code postal '{payload.code_postal}' existe déjà."
            )

        zone = Zone(
            nom=payload.nom.strip(),
            code_postal=payload.code_postal.strip(),
        )
        created = self.repository.create(zone)
        logger.info("Zone créée: id=%s, nom=%s, code_postal=%s", created.id, created.nom, created.code_postal)
        return to_zone_response(created)

    def get_zone(self, zone_id: int) -> ZoneResponse:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException("Zone", zone_id)
        return to_zone_response(zone)

    def list_zones(
        self,
        *,
        page: int = 1,
        size: int = 10,
        sort_by: str = "id",
        sort_order: str = "asc",
        search: str | None = None,
    ) -> PaginatedResponse[ZoneResponse]:
        if sort_by not in ALLOWED_SORT_FIELDS:
            raise BadRequestException(
                f"Champ de tri invalide '{sort_by}'. Valeurs autorisées : {sorted(ALLOWED_SORT_FIELDS)}"
            )
        if sort_order not in {"asc", "desc"}:
            raise BadRequestException("L'ordre de tri doit être 'asc' ou 'desc'.")

        zones, total = self.repository.list_paginated(
            page=page,
            size=size,
            sort_by=sort_by,
            sort_order=sort_order,
            search=search,
        )
        return PaginatedResponse.create(
            items=to_zone_response_list(zones),
            total=total,
            page=page,
            size=size,
        )

    def update_zone(self, zone_id: int, payload: ZoneUpdate) -> ZoneResponse:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException("Zone", zone_id)

        if payload.code_postal is not None:
            new_cp = payload.code_postal.strip()
            existing = self.repository.get_by_code_postal(new_cp)
            if existing is not None and existing.id != zone_id:
                raise ConflictException(
                    f"Une autre zone utilise déjà le code postal '{new_cp}'."
                )
            zone.code_postal = new_cp

        if payload.nom is not None:
            zone.nom = payload.nom.strip()

        updated = self.repository.update(zone)
        logger.info("Zone mise à jour: id=%s", updated.id)
        return to_zone_response(updated)

    def delete_zone(self, zone_id: int) -> None:
        zone = self.repository.get_by_id(zone_id)
        if zone is None:
            raise NotFoundException("Zone", zone_id)

        if zone.livreurs or zone.colis:
            raise ConflictException(
                "Impossible de supprimer cette zone car elle est associée à des livreurs ou des colis."
            )

        self.repository.delete(zone)
        logger.info("Zone supprimée: id=%s", zone_id)