from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import ExternalServiceException
from app.core.logging import get_logger

logger = get_logger(__name__)


class QwenChatbotClient:
    """Async HTTP client consuming the fine-tuned Qwen2.5 OpenAI-compatible API via httpx."""

    def __init__(
        self,
        base_url: str | None = None,
        model: str | None = None,
        api_key: str | None = None,
        timeout: float | None = None,
    ) -> None:
        self.base_url = (base_url or settings.CHATBOT_API_URL).rstrip("/")
        self.model = model or settings.CHATBOT_MODEL
        self.api_key = api_key or settings.CHATBOT_API_KEY
        self.timeout = timeout or settings.CHATBOT_TIMEOUT

    def _headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        return headers

    async def generate_chat_completion(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.2,
        max_tokens: int = 300,
    ) -> dict[str, Any]:
        if not self.base_url:
            raise ExternalServiceException(
                "L'URL du service IA (CHATBOT_API_URL) n'est pas configurée."
            )

        url = f"{self.base_url}/chat/completions"
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
            "top_p": 0.9,
            "max_tokens": max_tokens,
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload, headers=self._headers())
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException as exc:
            logger.error("Timeout lors de l'appel au modèle Qwen2.5 (%s): %s", url, exc)
            raise ExternalServiceException(
                "Le service chatbot IA met trop de temps à répondre. Veuillez réessayer."
            ) from exc
        except httpx.ConnectError as exc:
            logger.error("Impossible de joindre le serveur Qwen2.5 (%s): %s", url, exc)
            raise ExternalServiceException(
                "Le serveur du chatbot IA est actuellement inaccessible."
            ) from exc
        except httpx.HTTPStatusError as exc:
            logger.error(
                "Erreur HTTP %s du serveur Qwen2.5: %s",
                exc.response.status_code,
                exc.response.text,
            )
            raise ExternalServiceException(
                f"Le service chatbot IA a renvoyé une erreur ({exc.response.status_code})."
            ) from exc
        except httpx.HTTPError as exc:
            logger.error("Erreur HTTP inattendue du chatbot IA: %s", exc)
            raise ExternalServiceException(
                "Erreur de communication avec le service chatbot IA."
            ) from exc

    async def check_health(self) -> bool:
        """Verify that the deployed Qwen2.5 API server (Ollama or vLLM) is reachable."""
        if not self.base_url:
            return False
        url = f"{self.base_url}/models"
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(url, headers=self._headers())
                return response.status_code == 200
        except httpx.HTTPError:
            return False