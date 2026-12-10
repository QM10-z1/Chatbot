from fastapi import APIRouter, HTTPException
from app.schemas.agent import AgentRequest, AgentResponse
from app import store
from app.agent import run_agent, generate_session_title

router = APIRouter(tags=["Agent"])

@router.post("/agent", response_model=AgentResponse)
def agent_chat(req: AgentRequest):
    if not req.message or req.message.strip() == "":
        raise HTTPException(status_code=400, detail="message 不能为空")
    
    # 1. 获取历史
    history = store.get_or_create_session(req.session_id)
    
    # 2. 【新增】判断是不是新会话的第一句话
    is_first_message = len(history) == 0
    new_title = None
    if is_first_message:
        # 调用模型生成一个简短标题
        new_title = generate_session_title(req.message)
    
    try:
        # 3. 运行 Agent
        reply, steps, sources = run_agent(req.message, history)
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Agent 调用失败：{str(e)}")
    
    # 4. 保存对话
    store.append_chat_turn(req.session_id, req.message, reply)
    
    # 5. 【新增】把 new_title 加到返回结果里
    return AgentResponse(
        session_id=req.session_id,
        reply=reply,
        steps=steps,
        sources=sources,
        new_title=new_title  # <--- 别忘了在 Schemas 里也加上这个字段
    )