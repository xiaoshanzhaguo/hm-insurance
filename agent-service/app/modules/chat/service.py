from fastapi.sse import ServerSentEvent
from langchain_core.messages import HumanMessage, AIMessage
from langgraph.graph.state import CompiledStateGraph
from sqlalchemy.ext.asyncio import AsyncSession
from app.modules.chat.schema import ChatRequest
from app.modules.chat_threads.exceptions import ChatThreadNotFound
from app.modules.chat_threads.repository import ChatThreadRepository


class ChatService:

    def __init__(self, session: AsyncSession, agent: CompiledStateGraph):
        self.agent = agent
        self.repository = ChatThreadRepository(session)

    async def chat_stream(self, user_id: int, request: ChatRequest):
        """实现Agent流式对话的函数"""

        # 1.校验，判断当前thread_id是否属于当前用户
        chat_thread = await self.repository.required_owner(user_id, request.thread_id)
        if not chat_thread:
            # 指定会话不属于当前用户
            raise ChatThreadNotFound()

        # 2.组织消息
        _input = {"messages": [HumanMessage(request.message)]}

        # 3.组织config，实现会话记忆
        config = {"configurable": {"thread_id": request.thread_id}}

        # 4.调用Agent
        # 为什么使用 ainvoke()？由于 Agent 执行过程中涉及大模型 API 请求、数据库访问等 I/O 操作，因此在 FastAPI 的异步业务函数中，推荐使用 ainvoke()，避免阻塞事件循环。
        # 为什么需要加上 await？因为 ainvoke() 是异步方法，调用后会返回一个协程对象。使用 await 等待 Agent 执行完成并获取返回结果。在等待异步 I/O 的过程中，事件循环可以调度其他任务。
        # 为什么函数需要加上 async？因为在普通 Python 函数中，await 必须在 async def 定义的函数内部使用。
        # response = await self.agent.ainvoke(
        #     _input,
        #     config
        # )
        stream = await self.agent.astream_events(
            _input,
            config,
            version="v3"
        )

        # 5.返回结果
        async for event in stream:
            method = event['method']
            # 判断事件类型，可以是messages、interrupts等等
            if method == 'messages':
                data = event['params']['data'][0]
                if isinstance(data, AIMessage):
                    yield ServerSentEvent(data=data.text, event="message")
                elif data.get('delta') and data['delta'].get('text'):
                    yield ServerSentEvent(data=data['delta'].get('text'), event="message")

        # # return response["messages"][-1].content
        # async for message in stream.messages:
        #     async for chunk in message.text:
        #         yield ServerSentEvent(data=chunk, event="message")
        yield ServerSentEvent(data="END", event="done")