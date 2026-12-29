from fastapi import APIRouter, HTTPException
from app.schemas.agent import AgentRequest, AgentResponse
from app import store
from app.agent import run_agent
from app.services.session import ensure_session_title

router = APIRouter(tags=["Agent"])

@router.post("/agent", response_model=AgentResponse)
def agent_chat(req: AgentRequest):
    if not req.message or req.message.strip() == "":
        raise HTTPException(status_code=400, detail="message 不能为空")
    
    history = store.get_or_create_session(req.session_id)

    try:
        reply, steps, sources = run_agent(req.message, history)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Agent 调用失败：{str(e)}")

    # Agent 成功后再生成标题并改名，并把对话存到最终 session_id 下
    final_id, new_title = ensure_session_title(req.session_id, history, req.message)
    store.append_chat_turn(final_id, req.message, reply)

    return AgentResponse(
        session_id=final_id,
        reply=reply,
        steps=steps,
        sources=sources,
        new_title=new_title,
    )
