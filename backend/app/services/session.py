"""会话相关的业务编排：首条消息自动生成标题并尝试改名。"""

from app import store
from app.agent import generate_session_title


def ensure_session_title(
    session_id: str, history: list[dict], message: str
) -> tuple[str, str | None]:
    """首条消息时生成标题并尝试把会话改名为标题。

    返回 (最终 session_id, 新标题或 None)。
    改名失败（例如标题与已有会话重名）时保留原 session_id。
    """
    if history:
        return session_id, None

    new_title = generate_session_title(message)
    if (
        new_title
        and new_title != session_id
        and store.rename_session(session_id, new_title)
    ):
        return new_title, new_title

    return session_id, None
