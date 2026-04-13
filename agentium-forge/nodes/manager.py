from langchain_core.messages import HumanMessage
from core.state import ForgeState
from config import MANAGER_PASSWORD

def manager_approval_node(state: ForgeState):
    """Gatekeeper: Displays the plan. Requires Password for destructive tasks."""
    print("\n" + "="*50)
    print("ARCHITECTURE AND EXECUTION PLAN")
    plan = state.get("work_plan", [])
    
    is_destructive = any(
        word in step.get("task_description", "").lower() 
        for step in plan for word in ["delete", "remove", "clear"]
    )
    
    for step in plan:
        print(f"  Step {step.get('step_number')}: [{step.get('assigned_role')}] -> {step.get('task_description')}")
    print("="*50)
    
    if is_destructive:
        print("\nWARNING: Plan contains DESTRUCTIVE actions (Direct Production Deletion).")
        user_input = input("Manager: Enter SUDO PASSWORD to authorize (or 'n' for safe Staged Deletion):\n> ")
        
        if user_input == MANAGER_PASSWORD:
            print("SUDO ACCESSED. Bypassing QA. Executing directly on production.")
            return {"status": "executing", "current_task_index": 0, "qa_loop_count": 0, "is_sudo_mode": True}
        elif user_input.lower() == 'n':
            print("Safe Mode Engaged. Falling back to Staged Deletions.")
            return {"status": "executing", "current_task_index": 0, "qa_loop_count": 0, "is_sudo_mode": False}
        else:
            print("Authentication Failed. Aborting execution.")
            return {"status": "rejected", "next_agent": "END"}
    else:
        user_input = input("\nManager: Approve this plan? (y/n) or type feedback:\n> ")
        if user_input.lower() == 'y':
            print("Plan Approved. Initializing Execution Loop...")
            return {"status": "executing", "current_task_index": 0, "qa_loop_count": 0, "is_sudo_mode": False}
        elif user_input.lower() == 'n':
            print("Execution Aborted by Manager.")
            return {"status": "rejected", "next_agent": "END"}
        else:
            print("Sending feedback back to Tech Lead...")
            msg = HumanMessage(content=f"Manager Feedback: {user_input}")
            return {"messages": [msg], "status": "planning"}