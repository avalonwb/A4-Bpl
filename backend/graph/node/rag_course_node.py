# from langgraph.types import Command
from langchain_core.documents import Document

from backend.tools.rag.retriever import get_retirer_tools
from backend.utils.log_utils import log

def rag_course_search(state):
  """
  检索课程相关文档
  Args:
      state (dict): 当前图状态，包含用户问题

  Returns:
      state (dict): 更新后的状态，新增包含检索结果的 documents、question_type 字段
  """
  log.info("---进入课程咨询RAG节点---")  # 打印当前阶段标识
  question = state["question"]  # 从状态中获取用户问题

  # 课程文档检索
  retirer_tools = get_retirer_tools()
  course_tool = retirer_tools[0]  # 拿到课程检索器
  docs = course_tool.invoke(question)

  results = Document(page_content=docs)  # 转换为文档格式
  # 返回更新后的状态 低版本不支持
  # return Command(
  #   update={"documents": docs},  # 更新 State 中的 documents 字段
  # )
  return {"question": question, "documents": results, "question_type": 'course_question'}
