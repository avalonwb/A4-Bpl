import os
import tempfile
import sys
from datetime import datetime, timedelta
from typing import List, Dict, Any
from pathlib import Path
from fastapi import FastAPI, Form, File, UploadFile, Request, HTTPException
# 导入 CORS 中间件
from fastapi.middleware.cors import CORSMiddleware
from starlette.responses import JSONResponse

# 将 main.py 所在目录强制插入 sys.path 首位
sys.path.insert(0, str(Path(__file__).resolve().parent))

from dto import ValidCollectionName, ApiResponse, UploadResponse, ChatResponse, ChatRequest
from tools.rag.loader.pdf_parser import PdfParser
from tools.rag.milvus_db import MilvusManager
from utils.log_utils import log
from graph.work_flow import graph
from services.insert_message import insert_user_msg, insert_ai_msg
from services.get_history import get_user_messages

app = FastAPI(title="pbl")

# 添加 CORS 中间件
app.add_middleware(
  CORSMiddleware,
  allow_origins=[
    "http://127.0.0.1:5173",  # Vite 默认开发服务器地址
    "http://localhost:5173",  # localhost 变体
    "http://localhost:5175",  # localhost 变体
  ],  # 测试用，只允许本地请求
  allow_credentials=True,
  allow_methods=["*"],  # 允许所有 HTTP 方法，包括 OPTIONS
  allow_headers=["*"],  # 允许所有请求头
)

@app.post("/chat", response_model=List[ChatResponse])
async def chat(request: ChatRequest, req: Request):
  """
  聊天接口：调用 LangGraph 生成回答并持久化对话记录
  """
  user_id = req.headers.get("x-forwarded-for", req.client.host)
  question = request.content

  # 保存用户消息到数据库
  insert_user_result = insert_user_msg(user_id, question)

  # 调用 LangGraph 生成回答
  inputs = {
    "question": question
  }

  final_state = None
  for output in graph.stream(inputs):
      for key, value in output.items():
        if key == "return_answer":
          final_state = value

  ai_content = final_state.get("generation", "抱歉，我暂时无法回答这个问题。") if final_state else "服务异常，请稍后重试。"
  ai_timestamp = final_state.get("timestamp", "") if final_state else ""

  # 保存 AI 回答到数据库
  ai_msg_id = insert_ai_msg(user_id, ai_content, ai_timestamp)

  # 返回本轮对话的两条记录 (用户提问 + AI回答)
  user_msg_id = insert_user_result[0]
  now = insert_user_result[1]
  return [
    ChatResponse(id=user_msg_id, role="human", content=request.content, timestamp=now),
    ChatResponse(id=ai_msg_id, role="ai", content=ai_content, timestamp=ai_timestamp),
  ]

@app.get("/history", response_model=Dict[str, List[Dict[str, Any]]])
async def history(req: Request):
  """
  获取历史会话列表（已按时间分组、按30分钟间隔分割、截取前10字）
  """
  user_id = req.headers.get("x-forwarded-for", req.client.host)

  # 从数据库中查询历史对话
  messages = get_user_messages(user_id)

  # 按时间段分桶
  now = datetime.now()
  today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
  yesterday_start = today_start - timedelta(days=1)
  week_start = today_start - timedelta(days=7)

  buckets = {"today": [], "yesterday": [], "last7Days": [], "earlier": []}
  for msg in messages:
    ts = msg["created_at"]
    if ts >= today_start:
      buckets["today"].append(msg)
    elif ts >= yesterday_start:
      buckets["yesterday"].append(msg)
    elif ts >= week_start:
      buckets["last7Days"].append(msg)
    else:
      buckets["earlier"].append(msg)

  # 基于 datetime, 每30分钟分割 + 提取标题
  groups = {"today": [], "yesterday": [], "last7Days": [], "earlier": []}
  for period, msgs in buckets.items():
    if not msgs:
      continue

    sessions = [] # 存储每段独立对话的消息列表
    current_session = []

    for i, msg in enumerate(msgs):
      current_session.append(msg)

      # 判断是否为分割点：当前是ai，下一条是human，且间隔>30分钟
      if (msg["role"] == "ai" and
        i + 1 < len(msgs) and
        msgs[i + 1]["role"] == "human"):

        time_gap = msgs[i + 1]["created_at"] - msg["created_at"]
        if time_gap > timedelta(minutes=30):
          sessions.append(current_session)
          current_session = []

    if current_session:
      sessions.append(current_session)

    # 提取每段对话第一条 human 的 content 前10字
    for session in sessions:
      first_human = next((m for m in session if m["role"] == "human"), None)
      if first_human:
        groups[period].append({
          "id": first_human["id"],  # human消息的ID
          "title": first_human["content"][:10]
        })

  # 过滤空组
  return {k: v for k, v in groups.items() if v}


