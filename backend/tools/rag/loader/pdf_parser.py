from datetime import datetime
from typing import List

from langchain_experimental.text_splitter import SemanticChunker
from langchain_unstructured import UnstructuredLoader
from langchain_core.documents import Document

from backend.tools.models import get_dense_embedding
from backend.utils.env_value import UNSTRUCTURED_API_KEY, UNSTRUCTURED_API_URL
from backend.utils.log_utils import log


class PdfParser:

    def __init__(self):
        self.text_splitter = SemanticChunker(
            get_dense_embedding(), breakpoint_threshold_type="percentile"
        )

    def parser_pdf_to_doc(self, file_path: str) -> List[Document]:
        """
        解析 PDF 文件，返回优化后的 Document 队列。
        """
        documents = self.parse_pdf(file_path)
        log.info(f'文件解析后的docs长度: {len(documents)}')

        merged_documents = self.merge_content_to_title(documents)
        log.info(f'文件合并后的长度: {len(merged_documents)}')

        chunk_documents = self.text_chunker(merged_documents)
        log.info(f'语义切割后的长度: {len(chunk_documents)}')

        return chunk_documents

    def parse_pdf(self, pdf_file: str) -> List[Document]:
        """
        调用 Unstructured api 解析 PDF 文件
        """
        loader = UnstructuredLoader(
            file_path=pdf_file,
            strategy='hi_res',
            partition_via_api=True,
            api_key=UNSTRUCTURED_API_KEY,
            url=UNSTRUCTURED_API_URL,
        )
        docs = []
        for doc in loader.lazy_load():
            docs.append(doc)

        return docs

    def text_chunker(self, datas: List[Document]) -> List[Document]:
        """
        保留语义的前提下切割过长的文本
        """
        new_docs = []
        for d in datas:
            if len(d.page_content) > 5000:  # 内容超出了阈值，则按照语义再切割
                new_docs.extend(self.text_splitter.split_documents([d]))
                continue
            new_docs.append(d)
        return new_docs

    def merge_content_to_title(self, docs: List[Document]) -> List[Document]:
        """
        将子段落内容聚合到标题文档中，减少文档切分过细的问题。
        """
        merged_list: List[Document] = []
        parent_dict: dict[str, Document] = {}

        for d in docs:
            metadata = d.metadata or {}

            if 'languages' in metadata:
                metadata['languages'] = ', '.join(metadata['languages'])

            # 给每个Document加上最后修改时间为当前系统时间
            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            metadata['last_modified'] = current_time

            parent_id = metadata.get("parent_id")
            category = metadata.get("category")
            element_id = metadata.get("element_id")

            if category == "NarrativeText" and not parent_id:
                merged_list.append(d)
                continue

            if category == "Title":
                d.metadata["title"] = d.page_content
                if parent_id and parent_id in parent_dict:
                    d.page_content = f"{parent_dict[parent_id].page_content} -> {d.page_content}"
                if element_id:
                    parent_dict[element_id] = d
                else:
                    merged_list.append(d)
                continue

            if parent_id and parent_id in parent_dict:
                parent_dict[parent_id].page_content = (
                    f"{parent_dict[parent_id].page_content} {d.page_content}".strip()
                )
            else:
                merged_list.append(d)

        merged_list.extend(parent_dict.values())
        return merged_list
