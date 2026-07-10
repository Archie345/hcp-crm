from langgraph.graph import StateGraph, END, MessagesState
from langgraph.prebuilt import ToolNode
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.messages import SystemMessage
from app.agent.tools.tools import ALL_TOOLS
from app.agent.llm import get_fast_llm

llm = get_fast_llm().bind_tools(ALL_TOOLS)

SYSTEM_PROMPT = """You are an AI assistant embedded in a pharma CRM for field reps.
You help log HCP interactions, edit them, fetch HCP profiles, suggest next best actions,
schedule follow-ups, and check compliance. Always confirm key details with the rep before
calling log_interaction or edit_interaction. Be concise."""


def call_model(state: MessagesState):
    messages = state["messages"]
    if not any(m.type == "system" for m in messages):
        messages = [SystemMessage(content=SYSTEM_PROMPT)] + messages
    response = llm.invoke(messages)
    return {"messages": [response]}


def should_continue(state: MessagesState):
    last = state["messages"][-1]
    return "tools" if getattr(last, "tool_calls", None) else END


workflow = StateGraph(MessagesState)
workflow.add_node("agent", call_model)
workflow.add_node("tools", ToolNode(ALL_TOOLS))
workflow.set_entry_point("agent")
workflow.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
workflow.add_edge("tools", "agent")

checkpointer = MemorySaver()
agent_graph = workflow.compile(checkpointer=checkpointer)
