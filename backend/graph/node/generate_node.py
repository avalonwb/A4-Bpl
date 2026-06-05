from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

from backend.graph.chain.chat_chain import chat_chain
# from langgraph.types import Command

from backend.tools.models import get_llm
from backend.utils.format_documents import format_docs
from backend.utils.log_utils import log

def generate(state):
    """
    生成回答
    Args:
        state (dict): 当前图状态，包含问题和检索结果
    Returns:
        state (dict): 更新后的状态，包含生成结果的 generation 字段
    """
    log.info("---进入生成回答节点---")

    question = state["question"]  # 获取用户问题
    documents = state.get("documents", [])  # 获取检索到的文档
    question_type = state.get("question_type", '') # 获取用户问题类型

    # 如果是聊天
    if question_type == 'chat':
      # 使用大模型生成聊天回答
      chat_answer = chat_chain.invoke({"context": format_docs(documents), "question": question})

      # return Command(
      #   update={"generation": generation},  # 直接返回 State 中的 generation 字段
      # )
      return {"generation": chat_answer.answer, "question": question, "documents": documents, "question_type": question_type}

    # 如果是课程咨询或者是专业咨询
    prompt = PromptTemplate(
        template="你是一个问答任务助手。请根据以下检索到的上下文内容回答问题。如果不知道答案，请直接说明。回答保持简洁。\n问题：{question} \n上下文：{context} \n回答：",
        input_variables=["question", "context"],
    )

    llm = get_llm()
    # 构建RAG处理链
    rag_chain = (
        prompt |  # 使用提示模板
        llm |  # 调用语言模型
        StrOutputParser()  # 解析模型输出为字符串
    )

    # RAG生成过程
    generation = rag_chain.invoke({"context": format_docs(documents), "question": question})  # 调用RAG链生成回答

    # 低版本不支持
    # return Command(
    #   update={"generation": generation},  # 更新返回 State 中的 generation 字段
    # )
    return {"generation": generation, "question": question, "documents": documents, "question_type": question_type}
