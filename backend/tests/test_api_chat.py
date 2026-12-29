def test_same_session_continuous(client, monkeypatch):
    seen = []

    def fake_model(messages):
        seen.append([m["content"] for m in messages])
        return f"echo:{messages[-1]['content']}"

    monkeypatch.setattr("app.routers.chat.call_model", fake_model)

    r1 = client.post("/chat", json={"session_id": "u1", "message": "你好"})
    assert r1.status_code == 200
    sid = r1.json()["session_id"]
    assert r1.json()["reply"] == "echo:你好"

    r2 = client.post("/chat", json={"session_id": sid, "message": "再见"})
    assert r2.status_code == 200
    assert r2.json()["reply"] == "echo:再见"

    # 第二次请求应携带上一轮的完整历史
    assert seen[1] == ["你好", "echo:你好", "再见"]


def test_first_message_auto_renames_session(client):
    res = client.post("/chat", json={"session_id": "u1", "message": "你好世界"})
    assert res.status_code == 200
    data = res.json()
    assert data["new_title"] == "标题你好世界"
    assert data["session_id"] == "标题你好世界"
    assert "标题你好世界" in client.get("/sessions").json()["sessions"]

    msgs = client.get("/sessions/标题你好世界/messages").json()["messages"]
    assert [m["content"] for m in msgs] == ["你好世界", "echo:你好世界"]


def test_different_sessions_isolated(client):
    # 发请求，并拿到后端返回的新 ID（因为自动改名了）
    res1 = client.post("/chat", json={"session_id": "u1", "message": "A"})
    id1 = res1.json()["session_id"] # 拿到改名后的真实 ID
    
    res2 = client.post("/chat", json={"session_id": "u2", "message": "B"})
    id2 = res2.json()["session_id"]

    # 用新 ID 去查
    m1 = client.get(f"/sessions/{id1}/messages").json()["messages"]
    m2 = client.get(f"/sessions/{id2}/messages").json()["messages"]
    
    assert m1[0]["content"] == "A"
    assert m2[0]["content"] == "B"
    assert id1 != id2


def test_study_feature(client):
    r = client.post("/study/correct", json={"text": "He go to school."})
    assert r.status_code == 200
    assert "feedback" in r.json()


def test_empty_message_rejected(client):
    r = client.post("/chat", json={"session_id": "u1", "message": "   "})
    assert r.status_code == 400
