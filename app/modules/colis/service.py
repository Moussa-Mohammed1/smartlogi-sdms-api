from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.logging import get_logger
from app.core.pagination import PaginatedResponse
from app.modules.clients.repository import ClientExpediteurRepository, DestinataireRepository
from app.modules.colis.mapper import (
    to_colis_detail_response,
    to_colis_response_list,
    to_colis_suivi_destinataire_response,
    to_historique_response_list,
)
from app.modules.colis.models import Colis, HistoriqueLivraison, PrioriteColis, StatutColis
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
from app.modules.livreurs.repository import LivreurRepository
from app.modules.zones.repository import ZoneRepository

logger = get_logger(__name__)

ALLOWED_SORT_FIELDS = {
    "id",
    "date_creation",
    "poids",
    "statut",
    "priorite",
    "ville_destination",
}

VALID_TRANSITIONS: dict[StatutColis, set[StatutColis]] = {
    StatutColis.CREE: {StatutColis.COLLECTE},
    StatutColis.COLLECTE: {StatutColis.EN_STOCK, StatutColis.EN_TRANSIT},
    StatutColis.EN_STOCK: {StatutColis.EN_TRANSIT},
    StatutColis.EN_TRANSIT: {StatutColis.LIVRE, StatutColis.EN_STOCK},
    StatutColis.LIVRE: set(),
}


