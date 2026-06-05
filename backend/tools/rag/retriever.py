from langchain_core.tools import create_retriever_tool

from backend.tools.rag.milvus_db import MilvusManager

retrievers = ()

def get_retirer_tools():
    global retrievers

    if not retrievers:
        # 初始化
        mm = MilvusManager()
        course_connection = mm.get_connection('t_course')
        major_connection = mm.get_connection('t_major')

        # 【检索策略】仅返回相似度超过阈值的文档
        search_type = 'similarity'
        search_kwargs = {
            "k": 5,  # 最终返回的最相似文档的数量, 小数据集全量扫描也很快，多召回一些给重排序算法（RRF）更多的选择空间
            # "score_threshold": 0.1,  # 相似度阈值, 小数据集建议设为 0 或极低值
            "ranker_type": "rrf",  # 重排序算法, RRF (倒数排名融合)。
            "ranker_params": {"k": 60},  # 重排序参数(0平滑因子), 让排名靠后的文档也有机会通过其他路召回被“捞”上来
            # 'filter': {"category": "content"} # 强制限定检索范围，过滤检索
        }

        course_retriever = course_connection.as_retriever(
            search_type=search_type,
            search_kwargs=search_kwargs,
        )

        course_retriever_tool = create_retriever_tool(
            course_retriever,
            'rag_course_retriever',
            '搜索并返回关于本科生选课指南和培养方案详情。包括通识教育、大类基础及专业课程的设置, 学分修读要求，以及"2+X+Y"培养模式和导师制的具体实施细则。'
        )

        major_retriever = major_connection.as_retriever(
            search_type=search_type,
            search_kwargs=search_kwargs,
        )

        major_retriever_tool = create_retriever_tool(
            major_retriever,
            'rag_major_retriever',
            '检索软件工程技术专业（高职本科）的国家教学标准。包含专业概述、对接的新产业新业态要求、以及制定人才培养方案的总体指导原则。用于解答关于专业属性、国家标准及行业发展方向的咨询。'
        )

        retrievers = (course_retriever_tool, major_retriever_tool)

    return retrievers
