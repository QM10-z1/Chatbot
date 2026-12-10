def test_search_messages(client):
    # 发请求并收集真实的 ID
    id1 = client.post("/chat", json={"session_id": "u1", "message": "苹果真好吃"}).json()["session_id"]
    client.post("/chat", json={"session_id": id1, "message": "香蕉也不错"}) # 第二句不会改名，用 id1 发
    
    id2 = client.post("/chat", json={"session_id": "u2", "message": "苹果手机"}).json()["session_id"]

    # 1. 不传 keyword 返回全量
    res_all = client.get(f"/sessions/{id1}/messages")
    assert len(res_all.json()["messages"]) == 4

    # 2. 传 keyword
    res_kw = client.get(f"/sessions/{id1}/messages?keyword=苹果")
    msgs = res_kw.json()["messages"]
    assert len(msgs) == 2
    assert "苹果" in msgs[0]["content"]
    assert "香蕉" not in str(msgs)