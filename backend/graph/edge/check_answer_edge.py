# from langgraph.types import Command
from backend.graph.chain.answer_judge_chain import answer_judge_chain
from backend.utils.log_utils import log

def check_answer(state):
  """
  判断回答是否可用节点, 识别后路由问题到 网络检索 或 返回回答
  Args:
      state (dict): 当前图状态，包含用户问题
  Returns:
      str: 下一节点的名称 (web_search 或 return_answer)
  """
  log.info("---进入回答可用判断条件边---")  # 判断回答是否可用
  question = state["question"]  # 获取问题
  generation = state["generation"]  # 获取回答
  retry_count = state.get("retry_count", 0) # 获取重新回答的次数

  is_useful = answer_judge_chain.invoke({"question": question, "generation": generation})  # 分析回答是否可用

  # 根据判断结果决定下一个节点
  next_node = 'return_answer'
  if is_useful.binary_score == 'No' and retry_count < 2:
    log.info("---路由到网络检索---")
    next_node = 'web_search'
  else:
    log.info("---路由到返回回答---")

  return next_node
