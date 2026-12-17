from app.modules.livreurs.models import Livreur
from app.modules.livreurs.schemas import LivreurResponse
from app.modules.zones.mapper import to_zone_response


def to_livreur_response(livreur: Livreur) -> LivreurResponse:
    """Explicitly map a Livreur ORM model to a LivreurResponse Pydantic schema."""
    return LivreurResponse(
        id=livreur.id,
        nom=livreur.nom,
        prenom=livreur.prenom,
        telephone=livreur.telephone,
        vehicule=livreur.vehicule,
        id_zone=livreur.id_zone,
        zone=to_zone_response(livreur.zone) if livreur.zone is not None else None,
    )


def to_livreur_response_list(livreurs: list[Livreur]) -> list[LivreurResponse]:
    """Map a list of Livreur ORM models to a list of LivreurResponse schemas."""
    return [to_livreur_response(livreur) for livreur in livreurs]