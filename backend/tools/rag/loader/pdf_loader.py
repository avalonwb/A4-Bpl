import json
from langchain_unstructured import UnstructuredLoader

"""
由于调用Unstructured API 需要付费, 且免费额度有限。
Windows本地部署不方便, 所以把Unstructured部署在了个人腾讯云服务器上, 在本地做测试。
服务器中运行此脚本加载PDF文件并保存为Json文件传回本项目output文件夹中。
"""

def write_json(data, file_name):
  """把加载到的Documnet保存成Json文件"""
  with open(r'/root/py_project/data/output/' + file_name, 'w', encoding = 'utf-8') as f:
    json.dump(data, f, ensure_ascii = False, indent = 4)

file_name_1 = r"/root/py_project/data/教育部软件工程专业规范.pdf"
file_name_2 = r"/root/py_project/data/计算与智能创新学院学生学习手册2025.pdf"

loader = UnstructuredLoader(
  file_path = [file_name_1, file_name_2],
  strategy = "hi_res", # 高精度模式
  partition_via_api = False,
  languages=["chi_sim"], # 强制指定中文
)
 
docs = []

counter = 0

for doc in loader.lazy_load():
  docs.append(doc)
  json_file_name = str(doc.metadata.get('page_number')) + '_' + str(counter) + '.json'
  counter += 1
  write_json(doc.model_dump(), json_file_name)

print(f'doc count is: {len(docs)}')
print(f'doc content is: {docs[0]}')