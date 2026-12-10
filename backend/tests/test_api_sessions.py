def test_list_sessions_and_messages(client):
    res = client.post("/chat", json={"session_id": "u1", "message": "hi"})
    new_id = res.json()["session_id"]
    
    sessions = client.get("/sessions").json()["sessions"]
    assert new_id in sessions

    msgs = client.get(f"/sessions/{new_id}/messages").json()["messages"]
    assert len(msgs) == 2


def test_delete_clears_history(client):
    res = client.post("/chat", json={"session_id": "u1", "message": "hi"})
    new_id = res.json()["session_id"]
    
    d = client.delete(f"/sessions/{new_id}")
    assert d.status_code == 200

    r = client.get(f"/sessions/{new_id}/messages")
    assert r.status_code == 404


def test_nonexistent_session_404(client):
    assert client.get("/sessions/nope/messages").status_code == 404
    assert client.delete("/sessions/nope").status_code == 404