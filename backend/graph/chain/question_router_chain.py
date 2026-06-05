from langchain_core.prompts import ChatPromptTemplate

from backend.graph.pojo import RouteQuery
from backend.tools.models import get_llm

llm = get_llm()
# 带函数调用的LLM
structured_llm_router = llm.with_structured_output(RouteQuery)

# 提示词模板
system = """你是一个擅长将用户问题路由到向量知识库或闲聊的专家。
向量知识库包含与课程咨询、专业咨询的文档。
对于这些主题的问题请使用向量知识库，并分辨是课程咨询还是专业咨询，其他情况使用闲聊。"""
route_prompt = ChatPromptTemplate.from_messages(
    [
        ("system", system),  # 系统提示词
        ("human", "{question}"),  # 用户问题占位符
    ]
)

# 创建问题路由器链
question_router_chain = route_prompt | structured_llm_router
