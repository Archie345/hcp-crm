from fastapi import APIRouter
from pydantic import BaseModel
from langchain_core.messages import HumanMessage
from app.agent.graph import agent_graph

router = APIRouter()


class ChatIn(BaseModel):
    session_id: str
    message: str


@router.post("")
def chat(payload: ChatIn):
    config = {"configurable": {"thread_id": payload.session_id}}
    result = agent_graph.invoke({"messages": [HumanMessage(content=payload.message)]}, config)
    last_message = result["messages"][-1]
    return {"reply": last_message.content}
