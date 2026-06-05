from typing import Literal

from pydantic import BaseModel, Field

class RouteQuery(BaseModel):
  """将用户问题路由到最相关的下一个节点"""
  type: Literal["rag_course_search", "rag_major_search", "chat"] = Field(
    ...,
    description="根据用户问题选择将其路由到课程咨询 或 专业咨询 或 闲聊 的节点",
  )

class ChatQuery(BaseModel):
  """直接回答用户的问题"""
  answer: str = Field(
    ...,
    description="直接回答用户闲聊的问题",
    min_length=1,  # 确保回答不能为空
    max_length=100  # 限制最大长度，防止 LLM 输出过长
  )

# 数据模型 - 回答质量评分
class GradeAnswer(BaseModel):
    """评估回答是否解决用户问题的二元评分模型"""
    binary_score: str = Field(
        description="回答是否解决了问题，取值为'Yes'或'No'"
    )