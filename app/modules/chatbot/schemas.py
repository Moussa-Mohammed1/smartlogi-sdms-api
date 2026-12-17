import enum

from pydantic import BaseModel, Field


class RoleUtilisateur(str, enum.Enum):
    CLIENT_EXPEDITEUR = "client_expediteur"
    DESTINATAIRE = "destinataire"


class ChatMessage(BaseModel):
    role: str = Field(..., pattern="^(user|assistant)$")
    content: str = Field(..., min_length=1, max_length=2000)


class ChatbotRequest(BaseModel):
    message: str = Field(
        ...,
        min_length=2,
        max_length=2000,
        examples=["Que signifie le statut 'en transit' et quand vais-je recevoir mon colis ?"],
    )
    role_utilisateur: RoleUtilisateur = Field(
        default=RoleUtilisateur.CLIENT_EXPEDITEUR,
        description="Profil de l'utilisateur posant la question",
    )
    colis_id: int | None = Field(
        default=None,
        ge=1,
        description="Optionnel : identifiant du colis pour personnaliser la réponse",
    )
    history: list[ChatMessage] = Field(
        default_factory=list,
        max_length=10,
        description="Optionnel : historique récent de la conversation",
    )


class ChatbotResponse(BaseModel):
    reply: str
    model: str
    role_utilisateur: RoleUtilisateur
    usage: dict[str, int] | None = None