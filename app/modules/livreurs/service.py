from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.logging import get_logger
from app.core.pagination import PaginatedResponse
from app.modules.livreurs.mapper import to_livreur_response, to_livreur_response_list
from app.modules.livreurs.models import Livreur
from app.modules.livreurs.repository import LivreurRepository
from app.modules.livreurs.schemas import LivreurCreate, LivreurResponse, LivreurUpdate
from app.modules.zones.repository import ZoneRepository

logger = get_logger(__name__)

ALLOWED_SORT_FIELDS = {"id", "nom", "prenom", "vehicule", "id_zone"}


class LivreurService:
    def __init__(
        self,
        repository: LivreurRepository,
        zone_repository: ZoneRepository,
    ) -> None:
        self.repository = repository
        self.zone_repository = zone_repository

    def create_livreur(self, payload: LivreurCreate) -> LivreurResponse:
        if self.zone_repository.get_by_id(payload.id_zone) is None:
            raise NotFoundException("Zone", payload.id_zone)

        telephone = payload.telephone.strip()
        if self.repository.get_by_telephone(telephone) is not None:
            raise ConflictException(
                f"Un livreur avec le numéro '{telephone}' existe déjà."
            )

        livreur = Livreur(
            nom=payload.nom.strip(),
            prenom=payload.prenom.strip(),
            telephone=telephone,
            vehicule=payload.vehicule.strip(),
            id_zone=payload.id_zone,
        )
        created = self.repository.create(livreur)
        logger.info(
            "Livreur créé: id=%s, nom=%s %s, id_zone=%s",
            created.id,
            created.prenom,
            created.nom,
            created.id_zone,
        )
        return to_livreur_response(created)

    def get_livreur(self, livreur_id: int) -> LivreurResponse:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException("Livreur", livreur_id)
        return to_livreur_response(livreur)

    def list_livreurs(
        self,
        *,
        page: int = 1,
        size: int = 10,
        sort_by: str = "id",
        sort_order: str = "asc",
        search: str | None = None,
        id_zone: int | None = None,
    ) -> PaginatedResponse[LivreurResponse]:
        if sort_by not in ALLOWED_SORT_FIELDS:
            raise BadRequestException(
                f"Champ de tri invalide '{sort_by}'. Valeurs autorisées : {sorted(ALLOWED_SORT_FIELDS)}"
            )
        if sort_order not in {"asc", "desc"}:
            raise BadRequestException("L'ordre de tri doit être 'asc' ou 'desc'.")

        livreurs, total = self.repository.list_paginated(
            page=page,
            size=size,
            sort_by=sort_by,
            sort_order=sort_order,
            search=search,
            id_zone=id_zone,
        )
        return PaginatedResponse.create(
            items=to_livreur_response_list(livreurs),
            total=total,
            page=page,
            size=size,
        )

    def update_livreur(self, livreur_id: int, payload: LivreurUpdate) -> LivreurResponse:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException("Livreur", livreur_id)

        if payload.id_zone is not None:
            if self.zone_repository.get_by_id(payload.id_zone) is None:
                raise NotFoundException("Zone", payload.id_zone)
            livreur.id_zone = payload.id_zone

        if payload.telephone is not None:
            new_phone = payload.telephone.strip()
            existing = self.repository.get_by_telephone(new_phone)
            if existing is not None and existing.id != livreur_id:
                raise ConflictException(
                    f"Un autre livreur utilise déjà le numéro '{new_phone}'."
                )
            livreur.telephone = new_phone

        if payload.nom is not None:
            livreur.nom = payload.nom.strip()
        if payload.prenom is not None:
            livreur.prenom = payload.prenom.strip()
        if payload.vehicule is not None:
            livreur.vehicule = payload.vehicule.strip()

        updated = self.repository.update(livreur)
        logger.info("Livreur mis à jour: id=%s", updated.id)
        return to_livreur_response(updated)

    def delete_livreur(self, livreur_id: int) -> None:
        livreur = self.repository.get_by_id(livreur_id)
        if livreur is None:
            raise NotFoundException("Livreur", livreur_id)

        has_active_colis = any(c.statut.value != "livré" for c in livreur.colis)
        if has_active_colis:
            raise ConflictException(
                "Impossible de supprimer ce livreur car il a encore des colis en cours de livraison."
            )

        self.repository.delete(livreur)
        logger.info("Livreur supprimé: id=%s", livreur_id)