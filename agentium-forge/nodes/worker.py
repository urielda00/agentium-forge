from langchain_core.messages import SystemMessage
from core.state import ForgeState
from config import llm
from agents.prompts import get_agent_prompt
from tools.file_ops import read_file, write_file, list_files
from tools.execution import run_command
from tools.sudo_ops import sudo_delete_file, stage_deletion, delete_file

forge_tools = [read_file, write_file, list_files, run_command, sudo_delete_file, stage_deletion, delete_file]

def worker_node(state: ForgeState):
    """Isolated Execution: Worker gets ONLY the context of the current sub-task."""
    agent_role = state.get("next_agent")
    plan = state.get("work_plan", [])
    idx = state.get("current_task_index", 0)
    
    current_task = plan[idx] if idx < len(plan) else {}
    task_desc = current_task.get("task_description", state['prompt'])
    
    print(f"\n[{agent_role}] Executing Sub-Task {idx+1}...")
    
    agent_prompt = get_agent_prompt(agent_role)
    
    isolation_directive = f"\n\nCURRENT SUB-TASK OBJECTIVE:\n{task_desc}\n\nDo not worry about the whole project. Solve ONLY this objective."
    
    if state.get("is_sudo_mode"):
        isolation_directive += "\nCRITICAL SUDO OVERRIDE: You MUST use the `sudo_delete_file` tool IMMEDIATELY. DO NOT check if the files exist. DO NOT use list_files or read_file. Just execute sudo_delete_file on the targets and finish."
    else:
        isolation_directive += (
            "\nCRITICAL RULES:"
            "\n1. You MUST use the `write_file` tool to save your work. DO NOT just write code in plain text."
            "\n2. DO NOT add '.staged' or 'staged' to your file paths (e.g., use 'server.js', not '.staged/server.js'). The system handles staging automatically."
            "\n3. If your task is to delete files, use the `stage_deletion` tool."
        )
        
    system_msg = SystemMessage(content=agent_prompt + isolation_directive)
    
    messages = state.get("messages", [])
    
    agent_llm = llm.bind_tools(forge_tools)
    response = agent_llm.invoke([system_msg] + messages)
    
    if hasattr(response, 'tool_calls') and response.tool_calls:
        for tc in response.tool_calls:
            print(f"   Tool Call: {tc['name']}")
            
    return {"messages": [response], "current_agent": agent_role}