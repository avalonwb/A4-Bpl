# from langgraph.types import Command

from backend.graph.chain.question_router_chain import question_router_chain
from backend.utils.log_utils import log

def route_question(state):
  """
  意图识别节点，识别后路由问题到 课程咨询 或 专业咨询 或 闲聊
  Args:
      state (dict): 当前图状态，包含用户问题
  Returns:
      str: 下一节点的名称 (rag_course_search 或 rag_major_search 或 chat)
  """
  log.info("---进入意图识别条件边---")  # 意图识别
  question = state["question"]  # 获取用户问题
  source = question_router_chain.invoke({"question": question})  # 分析用户意图

  # 根据路由结果决定下一个节点
  next_node = 'chat'
  if source.type == "rag_course_search":
    log.info("---路由到课程咨询---")
    next_node = 'rag_course_search'
  elif source.type == "rag_major_search":
    log.info("---路由到专业咨询---")
    next_node = 'rag_major_search'
  else:
    log.info("---路由到聊天---")

  # 使用 Command 同时实现：更新状态 + 指定下一个节点, 但低版本不支持
  # return Command(
  #   update={"type": source.type},  # 更新 State 中的 type 字段
  #   goto=next_node  # 跳转到对应的下一个节点
  # )
  return next_node
