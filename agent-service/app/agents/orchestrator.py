from langchain_core.messages import AIMessage
from langgraph.constants import START, END
from langgraph.graph import StateGraph
from langgraph.types import Command
from .schemas import InsuranceAgentState, Intent

# 1.定义节点

# 1.1 意图识别节点
def route_node(state: InsuranceAgentState) -> Command[Intent]:
    # 获取上一轮的路由结果
    previous_workflow = state.get("active_workflow", "")

    # 计算生成本轮路由结果，模拟一个假的
    active_workflow = "chitchat"

    return Command(
        update={
            "active_workflow": active_workflow,
            "previous_workflow": previous_workflow
        },
        goto=active_workflow
    )

# 1.2 保险方案推荐和咨询节点
def recommendation_node(state: InsuranceAgentState):
    return {"messages": [AIMessage("保险方案推荐功能尚未完成~")]}

# 1.3 理赔咨询节点
def claim_node(state: InsuranceAgentState):
    return {"messages": [AIMessage("理赔服务尚未开通，请耐心等待~")]}

# 1.4 闲聊节点
def chitchat_node(state: InsuranceAgentState):
    return {"messages": [AIMessage("哈哈，欢迎来到安心保商城，今天聊点啥~")]}

# 1.5 人工
def human_handoff_node(state: InsuranceAgentState):
    return {"messages": [AIMessage("你的请求已转人工，请耐心等待~~")]}

# 1.6 fallback
def fallback_node(state: InsuranceAgentState):
    return {"messages": [AIMessage("无法识别您的意图，请再说一遍~~")]}

# 2.创建Graph，用Edge连接Node
async def init_insurance_agent(checkpointer):
    # 建造器
    builder = StateGraph(InsuranceAgentState)

    # 添加节点
    builder.add_node("route", route_node)
    builder.add_node("recommendation_plan", recommendation_node)
    builder.add_node("claim", claim_node)
    builder.add_node("chitchat", chitchat_node)
    builder.add_node("human_handoff", human_handoff_node)
    builder.add_node("fallback", fallback_node)

    # 添加Edge，连Node
    builder.add_edge(START, "route")
    builder.add_edge("recommendation_plan", END)
    builder.add_edge("claim", END)
    builder.add_edge("chitchat", END)
    builder.add_edge("human_handoff", END)
    builder.add_edge("fallback", END)

    # 编译
    return builder.compile(checkpointer=checkpointer)