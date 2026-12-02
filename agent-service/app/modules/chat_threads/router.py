from typing import Annotated

from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.database import get_session
from .schemas import *
from .service import ChatThreadService
from fastapi import APIRouter, Depends, Header, Request, Response, status

router = APIRouter(prefix="/api/v1/chat-threads", tags=["会话管理接口"])

def get_service(
    request: Request,
    session: AsyncSession = Depends(get_session)
):
    agent = request.app.state.agent
    return ChatThreadService(session, agent)

# response_model 响应类型
@router.post("", response_model=ChatThreadResponse)
async def create_chat_thread(
        request: ChatThreadCreate,
        # 用 Annotated 装饰解释它，int是类型，后面的是来源
        user_id: Annotated[int | None, Header(alias="x-user-id")],
        # user_id2: int = Header(alias="x-user-id2"),
        service: ChatThreadService = Depends(get_service),
) -> ChatThreadResponse:
    """创建会话"""

    # 1.获取service
    # service = ChatThreadService(session)
    # 2.创建对话
    return await service.add(user_id, request.title)
    # 3.返回结果

@router.get("", response_model=list[ChatThreadResponse])
async def list_by_user(
        user_id: Annotated[int | None, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
):
    """查询会话列表"""

    return await service.list_by_user(user_id)

@router.patch("/{thread_id}", response_model=ChatThreadResponse)
async def rename(
        thread_id: str,
        request: ChatThreadCreate,
        user_id: Annotated[int | None, Header(alias="x-user-id")],
        service: ChatThreadService = Depends(get_service),
) -> ChatThreadResponse:
    """重命名会话"""

    return await service.rename(user_id, thread_id, request.title)

@router.get("/{thread_id}/messages", response_model=ChatHistoryResponse)
async def get_chat_history(
    thread_id: str,
    user_id: Annotated[int | None, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
) -> ChatHistoryResponse:
    """查询当前用户的指定会话"""

    return await service.get_chat_history(user_id, thread_id)

# @router.delete() 中的 status_code 用于声明该接口默认返回的 HTTP 响应状态码，同时也会体现在 FastAPI 自动生成的 Swagger API 文档中。
# 定义删除接口，删除成功后返回 204 状态码，不返回响应体
@router.delete("/{thread_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_chat_thread(
    thread_id: str,
    user_id: Annotated[int | None, Header(alias="x-user-id")],
    service: ChatThreadService = Depends(get_service),
) -> Response:
    """删除指定对话"""

    await service.delete(user_id, thread_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)