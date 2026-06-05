from typing import Literal, Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field

T = TypeVar("T")

ValidCollectionName = Literal["t_course", "t_major"]

class ApiResponse(BaseModel, Generic[T]):
    """
    统一响应体
    - code: 业务状态码 (200=成功, 500=服务器内部错误, 400=参数错误等)
    - message: 提示信息
    - data: 业务数据，失败时为 None
    """
    code: int = Field(default=200, description="业务状态码")
    message: str = Field(default="success", description="提示信息")
    data: Optional[T] = Field(default=None, description="业务数据")

    @classmethod
    def success(cls, data: T = None, message: str = "success") -> "ApiResponse[T]":
        return cls(code=200, message=message, data=data)

    @classmethod
    def error(cls, code: int = 500, message: str = "服务器内部错误", data: Any = None) -> "ApiResponse":
        return cls(code=code, message=message, data=data)


class UploadResponse(BaseModel):
    length: int = Field(description="解析后的文档数量")

class ChatRequest(BaseModel):
    content: str = Field(..., description="对话内容")

class ChatResponse(BaseModel):
    id: int
    role: str
    content: str
    timestamp: str
