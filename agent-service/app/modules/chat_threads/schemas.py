from datetime import datetime
from uuid import UUID
from typing import Literal
from pydantic import Field, field_validator

from app.common.schemas import BaseSchema


class ChatThreadCreate(BaseSchema):
    """创建会话请求"""

    # Field 相当于描述，对Schema的约束，会进行校验
    title: str = Field(default="新会话", min_length=1, max_length=200)

    # 声明这是 title 字段的自定义校验器，在 Pydantic 内置字段校验之前执行
    @field_validator('title', mode="before")
    # 将当前方法声明为类方法
    @classmethod
    # cls 是 class（类）的缩写，表示当前类本身。
    # 它通常与 @classmethod（类方法装饰器）一起使用，就像普通实例方法中的 self 一样。
    def normalize_title(cls, value: str) -> str:
        # 先去空格，再做校验
        return value.strip()

class ChatThreadResponse(BaseSchema):
    """会话响应"""

    id: UUID
    title: str
    created_at: datetime
    updated_at: datetime

class ChatMessageResponse(BaseSchema):
    """历史消息"""

    role: Literal["user", "assistant"]
    content: str


class ChatHistoryResponse(BaseSchema):
    """会话历史响应"""

    thread_id: UUID
    messages: list[ChatMessageResponse]