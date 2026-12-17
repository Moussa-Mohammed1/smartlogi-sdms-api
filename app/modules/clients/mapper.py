from app.modules.clients.models import ClientExpediteur, Destinataire
from app.modules.clients.schemas import ClientExpediteurResponse, DestinataireResponse


def to_client_expediteur_response(client: ClientExpediteur) -> ClientExpediteurResponse:
    """Explicitly map a ClientExpediteur ORM model to a Pydantic response schema."""
    return ClientExpediteurResponse(
        id=client.id,
        nom=client.nom,
        prenom=client.prenom,
        email=client.email,
        telephone=client.telephone,
        adresse=client.adresse,
    )


def to_client_expediteur_response_list(
    clients: list[ClientExpediteur],
) -> list[ClientExpediteurResponse]:
    return [to_client_expediteur_response(c) for c in clients]


def to_destinataire_response(destinataire: Destinataire) -> DestinataireResponse:
    """Explicitly map a Destinataire ORM model to a Pydantic response schema."""
    return DestinataireResponse(
        id=destinataire.id,
        nom=destinataire.nom,
        prenom=destinataire.prenom,
        email=destinataire.email,
        telephone=destinataire.telephone,
        adresse=destinataire.adresse,
    )


def to_destinataire_response_list(
    destinataires: list[Destinataire],
) -> list[DestinataireResponse]:
    return [to_destinataire_response(d) for d in destinataires]