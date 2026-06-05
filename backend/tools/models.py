from langchain_openai import ChatOpenAI
from langchain_community.embeddings import DashScopeEmbeddings

from backend.utils.env_value import QWEN3_API_KEY, QWEN3_API_URL, QWEN3_EMBEDDING_MODEL, QWEN3_MAX_RETRIES, QWEN3_MODEL, QWEN3_MODEL_TEMPERATURE, QWEN3_TIMEOUT

def get_llm():
  # 初始化llm模型
  llm = ChatOpenAI(
    model = QWEN3_MODEL,
    api_key = QWEN3_API_KEY,
    base_url = QWEN3_API_URL,
    temperature = QWEN3_MODEL_TEMPERATURE,
    timeout = QWEN3_TIMEOUT,
    max_retries = QWEN3_MAX_RETRIES,
  )

  return llm

def get_dense_embedding():
  # 初始化密集向量embedding模型
  embedding = DashScopeEmbeddings(
    model = QWEN3_EMBEDDING_MODEL,
    dashscope_api_key = QWEN3_API_KEY,
  )

  return embedding
