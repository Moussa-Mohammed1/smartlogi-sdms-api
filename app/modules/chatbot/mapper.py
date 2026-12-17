from typing import Any

from app.core.exceptions import ExternalServiceException
from app.modules.chatbot.schemas import ChatbotResponse, RoleUtilisateur

SMARTLOGI_PLACEHOLDERS: dict[str, str] = {
    "{{Website URL}}": "https://smartlogi.ma",
    "{{Customer Support Phone Number}}": "+212 522 00 00 00",
    "{{Customer Support Email}}": "support@smartlogi.ma",
    "{{Customer Support Hours}}": "du lundi au samedi, de 8h00 à 20h00",
    "{{Company Name}}": "SmartLogi",
}


def replace_bitext_placeholders(text: str, colis_id: int | None = None) -> str:
    """Replace Bitext fine-tuning placeholders with real SmartLogi values."""
    cleaned = text
    for placeholder, value in SMARTLOGI_PLACEHOLDERS.items():
        cleaned = cleaned.replace(placeholder, value)

    order_value = f"#{colis_id}" if colis_id is not None else "votre identifiant de colis"
    cleaned = cleaned.replace("{{Order Number}}", order_value)
    return cleaned.strip()


def to_chatbot_response(
    raw_response: dict[str, Any],
    *,
    default_model: str,
    role_utilisateur: RoleUtilisateur,
    colis_id: int | None = None,
) -> ChatbotResponse:
    """Explicitly map the raw LLM API JSON payload to ChatbotResponse."""
    choices = raw_response.get("choices") or []
    if not choices or "message" not in choices[0]:
        raise ExternalServiceException("Réponse invalide reçue du modèle IA.")

    raw_content = choices[0]["message"].get("content", "")
    reply = replace_bitext_placeholders(raw_content, colis_id=colis_id)

    raw_usage = raw_response.get("usage")
    usage = (
        {
            "prompt_tokens": int(raw_usage.get("prompt_tokens", 0)),
            "completion_tokens": int(raw_usage.get("completion_tokens", 0)),
            "total_tokens": int(raw_usage.get("total_tokens", 0)),
        }
        if isinstance(raw_usage, dict)
        else None
    )

    return ChatbotResponse(
        reply=reply,
        model=str(raw_response.get("model") or default_model),
        role_utilisateur=role_utilisateur,
        usage=usage,
    )