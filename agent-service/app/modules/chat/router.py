from typing import Annotated
from fastapi import APIRouter, Request, Header, Depends
from fastapi.sse import EventSourceResponse, ServerSentEvent
from sqlalchemy.ext.asyncio import AsyncSession
from .schema import ChatRequest
from .service import ChatService
from app.infra.database import get_session

router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])

def get_chat_service(http_request: Request, session: AsyncSession = Depends(get_session)):
    # 1.创建ChatService
    agent = http_request.app.state.agent
    return ChatService(session, agent)

@router.post("", response_class=EventSourceResponse)
async def chat(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service)
):
    # Generator，用yield不断生成内容，形成动态列表
    for i in range(10):
        yield ServerSentEvent(data=f"data_{i}", event="message")
    yield ServerSentEvent(data="END", event="done")