class ColisService:
    def __init__(
        self,
        repository: ColisRepository,
        client_repository: ClientExpediteurRepository,
        destinataire_repository: DestinataireRepository,
        zone_repository: ZoneRepository,
        livreur_repository: LivreurRepository,
    ) -> None:
        self.repository = repository
        self.client_repository = client_repository
        self.destinataire_repository = destinataire_repository
        self.zone_repository = zone_repository
        self.livreur_repository = livreur_repository

    def create_colis(self, payload: ColisCreate) -> ColisDetailResponse:
        if self.client_repository.get_by_id(payload.id_client_expediteur) is None:
            raise NotFoundException("ClientExpéditeur", payload.id_client_expediteur)
        if self.destinataire_repository.get_by_id(payload.id_destinataire) is None:
            raise NotFoundException("Destinataire", payload.id_destinataire)
        if self.zone_repository.get_by_id(payload.id_zone) is None:
            raise NotFoundException("Zone", payload.id_zone)

        colis = Colis(
            description=payload.description.strip(),
            poids=payload.poids,
            statut=StatutColis.CREE,
            priorite=payload.priorite,
            ville_destination=payload.ville_destination.strip(),
            id_client_expediteur=payload.id_client_expediteur,
            id_destinataire=payload.id_destinataire,
            id_zone=payload.id_zone,
            id_livreur=None,
        )
        historique_initial = HistoriqueLivraison(
            statut=StatutColis.CREE,
            commentaire=payload.commentaire.strip() if payload.commentaire else "Demande de livraison créée.",
        )

        created = self.repository.create_with_historique(colis, historique_initial)
        logger.info(
            "Colis créé: id=%s, expediteur=%s, destinataire=%s, zone=%s, priorite=%s",
            created.id,
            created.id_client_expediteur,
            created.id_destinataire,
            created.id_zone,
            created.priorite.value,
        )
        return to_colis_detail_response(created)

    def get_colis(self, colis_id: int) -> ColisDetailResponse:
        colis = self.repository.get_by_id(colis_id, include_historiques=True)
        if colis is None:
            raise NotFoundException("Colis", colis_id)
        return to_colis_detail_response(colis)

    def get_suivi_destinataire(
        self, colis_id: int, *, id_destinataire: int | None = None
    ) -> ColisSuiviDestinataireResponse:
        colis = self.repository.get_by_id(colis_id, include_historiques=True)
        if colis is None:
            raise NotFoundException("Colis", colis_id)
        if id_destinataire is not None and colis.id_destinataire != id_destinataire:
            raise NotFoundException("Colis", colis_id)
        return to_colis_suivi_destinataire_response(colis)

    def get_historique_colis(self, colis_id: int) -> list[HistoriqueLivraisonResponse]:
        if self.repository.get_by_id(colis_id) is None:
            raise NotFoundException("Colis", colis_id)
        historiques = self.repository.get_historiques(colis_id)
        return to_historique_response_list(historiques)

    def list_colis(
        self,
        *,
        page: int = 1,
        size: int = 10,
        sort_by: str = "date_creation",
        sort_order: str = "desc",
        statut: StatutColis | None = None,
        priorite: PrioriteColis | None = None,
        id_zone: int | None = None,
        ville_destination: str | None = None,
        id_livreur: int | None = None,
        id_client_expediteur: int | None = None,
        id_destinataire: int | None = None,
        search: str | None = None,
    ) -> PaginatedResponse[ColisResponse]:
        if sort_by not in ALLOWED_SORT_FIELDS:
            raise BadRequestException(
                f"Champ de tri invalide '{sort_by}'. Valeurs autorisées : {sorted(ALLOWED_SORT_FIELDS)}"
            )
        if sort_order not in {"asc", "desc"}:
            raise BadRequestException("L'ordre de tri doit être 'asc' ou 'desc'.")

        colis_list, total = self.repository.list_paginated(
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
        return PaginatedResponse.create(
            items=to_colis_response_list(colis_list),
            total=total,
            page=page,
            size=size,
        )

    def list_colis_by_livreur(
        self,
        livreur_id: int,
        *,
        page: int = 1,
        size: int = 10,
        statut: StatutColis | None = None,
        priorite: PrioriteColis | None = None,
    ) -> PaginatedResponse[ColisResponse]:
        if self.livreur_repository.get_by_id(livreur_id) is None:
            raise NotFoundException("Livreur", livreur_id)
        return self.list_colis(
            page=page,
            size=size,
            sort_by="priorite",
            sort_order="desc",
            statut=statut,
            priorite=priorite,
            id_livreur=livreur_id,
        )

    def list_colis_by_client_expediteur(
        self,
        client_id: int,
        *,
        page: int = 1,
        size: int = 10,
        statut: StatutColis | None = None,
    ) -> PaginatedResponse[ColisResponse]:
        if self.client_repository.get_by_id(client_id) is None:
            raise NotFoundException("ClientExpéditeur", client_id)
        return self.list_colis(
            page=page,
            size=size,
            sort_by="date_creation",
            sort_order="desc",
            statut=statut,
            id_client_expediteur=client_id,
        )

    def assign_livreur(self, colis_id: int, payload: ColisAssignLivreur) -> ColisDetailResponse:
        colis = self.repository.get_by_id(colis_id, include_historiques=True)
        if colis is None:
            raise NotFoundException("Colis", colis_id)

        if colis.statut == StatutColis.LIVRE:
            raise ConflictException(
                "Impossible d'affecter un livreur à un colis déjà livré."
            )

        livreur = self.livreur_repository.get_by_id(payload.id_livreur)
        if livreur is None:
            raise NotFoundException("Livreur", payload.id_livreur)

        if livreur.id_zone != colis.id_zone:
            raise BadRequestException(
                f"Le livreur #{livreur.id} (zone #{livreur.id_zone}) ne couvre pas la zone du colis (zone #{colis.id_zone})."
            )

        colis.id_livreur = livreur.id
        updated = self.repository.update(colis)
        logger.info(
            "Colis affecté: colis_id=%s -> livreur_id=%s (zone=%s)",
            updated.id,
            livreur.id,
            colis.id_zone,
        )
        return to_colis_detail_response(updated)

    def update_statut(self, colis_id: int, payload: ColisUpdateStatut) -> ColisDetailResponse:
        colis = self.repository.get_by_id(colis_id, include_historiques=True)
        if colis is None:
            raise NotFoundException("Colis", colis_id)

        if colis.id_livreur is None:
            raise BadRequestException(
                "Un livreur doit être affecté au colis avant de faire évoluer son statut."
            )

        if payload.statut == colis.statut:
            raise BadRequestException(
                f"Le colis est déjà au statut '{colis.statut.value}'."
            )

        allowed_next = VALID_TRANSITIONS.get(colis.statut, set())
        if payload.statut not in allowed_next:
            allowed_labels = ", ".join(s.value for s in allowed_next) or "aucune (colis livré)"
            raise BadRequestException(
                f"Transition de statut invalide : '{colis.statut.value}' -> '{payload.statut.value}'. "
                f"Transitions autorisées : {allowed_labels}."
            )

        old_statut = colis.statut
        colis.statut = payload.statut
        historique = HistoriqueLivraison(
            id_colis=colis.id,
            statut=payload.statut,
            commentaire=(
                payload.commentaire.strip()
                if payload.commentaire
                else f"Statut mis à jour : {old_statut.value} -> {payload.statut.value}."
            ),
        )

        updated = self.repository.update(colis, historique=historique)
        logger.info(
            "Changement de statut colis_id=%s: %s -> %s (livreur_id=%s)",
            updated.id,
            old_statut.value,
            updated.statut.value,
            updated.id_livreur,
        )
        return to_colis_detail_response(updated)

    def update_colis(self, colis_id: int, payload: ColisUpdate) -> ColisDetailResponse:
        colis = self.repository.get_by_id(colis_id, include_historiques=True)
        if colis is None:
            raise NotFoundException("Colis", colis_id)

        if colis.statut == StatutColis.LIVRE:
            raise ConflictException("Impossible de modifier un colis déjà livré.")

        if payload.id_zone is not None and payload.id_zone != colis.id_zone:
            if self.zone_repository.get_by_id(payload.id_zone) is None:
                raise NotFoundException("Zone", payload.id_zone)
            colis.id_zone = payload.id_zone
            # Reset driver if their zone no longer matches the new parcel zone
            if colis.livreur is not None and colis.livreur.id_zone != payload.id_zone:
                colis.id_livreur = None

        if payload.description is not None:
            colis.description = payload.description.strip()
        if payload.poids is not None:
            colis.poids = payload.poids
        if payload.priorite is not None:
            colis.priorite = payload.priorite
        if payload.ville_destination is not None:
            colis.ville_destination = payload.ville_destination.strip()

        updated = self.repository.update(colis)
        logger.info("Colis mis à jour: id=%s", updated.id)
        return to_colis_detail_response(updated)

    def delete_colis(self, colis_id: int) -> None:
        colis = self.repository.get_by_id(colis_id)
        if colis is None:
            raise NotFoundException("Colis", colis_id)

        self.repository.delete(colis)
        logger.info("Colis supprimé: id=%s", colis_id)