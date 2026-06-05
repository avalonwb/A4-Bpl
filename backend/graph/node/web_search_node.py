from langchain_core.documents import Document

from tavily import TavilyClient
from backend.utils.env_value import TAVILY_API_KEY
from backend.utils.log_utils import log

def web_search(state):
    """
    答案不可用, 进行网络搜索
    Args:
        state (dict): 当前图状态，包含用户的问题

    Returns:
        state (dict): 更新后的状态，documents字段替换为网络搜索结果
    """
    log.info("---进入网络搜索节点---")  # 阶段标识
    question = state["question"]  # 获取问题
    retry_count = state.get("retry_count", 0) # 获取重试次数

    # 初始化tavily客户端
    tavily_client = TavilyClient(api_key=TAVILY_API_KEY)
    # 调用网络搜索工具
    res = tavily_client.search(question, max_results=2)

    # 提取搜索结果
    results = res.get('results', [])

    if not results:
        return "调用了search_network, 但什么也没查到。"

    # 整理搜索结果
    formatted = []
    for i, resp in enumerate(results, 1):
        title = resp.get("title", "无标题")
        url = resp.get("url", "")
        content = resp.get("content", "").strip()

        if len(content) > 100:
            content = content[:100] + "..."

        formatted.append(f"{i}. {title}\n 链接: {url}\n 摘要: {content}")

    result_text = "\n\n".join(formatted)
    web_results = Document(page_content=result_text)  # 转换为文档格式

    retry_count += 1
    return {"documents": web_results, "question": question, "retry_count": retry_count}  # 返回更新状态
