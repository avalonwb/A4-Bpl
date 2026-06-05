from backend.utils.log_utils import log

def chat(state):
  """
  标记用户问题类型
  Args:
    state (dict): 当前图状态，包含问题和检索结果
  Returns:
      state (dict): 更新后的状态，新增包含结果的 question_type 字段
  """
  log.info("---进入聊天节点---")  # 打印当前阶段标识

  # 标记用户提问类型为聊天
  return {"question_type": 'chat'}
