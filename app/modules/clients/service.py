from app.core.exceptions import BadRequestException, ConflictException, NotFoundException
from app.core.logging import get_logger
from app.core.pagination import PaginatedResponse
from app.modules.clients.mapper import (
    to_client_expediteur_response,
    to_client_expediteur_response_list,
    to_destinataire_response,
    to_destinataire_response_list,
)
from app.modules.clients.models import ClientExpediteur, Destinataire
from app.modules.clients.repository import ClientExpediteurRepository, DestinataireRepository
from app.modules.clients.schemas import (
    ClientExpediteurCreate,
    ClientExpediteurResponse,
    ClientExpediteurUpdate,
    DestinataireCreate,
    DestinataireResponse,
    DestinataireUpdate,
)

logger = get_logger(__name__)

ALLOWED_SORT_FIELDS = {"id", "nom", "prenom", "email"}


class ClientExpediteurService:
    def __init__(self, repository: ClientExpediteurRepository) -> None:
        self.repository = repository

    def create_client(self, payload: ClientExpediteurCreate) -> ClientExpediteurResponse:
        email = str(payload.email).strip().lower()
        if self.repository.get_by_email(email) is not None:
            raise ConflictException(
                f"Un client expéditeur avec l'email '{email}' existe déjà."
            )

        client = ClientExpediteur(
            nom=payload.nom.strip(),
            prenom=payload.prenom.strip(),
            email=email,
            telephone=payload.telephone.strip(),
            adresse=payload.adresse.strip(),
        )
        created = self.repository.create(client)
        logger.info("ClientExpéditeur créé: id=%s, email=%s", created.id, created.email)
        return to_client_expediteur_response(created)

    def get_client(self, client_id: int) -> ClientExpediteurResponse:
        client = self.repository.get_by_id(client_id)
        if client is None:
            raise NotFoundException("ClientExpéditeur", client_id)
        return to_client_expediteur_response(client)

    def list_clients(
        self,
        *,
        page: int = 1,
        size: int = 10,
        sort_by: str = "id",
        sort_order: str = "asc",
        search: str | None = None,
    ) -> PaginatedResponse[ClientExpediteurResponse]:
        if sort_by not in ALLOWED_SORT_FIELDS:
            raise BadRequestException(
                f"Champ de tri invalide '{sort_by}'. Valeurs autorisées : {sorted(ALLOWED_SORT_FIELDS)}"
            )
        if sort_order not in {"asc", "desc"}:
            raise BadRequestException("L'ordre de tri doit être 'asc' ou 'desc'.")

        clients, total = self.repository.list_paginated(
            page=page,
            size=size,
            sort_by=sort_by,
            sort_order=sort_order,
            search=search,
        )
        return PaginatedResponse.create(
            items=to_client_expediteur_response_list(clients),
            total=total,
            page=page,
            size=size,
        )

    def update_client(
        self, client_id: int, payload: ClientExpediteurUpdate
    ) -> ClientExpediteurResponse:
        client = self.repository.get_by_id(client_id)
        if client is None:
            raise NotFoundException("ClientExpéditeur", client_id)

        if payload.email is not None:
            new_email = str(payload.email).strip().lower()
            existing = self.repository.get_by_email(new_email)
            if existing is not None and existing.id != client_id:
                raise ConflictException(
                    f"Un autre client expéditeur utilise déjà l'email '{new_email}'."
                )
            client.email = new_email

        if payload.nom is not None:
            client.nom = payload.nom.strip()
        if payload.prenom is not None:
            client.prenom = payload.prenom.strip()
        if payload.telephone is not None:
            client.telephone = payload.telephone.strip()
        if payload.adresse is not None:
            client.adresse = payload.adresse.strip()

        updated = self.repository.update(client)
        logger.info("ClientExpéditeur mis à jour: id=%s", updated.id)
        return to_client_expediteur_response(updated)

    def delete_client(self, client_id: int) -> None:
        client = self.repository.get_by_id(client_id)
        if client is None:
            raise NotFoundException("ClientExpéditeur", client_id)

        if client.colis_expedies:
            raise ConflictException(
                "Impossible de supprimer ce client expéditeur car il est associé à des colis."
            )

        self.repository.delete(client)
        logger.info("ClientExpéditeur supprimé: id=%s", client_id)


class DestinataireService:
    def __init__(self, repository: DestinataireRepository) -> None:
        self.repository = repository

    def create_destinataire(self, payload: DestinataireCreate) -> DestinataireResponse:
        destinataire = Destinataire(
            nom=payload.nom.strip(),
            prenom=payload.prenom.strip(),
            email=str(payload.email).strip().lower(),
            telephone=payload.telephone.strip(),
            adresse=payload.adresse.strip(),
        )
        created = self.repository.create(destinataire)
        logger.info("Destinataire créé: id=%s, email=%s", created.id, created.email)
        return to_destinataire_response(created)

    def get_destinataire(self, destinataire_id: int) -> DestinataireResponse:
        destinataire = self.repository.get_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException("Destinataire", destinataire_id)
        return to_destinataire_response(destinataire)

    def list_destinataires(
        self,
        *,
        page: int = 1,
        size: int = 10,
        sort_by: str = "id",
        sort_order: str = "asc",
        search: str | None = None,
    ) -> PaginatedResponse[DestinataireResponse]:
        if sort_by not in ALLOWED_SORT_FIELDS:
            raise BadRequestException(
                f"Champ de tri invalide '{sort_by}'. Valeurs autorisées : {sorted(ALLOWED_SORT_FIELDS)}"
            )
        if sort_order not in {"asc", "desc"}:
            raise BadRequestException("L'ordre de tri doit être 'asc' ou 'desc'.")

        destinataires, total = self.repository.list_paginated(
            page=page,
            size=size,
            sort_by=sort_by,
            sort_order=sort_order,
            search=search,
        )
        return PaginatedResponse.create(
            items=to_destinataire_response_list(destinataires),
            total=total,
            page=page,
            size=size,
        )

    def update_destinataire(
        self, destinataire_id: int, payload: DestinataireUpdate
    ) -> DestinataireResponse:
        destinataire = self.repository.get_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException("Destinataire", destinataire_id)

        if payload.nom is not None:
            destinataire.nom = payload.nom.strip()
        if payload.prenom is not None:
            destinataire.prenom = payload.prenom.strip()
        if payload.email is not None:
            destinataire.email = str(payload.email).strip().lower()
        if payload.telephone is not None:
            destinataire.telephone = payload.telephone.strip()
        if payload.adresse is not None:
            destinataire.adresse = payload.adresse.strip()

        updated = self.repository.update(destinataire)
        logger.info("Destinataire mis à jour: id=%s", updated.id)
        return to_destinataire_response(updated)

    def delete_destinataire(self, destinataire_id: int) -> None:
        destinataire = self.repository.get_by_id(destinataire_id)
        if destinataire is None:
            raise NotFoundException("Destinataire", destinataire_id)

        if destinataire.colis_recus:
            raise ConflictException(
                "Impossible de supprimer ce destinataire car il est associé à des colis."
            )

        self.repository.delete(destinataire)
        logger.info("Destinataire supprimé: id=%s", destinataire_id)