from app.modules.zones.models import Zone
from app.modules.zones.schemas import ZoneResponse

def to_zone_response(zone: Zone) -> ZoneResponse:
    return ZoneResponse(
        id=zone.id,
        nom=zone.nom,
        code_postal=zone.code_postal,
    )

def to_zone_response_list(zones: list[Zone]) -> list[ZoneResponse]:
    """Map a list of Zone ORM models to a list of ZoneResponse schemas."""
    return [to_zone_response(zone) for zone in zones]