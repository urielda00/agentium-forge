import sqlite3
import uuid
from langgraph.checkpoint.sqlite import SqliteSaver
from core.graph import build_workflow
from utils.db import init_forge_db

def main():
    # Initialize the database schema
    init_forge_db()
    
    # Build and compile the state graph
    workflow = build_workflow()
    conn = sqlite3.connect("forge_graph_state.db", check_same_thread=False)
    app = workflow.compile(checkpointer=SqliteSaver(conn))
    
    print("\n==================================================")
    print(" AGENTIUM-FORGE READY ")
    print("==================================================")
    
    while True:
        user_task = input("\nManager (You): Define the new feature/task:\n> ")
        if user_task.lower() in ['exit', 'quit']: 
            break
        if not user_task.strip(): 
            continue
            
        job_id = "job-" + str(uuid.uuid4())[:8]
        initial_state = {
            "job_id": job_id, 
            "prompt": user_task, 
            "messages": [],
            "current_agent": "None", 
            "next_agent": None, 
            "status": "planning",
            "work_plan": [], 
            "current_task_index": 0, 
            "qa_loop_count": 0,
            "total_tokens": 0, 
            "total_cost_usd": 0.0, 
            "has_errors": False,
            "is_sudo_mode": False
        }
        
        # Execute the workflow
        app.invoke(initial_state, config={"configurable": {"thread_id": job_id}})
        
    conn.close()

if __name__ == "__main__":
    main()