# A4-pbl
## 项目简介
`A4-pbl` 是一个基于大模型与检索增强生成（RAG）能力构建的智能问答项目，整体采用前后端分离架构，聚焦于课程咨询、专业咨询与基础闲聊场景。
项目结合了多种当前常见的 AI 应用开发技术：
- 前端：`React` + `Ant Design`
- 后端：`FastAPI` + `LangGraph` + `Milvus`
- 能力组件：大语言模型、向量检索、PDF 文档解析、Web Search、会话历史存储
这既是一个具备实际功能的智能问答练习项目，也是一次较为完整的全栈 AI 应用开发实践。
---

## 项目目标
本项目旨在实现一个“智能课程咨询助手”，支持以下能力：
- 用户发起聊天问答
- 根据问题内容自动识别意图
- 对课程咨询、专业咨询类问题走 RAG 检索流程
- 对一般聊天问题走闲聊生成流程
- 当回答质量不足时，自动触发网络搜索补充信息
- 支持上传 PDF 文档并写入向量数据库
- 支持历史会话查看与按时间段分类展示
---

## 技术架构
### 前端
- `React 19`
- `Vite`
- `Ant Design`
- `Sass`
- `Tailwind CSS`

### 后端
- `FastAPI`
- `LangChain`
- `LangGraph`
- `Milvus`
- `SQLite`
- `Tavily Search`
- `Unstructured`

### 大模型与向量能力
- `ChatOpenAI` 兼容接口调用千问模型
- `DashScopeEmbeddings` 生成密集向量
- `Milvus + BM25 + Dense Embedding` 实现混合检索
---


## 项目整体架构说明
项目采用典型的前后端分离模式：
1. 前端负责聊天界面、消息展示、历史会话列表、PDF 上传。
2. 后端负责对话编排、知识库检索、网络搜索补充、回答生成、历史消息持久化。
3. 文档上传后会被解析、切分，并写入 `Milvus` 向量数据库。
4. 用户提问时，后端通过 `LangGraph` 工作流进行问题路由与回答生成。
根据项目说明，后台业务处理流程参照 `Bpl项目后台处理流程图.jpg`。
---

## 核心业务流程
### 1. 文档入库流程
- 前端上传 PDF 文件
- 后端校验文件类型与大小
- 使用 PDF 解析组件提取文档内容并切分
- 将切分后的文档写入 `Milvus` 集合
- 后续咨询类问题可基于这些文档进行 RAG 检索

### 2. 智能问答流程
用户发送问题后，后端大致按以下流程处理：
1. 接收用户问题
2. 通过意图识别链判断问题类型
   - 课程咨询
   - 专业咨询
   - 闲聊
3. 根据路由进入不同节点
   - 课程咨询：检索课程知识库
   - 专业咨询：检索专业知识库
   - 闲聊：直接进入聊天生成链
4. 生成初始回答
5. 判断回答是否可用
6. 如果回答不可用，且重试次数未超限，则触发网络搜索
7. 结合搜索结果再次生成回答
8. 返回最终结果，并写入历史记录

### 3. 历史会话流程
- 后端使用 `SQLite` 保存用户消息与 AI 消息
- 根据时间将历史记录分为：
  - 今天
  - 昨天
  - 前 7 天
  - 更早
- 以 30 分钟为会话切分窗口，便于前端按会话展示
---

## 主要功能模块
### 前端功能
- 聊天消息展示
- 发送问题给后端
- 历史会话列表展示
- 点击历史会话恢复对应消息
- 新建对话
- PDF 文件上传
- 上传进度展示

### 后端功能
- `/chat`：处理问答请求
- `/history`：获取历史会话摘要列表
- `/history/{message_id}`：获取指定会话详情
- `/upload`：上传 PDF 并写入知识库
- 全局异常处理
- CORS 跨域支持

### LangGraph 工作流节点
从当前实现来看，工作流主要包含以下节点：
- `rag_course_search`：课程咨询检索
- `rag_major_search`：专业咨询检索
- `chat`：闲聊处理
- `generate`：统一回答生成
- `web_search`：网络检索补充
- `return_answer`：返回最终答案


同时包含两类关键条件边：
- 问题路由：识别问题属于课程咨询、专业咨询还是闲聊
- 回答判断：判断生成结果是否可用，必要时转入网络搜索
---

## 项目目录结构
以下为项目的核心结构概览：

