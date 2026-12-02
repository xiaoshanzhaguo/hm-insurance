from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.chat_threads.models import ChatThread


class ChatThreadRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    # 因为 Service 层使用了 await 调用 Repository 层的 add() 方法，
    # 所以对应的 add() 方法需要返回一个可等待对象。使用 async def 定义它，就能够满足这个要求。
    async def add(self, chat_thread: ChatThread):
        # 通过 SQLAlchemy ORM 新增数据时，先创建 ORM 对象，再将对象添加到 Session 中，最终通过事务提交将数据持久化到数据库。
        self.session.add(chat_thread)
        # 小细节：
        # await 不要求函数必须有返回结果。即使你的 add() 方法没有写 return，也可以使用 await 等待它执行完成，此时返回值就是 None。

    async def list_by_user_id(self, user_id: int):
        # 根据user_id查询会话
        threads = await self.session.scalars(
            # SELECT * FROM chat_threads WHERE user_id = 1
            select(ChatThread)
            .where(ChatThread.user_id == user_id)
            .order_by(ChatThread.updated_at.desc(), ChatThread.created_at.desc())
        )

        # 返回列表
        return threads.all()

    async def required_owner(self, user_id: int, id: str) -> ChatThread:
        """校验指定会话是否属于指定用户"""

        return await self.session.scalar(
            # SELECT * FROM chat_threads WHERE user_id = 1 AND id = 'ac1661ee-83f6-4ae4-a7dd-8a50dd001e2c'
            select(ChatThread)
            .where(ChatThread.id == id, ChatThread.user_id == user_id)
        )

    async def delete(self, chat_thread: ChatThread) -> None:
        await self.session.delete(chat_thread)