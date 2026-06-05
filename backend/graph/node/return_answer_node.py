from backend.utils.log_utils import log
from datetime import datetime

def return_answer(state):
  """
  返回回答前的处理节点
  Args:
    state (dict): 当前图状态，包含问题和检索结果
  Returns:
      state (dict): 更新后的状态
  """
  log.info("---进入返回回答节点---")  # 打印当前阶段标识

  question = state["question"]  # 获取用户问题
  generation = state["generation"]  # 获取问题回答
  documents = state.get("documents", [])  # 获取检索到的文档
  question_type = state.get("question_type", '') # 获取用户问题类型
  # 生成回答时间
  timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

  # 标记用户提问类型为聊天
  return {"timestamp": timestamp, "question": question, "documents": documents, "question_type": question_type, "generation": generation}
