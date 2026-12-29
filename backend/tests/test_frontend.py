def test_index_html_served(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    # 确保页面不包含敏感信息
    assert "sk-" not in response.text


def test_spa_fallback_serves_html(client):
    """刷新前端深链（如 /chat/u1）不能 404"""
    response = client.get("/chat/any-session-id")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
