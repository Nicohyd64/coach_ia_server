from typing import List, Dict, Any
import httpx
from core.config import settings

class LLMError(Exception):
    pass

async def chat_completion(messages: List[Dict[str, str]]) -> str:
    """
    Interface unique vers le modèle IA.
    En DEV, si pas de clé, on renvoie une réponse locale pour valider le flux.
    """
    if not settings.OPENAI_API_KEY:
        return "(mode dev) Pas de clé OpenAI — réponse locale : " + messages[-1].get("content", "")

    url = f"{settings.OPENAI_BASE_URL}/chat/completions"
    payload: Dict[str, Any] = {
        "model": settings.OPENAI_MODEL,
        "messages": messages,
        "temperature": 0.7,
    }
    headers = {
        "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        r = await client.post(url, json=payload, headers=headers)
        r.raise_for_status()
        data = r.json()
        return data["choices"][0]["message"]["content"]
