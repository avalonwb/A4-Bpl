from langgraph.constants import START, END
from langgraph.graph import StateGraph

from backend.graph.edge.check_answer_edge import check_answer
from backend.graph.edge.route_edge import route_question
from backend.graph.node.chat_node import chat
from backend.graph.node.generate_node import generate
from backend.graph.node.rag_course_node import rag_course_search
from backend.graph.node.rag_major_node import rag_major_search
from backend.graph.node.return_answer_node import return_answer
from backend.graph.node.web_search_node import web_search
from backend.graph.state import GraphState

# 初始化工作流图
workflow = StateGraph(GraphState)

# 定义各状态节点
workflow.add_node("rag_course_search", rag_course_search)  # RAG课程咨询节点
workflow.add_node("rag_major_search", rag_major_search)  # RAG专业咨询节点
workflow.add_node("chat", chat)  # 闲聊节点
workflow.add_node("generate", generate)  # 回答生成节点
workflow.add_node("web_search", web_search)  # 网络检索节点
workflow.add_node("return_answer", return_answer)  # 返回回答节点

# 起始路由判断（条件边）
workflow.add_conditional_edges(
    START,
    route_question,
)

# 返回回答判断（条件边）
workflow.add_conditional_edges(
    "generate",
    check_answer,
)

# 添加固定边
workflow.add_edge("rag_course_search", "generate")  # RAG课程检索后生成回答
workflow.add_edge("rag_major_search", "generate")  # RAG专业检索后生成回答
workflow.add_edge("chat", "generate")  # 聊天节点后生成回答

workflow.add_edge("web_search", "generate") # 网络搜索后再生成回答
workflow.add_edge("return_answer", END) # 返回回答后结束

# 编译工作流
graph = workflow.compile()
