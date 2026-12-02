from uuid import UUID
from app.common.schemas import BaseSchema
from pydantic import Field


class ChatRequest(BaseSchema):
    """基础对话请求"""

    thread_id: UUID
    message: str = Field(min_length=1)