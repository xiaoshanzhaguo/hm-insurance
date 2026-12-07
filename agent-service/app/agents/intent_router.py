from langchain.chat_models import init_chat_model
from langchain_core.messages import SystemMessage, HumanMessage
from app.core.config import settings
from .schemas import RouteResult

SYSTEM_PROMPT = """
你是保险商城智能客服的意图识别节点，请判断用户消息应该交给哪个工作流。

intent只能从以下选项中选择：
- recommendation_plan：保险产品咨询、产品条款、保险推荐、方案管理和投保咨询
- claim：报案、理赔责任、理赔材料、理赔流程和理赔进度
- human_handoff：投诉、高风险问题或用户明确要求人工服务
- chitchat：与保险业务无关的普通聊天
- fallback：无法判断用户意图
""".strip()

class IntentRouter:

    def __init__(self):
        # 初始化模型
        model = init_chat_model(
            "deepseek-v4-flash",
            api_key=settings.llm.api_key,
            extra_body={"thinking": {"type": "disabled"}}
        )
        # 给模型绑定结构化输出，让模型按照要求输出路由结果
        self.route_model = model.with_structured_output(RouteResult)

    def route(
        self,
        query,   # 用户本轮的提问
        context  # 历史对话的上下文（上一轮的工作流名字、上一轮AI回复的消息）
    ) -> RouteResult:

        return self.route_model.invoke([
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=f"用户问题: {query}\n 历史上下文: {context}\n")
        ])

# 创建好对象，方便对方使用
router = IntentRouter()