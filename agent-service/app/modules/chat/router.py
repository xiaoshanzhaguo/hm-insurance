from typing import Annotated
from fastapi import APIRouter, Request, Header, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from .schema import ChatRequest
from .service import ChatService
from app.infra.database import get_session

router = APIRouter(prefix="/api/v1/chat", tags=["与AI对话接口"])

def get_chat_service(http_request: Request, session: AsyncSession = Depends(get_session)):
    # 1.创建ChatService
    agent = http_request.app.state.agent
    return ChatService(session, agent)

@router.post("")
async def chat(
    request: ChatRequest,
    user_id: Annotated[int, Header(alias="x-user-id")],
    service: ChatService = Depends(get_chat_service)
):
    # 1.调用
    response = await service.chat_stream(user_id, request)
    # 2.返回
    return response