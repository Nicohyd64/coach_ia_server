from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Literal
from services.llm import chat_completion, LLMError

router = APIRouter(prefix="/chat", tags=["chat"])

class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str

class ChatRequest(BaseModel):
    messages: List[Message]

class ChatResponse(BaseModel):
    reply: str

@router.post("", response_model=ChatResponse)
async def chat(body: ChatRequest):
    try:
        reply = await chat_completion([m.model_dump() for m in body.messages])
        return ChatResponse(reply=reply)
    except LLMError as e:
        raise HTTPException(status_code=502, detail=str(e))
    except Exception:
        raise HTTPException(status_code=500, detail="Unexpected error")
