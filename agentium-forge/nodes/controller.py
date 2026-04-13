from langchain_core.messages import SystemMessage
from core.state import ForgeState

def controller_node(state: ForgeState):
    """Industrial Orchestrator: Routes tasks and handles Sudo bypass."""
    plan = state.get("work_plan", [])
    idx = state.get("current_task_index", 0)
    
    if idx >= len(plan):
        print("\nAll tasks in the execution plan are completed!")
        return {"next_agent": "Reporter", "current_agent": "Controller"}

    current_task = plan[idx]
    role = current_task.get("assigned_role", "DevOps")
    
    messages = state.get("messages", [])
    last_msg = messages[-1].content.upper() if messages else ""

    print(f"\n--- [Controller] Managing Step {idx+1}/{len(plan)}: {role} ---")

    if state.get("is_sudo_mode") and state.get("current_agent") == role:
        print(f"SUDO MODE: Task executed. Bypassing QA. Advancing step.")
        # Flush message to prevent skip-loops
        advance_msg = SystemMessage(content=f"System: Step {idx+1} completed via SUDO. Moving to next.")
        return {"current_task_index": idx + 1, "next_agent": "Controller", "messages": [advance_msg]}

    if "[STATUS: APPROVED]" in last_msg:
        print(f"Step {idx+1} Verified by QA. Advancing to next step.")
        # --- BUG FIX: Flush the last message so the next step doesn't auto-approve ---
        next_step_desc = f"Proceeding to Step {idx+2}." if idx + 1 < len(plan) else "All steps done."
        advance_msg = SystemMessage(content=f"System: Step {idx+1} approved by QA. {next_step_desc}")
        
        return {
            "current_task_index": idx + 1, 
            "next_agent": "Controller", 
            "qa_loop_count": 0, 
            "messages": [advance_msg]
        }

    elif "[STATUS: REJECTED]" in last_msg:
        loops = state.get("qa_loop_count", 0) + 1
        if loops >= 3:
            print("CRITICAL: Infinite Loop Detected. Forcing Manager Review.")
            return {"next_agent": "Reporter", "qa_loop_count": 0}
        print(f"QA Rejected. Sending back to {role} (Attempt {loops}/3).")
        return {"next_agent": role, "qa_loop_count": loops}

    elif state.get("current_agent") == role:
        return {"next_agent": "QA"}
    
    else:
        return {"next_agent": role}