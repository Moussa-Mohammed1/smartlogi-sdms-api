from fastapi import APIRouter, Depends

from app.modules.chatbot.client import QwenChatbotClient
from app.modules.chatbot.schemas import ChatbotRequest, ChatbotResponse
from app.modules.chatbot.service import ChatbotService

router = APIRouter(prefix="/chatbot", tags=["Chatbot Support IA"])


def get_chatbot_service() -> ChatbotService:
    return ChatbotService(QwenChatbotClient())


@router.post(
    "/ask",
    response_model=ChatbotResponse,
    summary="Poser une question au chatbot support client (Qwen2.5 fine-tuné)",
)
async def ask_chatbot(
    payload: ChatbotRequest,
    service: ChatbotService = Depends(get_chatbot_service),
) -> ChatbotResponse:
    return await service.ask(payload)


@router.get(
    "/health",
    summary="Vérifier la disponibilité du serveur Qwen2.5",
)
async def chatbot_health(
    service: ChatbotService = Depends(get_chatbot_service),
) -> dict[str, str | bool]:
    return await service.health()