from app.core.logging import get_logger
from app.modules.chatbot.client import QwenChatbotClient
from app.modules.chatbot.mapper import to_chatbot_response
from app.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse

logger = get_logger(__name__)

SMARTLOGI_SYSTEM_PROMPT = (
    "Tu es l'assistant de support client officiel de SmartLogi (SDMS), "
    "une société de livraison de colis au Maroc. "
    "Tu aides les clients expéditeurs et les destinataires de manière polie, claire et concise. "
    "Voici les statuts officiels d'un colis SmartLogi :\n"
    "- créé : la demande de livraison est enregistrée et en attente d'affectation à un livreur.\n"
    "- collecté : le livreur a récupéré le colis chez le client expéditeur.\n"
    "- en stock : le colis est stocké dans l'entrepôt logistique SmartLogi.\n"
    "- en transit : le colis est en cours d'acheminement vers le destinataire.\n"
    "- livré : le colis a été remis au destinataire.\n"
    "Réponds dans la même langue que l'utilisateur (français ou anglais)."
)


class ChatbotService:
    def __init__(self, client: QwenChatbotClient) -> None:
        self.client = client

    async def ask(self, payload: ChatbotRequest) -> ChatbotResponse:
        system_content = SMARTLOGI_SYSTEM_PROMPT
        system_content += f"\nProfil de l'utilisateur : {payload.role_utilisateur.value}."
        if payload.colis_id is not None:
            system_content += f" L'utilisateur pose une question concernant le colis #{payload.colis_id}."

        messages: list[dict[str, str]] = [{"role": "system", "content": system_content}]
        for msg in payload.history:
            messages.append({"role": msg.role, "content": msg.content})
        messages.append({"role": "user", "content": payload.message.strip()})

        logger.info(
            "Requête chatbot IA: role=%s, colis_id=%s, model=%s",
            payload.role_utilisateur.value,
            payload.colis_id,
            self.client.model,
        )
        raw_response = await self.client.generate_chat_completion(messages)

        return to_chatbot_response(
            raw_response,
            default_model=self.client.model,
            role_utilisateur=payload.role_utilisateur,
            colis_id=payload.colis_id,
        )

    async def health(self) -> dict[str, str | bool]:
        reachable = await self.client.check_health()
        return {
            "status": "ok" if reachable else "unreachable",
            "model": self.client.model,
            "api_url": self.client.base_url,
            "reachable": reachable,
        }