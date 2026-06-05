"""
TODO: 特别注意： 经验证 pymilvus v2.5.6 + langchain-milvus v0.1.9 + 服务端Milvus v2.5.7 可行。
其他版本经测试:
pymilvus v2.6.14 有设置schema参数不生效的bug！
langchain-milvus v0.3.3有以下BUG:
  1. 随机生成别名拿不到pymilvus生成的Milvus数据库默认链接
  2. sparse字段的稀疏向量不能从内部text字段生成后填充
后台服务器部署的 Milvus v2.4.8有以下BUG
  1.接收不到collection设置
  2.不支持BM25
"""
import os
from typing import List

from langchain_core.documents import Document
from pymilvus import IndexType, MilvusClient, Function, DataType
from pymilvus.client.types import MetricType, FunctionType
from langchain_milvus import BM25BuiltInFunction, Milvus
from backend.tools.models import get_dense_embedding
from backend.tools.rag.loader.pdf_parser import PdfParser
from backend.utils.env_value import MILVUS_URI
from backend.utils.log_utils import log


class MilvusManager:

  parser = PdfParser()

  def exec(self, collection_name: str, pdf_path: str) -> None:
    try:
      if not pdf_path or not collection_name:
        raise ValueError("pdf_path或者collection_name不能为空或者None!")
      if not os.path.exists(pdf_path):
        raise FileNotFoundError(pdf_path)

      # 读取分割后的文档
      docs = MilvusManager.parser.parser_pdf_to_doc(pdf_path)
      # 创建collection
      self.create_collection(collection_name)
      # 向 Milvus 写入数据
      self.add_documents(collection_name, docs)

      log.info(f'成功创建collection: {collection_name}, 并插入 {len(docs)} 条数据')
    except Exception as e:
      log.error(f'创建collection并插入数据时报错了, 报错信息为: {e}')

  def create_collection(self, collection_name: str) -> None:
    # 特别注意：如果集合不存在用langchain_milvus创建, 远程 Milvus 服务会报错
    # 所以先用原生的pymilvus创建好collection再用langchain_milvus创建链接。
    client = MilvusClient(uri=MILVUS_URI, user="root", password="Milvus")

    schema = client.create_schema()
    schema.add_field(field_name='id', datatype=DataType.INT64, is_primary=True, auto_id=True)
    schema.add_field(field_name='text', datatype=DataType.VARCHAR, max_length=10000, enable_analyzer=True,
                     analyzer_params={"tokenizer": "jieba", "filter": ["cnalphanumonly"]}) # 使用内置jieba中文分词器
    schema.add_field(field_name='category', datatype=DataType.VARCHAR, max_length=1000)
    schema.add_field(field_name='source', datatype=DataType.VARCHAR, max_length=1000)
    schema.add_field(field_name='filename', datatype=DataType.VARCHAR, max_length=1000)
    schema.add_field(field_name='filetype', datatype=DataType.VARCHAR, max_length=1000)
    schema.add_field(field_name='last_modified', datatype=DataType.VARCHAR, max_length=50)
    schema.add_field(field_name='sparse', datatype=DataType.SPARSE_FLOAT_VECTOR)
    # 千问 embedding 模型是1024维的，所以必须设置为1024
    schema.add_field(field_name='dense', datatype=DataType.FLOAT_VECTOR, dim=1024)

    bm25_function = Function(
      name="text_bm25_emb",
      input_field_names=["text"],  # 需要转换成稀疏向量的字段
      output_field_names=["sparse"], # 转换后放入的字段
      function_type=FunctionType.BM25,
    )
    schema.add_function(bm25_function)

    # 为稀疏向量和密集向量字段创建索引, 加快查询效率
    index_params = client.prepare_index_params()
    index_params.add_index(
      field_name="sparse",
      index_name="sparse_inverted_index",
      index_type="SPARSE_INVERTED_INDEX",  # 稀疏向量的倒排索引类型
      metric_type="BM25",  #
      params={
        # "drop_ratio_build": 0.1  # 可选参数，用于控制构建索引时丢弃的低频项比例
        "inverted_index_algo": "DAAT_MAXSCORE",
        "bm25_k1": 1.6,
        "bm25_b": 0.75,
      },
    )
    index_params.add_index(
      field_name="dense",
      index_name="dense_inverted_index",
      index_type=IndexType.HNSW,
      metric_type=MetricType.IP,
      params={"M": 16, "efConstruction": 64}  # M :邻接节点数, efConstruction: 搜索范围
    )

    if collection_name in client.list_collections():
      # 先释放， 再删除索引，再删除collection
      client.release_collection(collection_name=collection_name)
      client.drop_index(collection_name=collection_name, index_name='sparse_inverted_index')
      client.drop_index(collection_name=collection_name, index_name='dense_inverted_index')
      client.drop_collection(collection_name=collection_name)

    # 用原生的pymilvus创建collection
    client.create_collection(
      collection_name=collection_name,
      schema=schema,
      index_params=index_params
    )

  def get_connection(self, collection_name):
    """创建一个Connection"""
    conn = Milvus(
      # 密集向量embedding
      embedding_function=get_dense_embedding(),
      collection_name=collection_name,
      # 内置稀疏向量embedding
      builtin_function=BM25BuiltInFunction(),
      vector_field=['dense', 'sparse'],
      # 一致性隔离级别
      consistency_level="Strong",
      auto_id=True,
      connection_args={
        "uri": MILVUS_URI,
        "user": "root",
        "password": "Milvus",
      }
    )

    return conn


  def add_documents(self, collection_name: str, docs: List[Document]) -> None:
    conn = self.get_connection(collection_name=collection_name)
    if conn is not None:
      conn.add_documents(docs)

if __name__ == '__main__':
  mm = MilvusManager()
  mm.exec("t_course", r"D:\practices\ee\py_projects\A4-pbl\backend\data\教育部软件工程专业规范.pdf")