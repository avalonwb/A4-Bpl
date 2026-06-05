from typing import TypedDict, List

from langchain_core.documents import Document

class GraphState(TypedDict):
    """
    表示图处理流程的状态信息
    """
    question: str  # 存储当前处理的用户问题
    question_type: str # 存储当前用户的问题类型
    generation: str  # 存储LLM生成的回答内容
    documents: List[Document]  # 存储检索到的文档内容列表
    timestamp: str # 生成回答时的时间
    retry_count: int # 重新生成回答的次数
