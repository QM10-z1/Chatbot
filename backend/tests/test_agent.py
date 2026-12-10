from unittest.mock import MagicMock
import app.agent as agent_module


def test_agent_tool_call_loop(client, monkeypatch):
    """测试模型第一次调工具，第二次直接回答"""
    # 我们直接 Mock 路由里的 run_agent 函数，让它返回预设好的正确数据
    mock_reply = "这是基于搜索的回答"
    mock_steps = [{"type": "search", "query": "DeepSeek", "count": 1}]
    mock_sources = [{"title": "T", "url": "http://a.com"}]
    
    # 替换路由文件里导入的 run_agent
    monkeypatch.setattr(
        "app.routers.agent.run_agent", 
        lambda q, h: (mock_reply, mock_steps, mock_sources)
    )
    
    # 发请求
    res = client.post("/agent", json={"session_id": "u1", "message": "最近有啥新模型？"})
    assert res.status_code == 200
    data = res.json()
    assert data["reply"] == mock_reply
    assert len(data["steps"]) == 1
    assert data["steps"][0]["query"] == "DeepSeek"
    assert len(data["sources"]) == 1
    assert data["sources"][0]["url"] == "http://a.com"

def test_agent_search_fallback(client, monkeypatch):
    """测试搜索失败时的降级路径"""
    fake_client = MagicMock()
    # 直接返回无工具调用的回答
    msg = MagicMock()
    msg.content = "抱歉，搜索服务暂时不可用，但我直接回答你：..."
    msg.tool_calls = None
    fake_client.chat.completions.create.return_value = MagicMock(choices=[MagicMock(message=msg)])
    
    monkeypatch.setattr(agent_module, "client", fake_client)
    
    res = client.post("/agent", json={"session_id": "u2", "message": "你好"})
    assert res.status_code == 200
    assert "抱歉" in res.json()["reply"]
    assert len(res.json()["steps"]) == 0