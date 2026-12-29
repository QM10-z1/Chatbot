import json
from types import SimpleNamespace
from unittest.mock import MagicMock

import app.agent as agent_module


def _tool_call_response(name, arguments, call_id="call_1"):
    call = SimpleNamespace(
        id=call_id,
        function=SimpleNamespace(
            name=name,
            arguments=json.dumps(arguments, ensure_ascii=False),
        ),
    )
    message = SimpleNamespace(content=None, tool_calls=[call])
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def _text_response(text):
    message = SimpleNamespace(content=text, tool_calls=None)
    return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def test_agent_loop_calls_search_and_returns_final_answer(monkeypatch):
    """模型第一次返回 tool_calls，第二次返回最终回答"""
    fake_client = MagicMock()
    fake_client.chat.completions.create.side_effect = [
        _tool_call_response("search_web", {"query": "DeepSeek", "count": 2}),
        _text_response("这是基于搜索的回答"),
    ]
    called = []

    def fake_search(query, count=3):
        called.append((query, count))
        return [
            {"title": "A", "url": "https://a.com", "summary": "a"},
            {"title": "B", "url": "https://b.com", "summary": "b"},
        ]

    monkeypatch.setattr(agent_module, "client", fake_client)
    monkeypatch.setitem(agent_module.TOOL_HANDLERS, "search_web", fake_search)

    reply, steps, sources = agent_module.run_agent("最近有啥新模型？")

    assert reply == "这是基于搜索的回答"
    assert called == [("DeepSeek", 2)]
    assert steps == [{"type": "search", "query": "DeepSeek", "count": 2}]
    assert [s["url"] for s in sources] == ["https://a.com", "https://b.com"]
    assert fake_client.chat.completions.create.call_count == 2


def test_agent_returns_direct_answer_without_tool(monkeypatch):
    fake_client = MagicMock()
    fake_client.chat.completions.create.return_value = _text_response("直接回答")
    monkeypatch.setattr(agent_module, "client", fake_client)

    reply, steps, sources = agent_module.run_agent("你好")

    assert reply == "直接回答"
    assert steps == []
    assert sources == []
    assert fake_client.chat.completions.create.call_count == 1


def test_agent_loop_stops_at_max_steps(monkeypatch):
    fake_client = MagicMock()
    fake_client.chat.completions.create.side_effect = [
        _tool_call_response("search_web", {"query": "x"}),
        _tool_call_response("search_web", {"query": "y"}),
        _text_response("兜底回答"),
    ]
    monkeypatch.setattr(agent_module, "client", fake_client)
    monkeypatch.setitem(
        agent_module.TOOL_HANDLERS, "search_web", lambda query, count=3: []
    )

    reply, steps, sources = agent_module.run_agent("问题", max_steps=2)

    assert reply == "兜底回答"
    assert len(steps) == 2
    assert fake_client.chat.completions.create.call_count == 3
    last_call = fake_client.chat.completions.create.call_args_list[-1]
    assert "tools" not in last_call.kwargs


def test_search_web_failure_returns_fallback(monkeypatch):
    def boom(*args, **kwargs):
        raise RuntimeError("network down")

    monkeypatch.setattr(agent_module.requests, "post", boom)

    results = agent_module.search_web("测试查询")

    assert results[0]["title"] == "搜索失败"
    assert results[0]["url"] == ""
    assert "RuntimeError" in results[0]["summary"]


def test_agent_route_returns_steps_and_sources(client, monkeypatch):
    """路由层返回正确结构，首条消息的自动命名会落库"""
    mock_reply = "这是基于搜索的回答"
    mock_steps = [{"type": "search", "query": "DeepSeek", "count": 1}]
    mock_sources = [{"title": "T", "url": "http://a.com"}]

    monkeypatch.setattr(
        "app.routers.agent.run_agent",
        lambda q, h: (mock_reply, mock_steps, mock_sources)
    )

    res = client.post("/agent", json={"session_id": "u1", "message": "最近有啥新模型？"})
    assert res.status_code == 200
    data = res.json()
    assert data["reply"] == mock_reply
    assert data["steps"] == mock_steps
    assert data["sources"] == mock_sources
    assert data["session_id"] == "标题最近有啥"

    messages = client.get("/sessions/标题最近有啥/messages").json()["messages"]
    assert messages[-1]["content"] == mock_reply


def test_agent_route_failure_returns_502_without_saving_messages(client, monkeypatch):
    """Agent 失败时应返回 502，且不能留下半轮对话"""

    def fail(question, history):
        raise RuntimeError("模型挂了")

    monkeypatch.setattr("app.routers.agent.run_agent", fail)

    res = client.post("/agent", json={"session_id": "u-fail", "message": "你好"})
    assert res.status_code == 502

    messages = client.get("/sessions/u-fail/messages").json()["messages"]
    assert messages == []
