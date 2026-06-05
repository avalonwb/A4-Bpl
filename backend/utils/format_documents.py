# 后处理函数 - 格式化检索到的文档
def format_docs(docs):
  """将多个文档内容合并为一个字符串，用两个换行符分隔每个文档"""
  if not docs:
    return ''
  elif isinstance(docs, list):
    return "\n\n".join(doc.page_content for doc in docs)  # 拼接所有文档内容
  else:
    return "\n\n" + docs.page_content