@app.get("/history/{message_id}", response_model=List[Dict])
async def get_session_messages(message_id: str, req: Request):
  """
  根据某条human消息ID，向前查找同一会话的所有消息并按时序返回
  """
  user_id = req.headers.get("x-forwarded-for", req.client.host)
  messages = get_user_messages(user_id)  # 或按用户过滤后的消息列表
  if not messages:
    return []

  target_idx = None
  for i, msg in enumerate(messages):
    if str(msg["id"]) == message_id:
      if msg["role"] != "human":
        raise HTTPException(status_code=400, detail="指定的消息不是 human 消息")
      target_idx = i
      break

  if target_idx is None:
    raise HTTPException(status_code=404, detail="消息不存在或无权访问")

  # 仅向后扩展：找到30分钟窗口内的最后一条消息
  end_idx = target_idx
  for i in range(target_idx + 1, len(messages)):
    time_gap = messages[i]["created_at"] - messages[i - 1]["created_at"]
    if time_gap > timedelta(minutes=30):
      break
    end_idx = i

  # 返回从目标消息到边界的所有消息
  return messages[target_idx:end_idx + 1]

@app.post("/upload", response_model=ApiResponse[UploadResponse])
async def upload(
  file: UploadFile = File(...),
  collection_name: ValidCollectionName = Form(...)
):
  """
  上传文档的接口
  - file: 上传的文件
  - collection_name: 向量数据库集合名称，由前端通过 form-data 传递
  """
  suffix = os.path.splitext(file.filename)[1].lower()
  allowed_suffixes = {".pdf"}

  if suffix not in allowed_suffixes:
    return JSONResponse(
      status_code=400,
      content=ApiResponse.error(
        code=400,
        message=f"不支持的文件格式 '{suffix}'，仅允许上传: {', '.join(allowed_suffixes)}"
      ).model_dump()
    )

  # 创建安全的临时文件（保留 .pdf 后缀以便 unstructured 识别格式）
  with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
    # 将上传的文件流写入临时文件
    content = await file.read()
    tmp.write(content)
    tmp_path = tmp.name  # 获取服务器上的绝对路径
    log.info(f'将上传的文件流写入临时文件, 存储在 {tmp_path}')

  try:
    # 使用临时文件的绝对路径解析 PDF
    paser = PdfParser()
    documents = paser.parser_pdf_to_doc(tmp_path)
    log.info(f'加载并切割文档完毕, 处理了 {len(documents)} 个文档')

    mm = MilvusManager()
    mm.add_documents(collection_name, documents)
    log.info(f'添加RAG数据库完毕, 添加了 {len(documents)} 个文档')

    return ApiResponse.success(data=UploadResponse(length=len(documents)))

  except Exception as e:
    log.error(f"上传文档时发生错误: {e}")
    return ApiResponse.error()

  finally:
    # 清理临时文件，防止服务器磁盘被撑爆
    if os.path.exists(tmp_path):
      os.unlink(tmp_path)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc: Exception):
    log.exception(f"未捕获异常: {request.method} {request.url.path}")
    return JSONResponse(
        status_code=500,
        content=ApiResponse.error(message="服务器内部错误").model_dump()
    )
