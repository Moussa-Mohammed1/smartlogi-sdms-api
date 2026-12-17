from app.modules.clients.mapper import (
    to_client_expediteur_response,
    to_destinataire_response,
)
from app.modules.colis.models import Colis, HistoriqueLivraison
from app.modules.colis.schemas import (
    ColisDetailResponse,
    ColisResponse,
    ColisSuiviDestinataireResponse,
    HistoriqueLivraisonResponse,
)
from app.modules.livreurs.mapper import to_livreur_response
from app.modules.zones.mapper import to_zone_response


def to_historique_response(historique: HistoriqueLivraison) -> HistoriqueLivraisonResponse:
    """Explicitly map a HistoriqueLivraison ORM model to a Pydantic schema."""
    return HistoriqueLivraisonResponse(
        id=historique.id,
        id_colis=historique.id_colis,
        statut=historique.statut,
        date_changement=historique.date_changement,
        commentaire=historique.commentaire,
    )


def to_historique_response_list(
    historiques: list[HistoriqueLivraison],
) -> list[HistoriqueLivraisonResponse]:
    return [to_historique_response(h) for h in historiques]


def to_colis_response(colis: Colis) -> ColisResponse:
    """Explicitly map a Colis ORM model to a ColisResponse schema."""
    return ColisResponse(
        id=colis.id,
        description=colis.description,
        poids=colis.poids,
        statut=colis.statut,
        priorite=colis.priorite,
        ville_destination=colis.ville_destination,
        date_creation=colis.date_creation,
        id_client_expediteur=colis.id_client_expediteur,
        id_destinataire=colis.id_destinataire,
        id_zone=colis.id_zone,
        id_livreur=colis.id_livreur,
        client_expediteur=(
            to_client_expediteur_response(colis.client_expediteur)
            if colis.client_expediteur is not None
            else None
        ),
        destinataire=(
            to_destinataire_response(colis.destinataire)
            if colis.destinataire is not None
            else None
        ),
        zone=to_zone_response(colis.zone) if colis.zone is not None else None,
        livreur=to_livreur_response(colis.livreur) if colis.livreur is not None else None,
    )


def to_colis_response_list(colis_list: list[Colis]) -> list[ColisResponse]:
    return [to_colis_response(c) for c in colis_list]


def to_colis_detail_response(colis: Colis) -> ColisDetailResponse:
    """Map a Colis ORM model including its full HistoriqueLivraison."""
    base = to_colis_response(colis)
    return ColisDetailResponse(
        **base.model_dump(),
        historiques=to_historique_response_list(colis.historiques),
    )


def to_colis_suivi_destinataire_response(colis: Colis) -> ColisSuiviDestinataireResponse:
    """Map a Colis ORM model to a recipient-safe tracking response."""
    return ColisSuiviDestinataireResponse(
        id=colis.id,
        description=colis.description,
        statut=colis.statut,
        priorite=colis.priorite,
        ville_destination=colis.ville_destination,
        date_creation=colis.date_creation,
        zone=to_zone_response(colis.zone) if colis.zone is not None else None,
        historiques=to_historique_response_list(colis.historiques),
    )