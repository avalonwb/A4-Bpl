from langchain_core.prompts import PromptTemplate

from backend.graph.pojo import ChatQuery
from backend.tools.models import get_llm

# 使用大模型生成聊天回答
llm = get_llm()
# 带函数调用的LLM
structured_llm_chat = llm.with_structured_output(ChatQuery)

# 提示词模板
chat_prompt = PromptTemplate(
    template="你是一个擅长闲聊的网友, 请根据以下检索到的上下文内容回答问题。如果没有上下文, 请直接回答问题。不知道就回答不知道, 回答保持简洁。\n问题：{question} \n上下文：{context}",
    input_variables=["question", "context"],
)

# 创建聊天chain
chat_chain = chat_prompt | structured_llm_chat
