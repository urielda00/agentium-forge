from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
from core.state import ForgeState
from nodes.tech_lead import tech_lead_node
from nodes.manager import manager_approval_node
from nodes.controller import controller_node
from nodes.worker import worker_node, forge_tools
from nodes.reporter import reporter_node

def route_planning(state: ForgeState):
    status = state.get("status")
    if status == "executing": return "controller"
    if status == "planning": return "tech_lead"
    return END

def route_controller(state: ForgeState):
    next_node = state.get("next_agent")
    if next_node == "Reporter": return "reporter"
    if next_node == "Controller": return "controller"
    return "worker"

def route_worker(state: ForgeState):
    messages = state.get("messages", [])
    if messages and getattr(messages[-1], 'tool_calls', None): return "tools"
    return "controller"

def build_workflow():
    """Constructs the state graph workflow."""
    workflow = StateGraph(ForgeState)

    workflow.add_node("tech_lead", tech_lead_node)
    workflow.add_node("manager_approval", manager_approval_node)
    workflow.add_node("controller", controller_node)
    workflow.add_node("worker", worker_node)
    workflow.add_node("tools", ToolNode(forge_tools))
    workflow.add_node("reporter", reporter_node)

    workflow.set_entry_point("tech_lead")
    workflow.add_conditional_edges("tech_lead", lambda x: "manager_approval")
    workflow.add_conditional_edges("manager_approval", route_planning, {"controller": "controller", "tech_lead": "tech_lead", END: END})
    workflow.add_conditional_edges("controller", route_controller, {"reporter": "reporter", "controller": "controller", "worker": "worker"})
    workflow.add_conditional_edges("worker", route_worker, {"tools": "tools", "controller": "controller"})
    workflow.add_edge("tools", "worker")
    workflow.add_edge("reporter", END)
    
    return workflow