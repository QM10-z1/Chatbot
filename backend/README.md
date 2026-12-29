# Chatbot FastAPI 服务

这是一个基于 FastAPI 和 OpenAI 兼容接口（如 DeepSeek）的对话机器人。后端支持普通对话、流式输出、会话管理、Agent 联网搜索和英语纠错；前端是 Vue 3 + Vue Router + Pinia 的单页应用，会话数据使用 SQLite + SQLAlchemy ORM 持久化。

**当前版本**：新增 Agent 工具循环（`search_web`）和 Vue 3 前端；FastAPI 会在 `frontend/dist` 存在时托管构建产物，并为 `/chat/:sessionId` 等前端路由提供 fallback。

## 环境准备与启动

1. 安装依赖：
   ```bash
   uv sync
   ```

2. 配置环境变量：
   - 复制 `.env.example` 文件并重命名为 `.env`（注意前面有个点）。
   - 在 `.env` 中填入你真实的 API Key：
     ```env
     CHATBOT_API_KEY=sk-你的真实api_key
     CHATBOT_BASE_URL=https://api.deepseek.com
     CHATBOT_MODEL=deepseek-chat
     CHATBOT_TEMPERATURE=0.7
     ```

3. 启动服务：
   ```bash
   uv run uvicorn app.main:app --reload
   ```

4. **开发态启动前端**：
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```
   打开 [http://127.0.0.1:5173](http://127.0.0.1:5173)，Vite 会把 `/api` 代理到 8000。

5. **生产态**：先执行 `cd frontend && npm run build`，再启动后端。FastAPI 会托管 `frontend/dist`，访问 [http://127.0.0.1:8000](http://127.0.0.1:8000)；刷新 `/chat/...` 不再 404。

6. **查看 API 文档**：如果需要调试接口，访问 [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)。
---

## 主要接口说明

### 1. 普通对话 `POST /chat`
传入会话 ID 和消息，返回模型的完整回复。相同 ID 的后续请求会携带之前的对话历史。

**请求示例：**
```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d '{"session_id":"u1","message":"你好，请记住我叫张三"}'
```

### 2. 流式对话 `POST /chat/stream`
请求体与普通对话相同。使用 `StreamingResponse` 边生成边返回，响应结束后会自动将完整回复保存到历史记录中。

**请求示例：**
```bash
curl -N -X POST http://127.0.0.1:8000/chat/stream \
  -H "Content-Type: application/json" \
  -d '{"session_id":"u1","message":"请写一首关于夏天的诗"}'
```

### 3. 会话管理
- **查看所有会话 ID**：`GET /sessions`
- **查看指定会话的消息记录**：`GET /sessions/{session_id}/messages`
- **清空（删除）指定会话**：`DELETE /sessions/{session_id}`

### 4. 学习功能：英语纠错 `POST /study/correct`
分析用户输入的英文，指出语法或用词错误，并给出修改建议。作为独立的 API 工具提供。

**请求示例：**
```bash
curl -X POST http://127.0.0.1:8000/study/correct \
  -H "Content-Type: application/json" \
  -d '{"text":"He go to school yesterday."}'
```

### 5. Agent 对话 `POST /agent`
请求体与普通对话相同：`{"session_id": "...", "message": "..."}`。返回 `reply`、`steps`（搜索步骤）、`sources`（来源链接）和 `new_title`。Agent 最多进行 5 轮工具调用；搜索失败会降级为直接回答。

### 6. Vue 前端
`frontend/` 是 Vue 3 SPA。开发态通过 5173 + `/api` 代理联调；生产态由 FastAPI 托管 `frontend/dist`，支持 `/chat/:sessionId` 深链刷新。


## 单元测试

本项目包含 24 条离线单元测试。测试过程通过 mock 模型实现，**不需要联网，也不需要真实 API Key**（`tests/conftest.py` 会设置测试用占位 Key）。数据库测试使用临时 SQLite 文件，**不依赖本地 `.env` 中的真实 Key，也不污染真实 `chat.db`**。

运行测试：
```bash
uv run pytest tests/ -v
```


## 数据库设计 (ER 图)

本项目使用 SQLite 存储数据，包含 `sessions`（会话表）和 `messages`（消息表），两者通过外键关联，并级联删除。

```mermaid
erDiagram
    SESSIONS {
        TEXT session_id PK "会话ID"
        TIMESTAMP created_at "创建时间"
    }
    MESSAGES {
        INTEGER id PK "消息ID"
        TEXT session_id FK "所属会话ID"
        TEXT role "角色 (user/assistant)"
        TEXT content "消息内容"
        TIMESTAMP created_at "创建时间"
    }
    SESSIONS ||--o{ MESSAGES : "包含"
```


## ORM 与 SQL 的对应关系

本项目使用 SQLAlchemy 2.x 的 ORM 进行数据库操作。例如，对于历史消息的关键词查询：

**ORM 查询写法：**
```python
stmt = (
    select(Message)
    .where(Message.session_id == session_id)
    .where(Message.content.contains(keyword))
    .order_by(Message.id.asc())
)
results = db.execute(stmt).scalars().all()
```

**等价的 SQL 语句：**
```sql
SELECT * FROM messages 
WHERE session_id = 'u1' 
  AND content LIKE '%苹果%' 
ORDER BY id ASC;
```

**两种写法的关系：**
SQLAlchemy ORM 将数据库表映射成了 Python 类，上述 ORM 查询最终会在底层被编译并执行等同于后者的 SQL 语句。使用 ORM 能提供类型安全、防 SQL 注入，且在切换数据库时无需重写语句。
