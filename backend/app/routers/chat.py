from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from app import store
from app.llm import call_model, call_model_stream
from app.schemas.chat import ChatRequest, ChatResponse
from app.agent import generate_session_title 

router = APIRouter(tags=["Chat"])

@router.post("/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    if not req.message or req.message.strip() == "":
        raise HTTPException(status_code=400, detail="message 不能为空")
    
    history = store.get_or_create_session(req.session_id)
    is_first_message = len(history) == 0
    
    new_title = None
    final_id = req.session_id
    
    if is_first_message:
        new_title = generate_session_title(req.message)
        if new_title and new_title != req.session_id:
            # 尝试数据库改名，如果成功，final_id 就是新名字
            if store.rename_session(req.session_id, new_title):
                final_id = new_title
            else:
                new_title = None # 改名失败（比如重名了），作废

    messages_for_model = history + [{"role": "user", "content": req.message}]
    reply = call_model(messages_for_model)
    
    # 把对话存到【最终的 ID】下
    store.append_chat_turn(final_id, req.message, reply)
    
    # 返回给前端
    return ChatResponse(session_id=final_id, reply=reply, new_title=new_title)

@router.post("/chat/stream")
def chat_stream(req: ChatRequest):
    if not req.message or req.message.strip() == "":
        raise HTTPException(status_code=400, detail="message 不能为空")
    
    history = store.get_or_create_session(req.session_id)
    messages_for_model = history + [{"role": "user", "content": req.message}]

    def generator():
        full_reply = ""
        for chunk in call_model_stream(messages_for_model):
            full_reply += chunk
            yield chunk
        # 流式结束后，利用事务一次性存入
        store.append_chat_turn(req.session_id, req.message, full_reply)

    return StreamingResponse(generator(), media_type="text/plain")