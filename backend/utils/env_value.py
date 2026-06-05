import os
from pathlib import Path
from dotenv import load_dotenv

# 显式加载 backend/.env，避免因运行目录不同导致读取失败
BASE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BASE_DIR / ".env")

# 安全获取环境变量
MILVUS_URI = os.getenv("MILVUS_URI", "http://localhost:19530")

QWEN3_API_KEY = os.getenv("QWEN3_API_KEY", "")
QWEN3_API_URL = os.getenv("QWEN3_API_URL")

QWEN3_MODEL = os.getenv("QWEN3_MODEL")
QWEN3_MODEL_TEMPERATURE = float(os.getenv("QWEN3_MODEL_TEMPERATURE", "0"))
QWEN3_TIMEOUT = int(os.getenv("QWEN3_TIMEOUT", "30"))
QWEN3_MAX_RETRIES = int(os.getenv("QWEN3_MAX_RETRIES", "3"))

QWEN3_EMBEDDING_MODEL = os.getenv("QWEN3_EMBEDDING_MODEL")

UNSTRUCTURED_API_URL = os.getenv("UNSTRUCTURED_API_URL", "")
UNSTRUCTURED_API_KEY = os.getenv("UNSTRUCTURED_API_KEY", "")

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

_BACKEND_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_DEFAULT_DB_PATH = os.path.join(_BACKEND_DIR, "db", "chat_history.db")

# 从环境变量中提取相对路径, 在这里转换成绝对路径
_raw_path = os.getenv("SQL_DB_PATH", "")
if _raw_path and not os.path.isabs(_raw_path):
    SQL_DB_PATH = os.path.join(_BACKEND_DIR, _raw_path)
else:
    SQL_DB_PATH = _raw_path or _DEFAULT_DB_PATH


