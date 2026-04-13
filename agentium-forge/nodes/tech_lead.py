import json
from langchain_core.messages import SystemMessage, HumanMessage
from config import llm
from core.state import ForgeState
from agents.prompts import get_agent_prompt

def tech_lead_node(state: ForgeState):
    """Analyzes the raw prompt and outputs a structured JSON execution plan."""
    print("\n" + "="*50)
    print("[Tech Lead] Analyzing Requirements and Architecting Plan...")
    
    prompt = get_agent_prompt("TechLead")
    
    feedback = ""
    messages = state.get("messages", [])
    if messages and "Manager Feedback:" in getattr(messages[-1], 'content', ''):
        feedback = f"\n\nMANAGER FEEDBACK ON PREVIOUS PLAN:\n{messages[-1].content}"

    system_msg = SystemMessage(content=prompt + feedback)
    user_msg = HumanMessage(content=f"Manager Request: {state['prompt']}")
    
    response = llm.invoke([system_msg, user_msg])
    content = response.content
    
    try:
        json_str = content[content.find('['):content.rfind(']')+1]
        plan = json.loads(json_str)
    except Exception as e:
        print(f"Warning: TechLead output format invalid. Fallback to single task. Error: {e}")
        plan = [{"step_number": 1, "task_description": state['prompt'], "assigned_role": "DevOps"}]

    return {"work_plan": plan, "messages": [response], "current_agent": "TechLead"}