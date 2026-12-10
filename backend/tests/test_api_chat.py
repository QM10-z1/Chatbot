def test_same_session_continuous(client):
    r1 = client.post("/chat", json={"session_id": "u1", "message": "你好"})
    assert r1.status_code == 200
    assert r1.json()["reply"] == "echo:你好"

    r2 = client.post("/chat", json={"session_id": "u1", "message": "再见"})
    assert r2.status_code == 200
    assert r2.json()["reply"] == "echo:再见"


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