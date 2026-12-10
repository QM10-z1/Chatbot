from pydantic import BaseModel
from typing import List, Dict, Any

class AgentRequest(BaseModel):
    session_id: str
    message: str

class AgentSource(BaseModel):
    title: str
    url: str

class AgentResponse(BaseModel):
    session_id: str
    reply: str
    steps: List[Dict[str, Any]]
    sources: List[AgentSource]
    new_title: str | None = None  # <--- 加上这一行