```text
A4-pbl/
├─ frontend/                 # React 前端项目
│  ├─ src/
│  │  ├─ components/         # 通用组件
│  │  ├─ pages/chat/         # 聊天页面、侧边栏、上传组件
│  │  ├─ App.jsx
│  │  └─ main.jsx
│  └─ package.json
├─ backend/                  # FastAPI 后端项目
│  ├─ graph/                 # LangGraph 工作流
│  │  ├─ chain/              # 提示链与判断链
│  │  ├─ edge/               # 条件边逻辑
│  │  ├─ node/               # 工作流节点
│  │  ├─ state.py            # 图状态定义
│  │  └─ work_flow.py        # 工作流编排入口
│  ├─ tools/
│  │  ├─ rag/                # RAG 相关工具、Milvus、PDF 处理
│  │  └─ models.py           # 模型与 embedding 初始化
│  ├─ services/              # 历史消息读写服务
│  ├─ db/                    # SQLite 初始化
│  ├─ utils/                 # 环境变量、日志、文档格式化等
│  ├─ dto.py                 # 请求/响应数据模型
│  ├─ main.py                # FastAPI 启动入口
│  ├─ requirements.txt
│  └─ .env                   # 环境变量配置
└─ README.md
```
---

## 后端接口说明
### 1. 聊天接口
**POST** `/chat`

请求体：
```json
{
  "content": "请介绍一下软件工程专业"
}
```

返回结果：
- 返回当前轮次的两条消息：
  - 用户消息
  - AI 回复

### 2. 历史会话列表
**GET** `/history`
返回按时间分组的会话摘要，用于前端侧边栏展示。

### 3. 历史会话详情
**GET** `/history/{message_id}`
根据某条用户消息 `id` 获取对应会话内容。
### 4. 文档上传接口
**POST** `/upload`

表单字段：
- `file`：PDF 文件
- `collection_name`：知识库集合名称
  - `t_course`
  - `t_major`

当前限制：
- 仅支持 `PDF`
- 前端限制文件大小不超过 `2MB`
---


## 数据存储设计
### 1. 向量数据库
项目使用 `Milvus` 存储知识库文档，支持：
- 稠密向量检索
- 稀疏向量检索（BM25）
- 混合检索

当前集合字段设计中包含：
- `text`
- `category`
- `source`
- `filename`
- `filetype`
- `last_modified`
- `sparse`
- `dense`

### 2. 聊天历史数据库
项目使用 `SQLite` 保存会话数据，主要字段包括：
- `id`
- `user_id`
- `role`
- `content`
- `created_at`
---


### 2. 聊天历史数据库
项目使用 `SQLite` 保存会话数据，主要字段包括：
- `id`
- `user_id`
- `role`
- `content`
- `created_at`
---

## 环境变量说明
后端通过 `backend/.env` 加载环境变量。根据当前代码，主要配置项包括：
```env
MILVUS_URI=
QWEN3_API_KEY=
QWEN3_API_URL=
QWEN3_MODEL=
QWEN3_MODEL_TEMPERATURE=
QWEN3_TIMEOUT=
QWEN3_MAX_RETRIES=
QWEN3_EMBEDDING_MODEL=
UNSTRUCTURED_API_URL=
UNSTRUCTURED_API_KEY=
TAVILY_API_KEY=
SQL_DB_PATH=
```

建议根据本地或服务器环境正确填写以上内容。

---
## 本地运行方式
### 1. 启动前端

```bash
cd frontend
npm install
npm run dev
```

默认开发地址通常为：
- `http://127.0.0.1:5173`
- `http://localhost:5173`

### 2. 启动后端

进入后端目录：

```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```
### 3. 初始化数据库
如果需要初始化本地聊天历史库，可执行：
```bash
cd backend
python db/create_db.py
```

### 4. 准备依赖服务
在运行完整功能前，还需要准备：
- 可用的 `Milvus` 服务
- 可用的大模型接口配置
- 可用的向量 embedding 配置
- 可用的 `Tavily` 搜索配置
- 如需文档解析能力，还需要可用的 `Unstructured` 服务配置
---

## 项目亮点
### 1. 技术栈覆盖面广
项目同时整合了前端、后端、向量数据库、大模型编排、文档解析、网络搜索等多类技术，是一次非常好的综合练习。
### 2. 具备完整的 AI 应用链路
从文档上传、知识入库、意图识别、RAG 检索、回答生成，到历史消息保存与展示，项目已经具备较完整的 AI 应用闭环。
### 3. 使用 LangGraph 编排业务流程
相较于简单串联调用，`LangGraph` 更适合描述带有分支判断、重试、回退与多节点处理的问答流程，体现了较好的工程化思路。
### 4. 支持混合检索
项目结合了稠密向量与 BM25 稀疏检索，增强了知识检索的准确性与可用性。

---

## 总结
`A4-pbl` 是一个具有较强练习价值的智能问答项目。它不仅实现了一个基础可用的课程/专业咨询助手，也体现了当前 AI 应用开发中的关键能力组合：
- 前端交互构建
- FastAPI 接口开发
- LangGraph 工作流编排
- Milvus 向量检索
- RAG 问答增强
- 文档解析与知识入库
- 历史对话持久化

对于希望练习“AI + 全栈 + 检索增强生成”方向开发的学习者来说，这是一个很好的实践项目。

