import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import sessionmaker

# 测试不读取真实 Key；必须在导入 app 之前设置，满足 Settings 的必填校验
os.environ.setdefault("CHATBOT_API_KEY", "test-key")

from app import store
from app.core.config import get_settings
from app.main import app
import app.services.session as session_service


@pytest.fixture(autouse=True)
def clean_store(monkeypatch, tmp_path):
    db_file = tmp_path / "test.db"
    monkeypatch.setenv("CHATBOT_DB_URL", f"sqlite:///{db_file}")
    get_settings.cache_clear()

    from app.models import Base

    test_engine = store.build_engine(f"sqlite:///{db_file}")
    Base.metadata.create_all(bind=test_engine)

    store.engine = test_engine
    store.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

    yield

    get_settings.cache_clear()


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def fake_model(monkeypatch):
    def fake_call_model(messages):
        last_user = next(m for m in reversed(messages) if m["role"] == "user")
        return f"echo:{last_user['content']}"

    def fake_call_model_stream(messages):
        last_user = next(m for m in reversed(messages) if m["role"] == "user")
        for ch in f"echo:{last_user['content']}":
            yield ch

    def fake_generate_title(first_message):
        return "标题" + first_message[:4]

    monkeypatch.setattr("app.routers.chat.call_model", fake_call_model)
    monkeypatch.setattr("app.routers.chat.call_model_stream", fake_call_model_stream)
    monkeypatch.setattr("app.routers.study.call_model", fake_call_model)
    monkeypatch.setattr(session_service, "generate_session_title", fake_generate_title)
