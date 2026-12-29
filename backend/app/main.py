from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app import store
from app.routers import agent, chat, sessions, study


BASE_DIR = Path(__file__).resolve().parents[2]
DIST_DIR = (BASE_DIR / "frontend" / "dist").resolve()
LEGACY_STATIC_DIR = Path(__file__).parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI):
    store.init_db()
    yield


app = FastAPI(title="Chatbot API", lifespan=lifespan)

app.include_router(chat.router)
app.include_router(sessions.router)
app.include_router(study.router)
app.include_router(agent.router)


# 生产态：托管 Vue 构建产物，并在前端路由上回退到 index.html。
if (DIST_DIR / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=DIST_DIR / "assets"), name="assets")


@app.get("/{full_path:path}", include_in_schema=False)
def frontend_fallback(full_path: str):
    """静态资源存在就直接返回，否则返回 SPA 的 index.html。"""
    if full_path:
        candidate = (DIST_DIR / full_path).resolve()
        if DIST_DIR in candidate.parents and candidate.is_file():
            return FileResponse(candidate)

    index_file = DIST_DIR / "index.html"
    if index_file.is_file():
        return FileResponse(index_file)

    legacy_index = LEGACY_STATIC_DIR / "index.html"
    if legacy_index.is_file():
        return FileResponse(legacy_index)

    raise HTTPException(
        status_code=404,
        detail="前端页面尚未构建，请先在 frontend 目录执行 npm run build",
    )
