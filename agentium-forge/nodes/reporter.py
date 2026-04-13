import os
from core.state import ForgeState
from config import STAGING_DIR
from utils.staging import apply_staged_changes, discard_staged_changes
from utils.db import log_to_db

def reporter_node(state: ForgeState):
    """Final Deployment Gate - Handles SUDO, Modifications, and Staged Deletions."""
    print("\n" + "="*50)
    
    if state.get("is_sudo_mode"):
        print("SUDO EXECUTION COMPLETE")
        print("  Actions were applied directly to production (Zone B).")
        print("  Bypassed standard staging deployment.")
        print("="*50)
        status = "completed"
        log_to_db("UPDATE master_jobs SET status=? WHERE job_id=?", (status, state['job_id']))
        return {"status": status}

    print("DEPLOYMENT REVIEW (STAGING TO PRODUCTION)")
    
    found_changes = False
    
    if os.path.exists(STAGING_DIR):
        for root, _, filenames in os.walk(STAGING_DIR):
            for f in filenames:
                if f == ".deletions": continue 
                rel = os.path.relpath(os.path.join(root, f), STAGING_DIR)
                print(f"  [STAGED NEW/MODIFIED] {rel}")
                found_changes = True

    deletions_path = os.path.join(STAGING_DIR, ".deletions")
    if os.path.exists(deletions_path):
        with open(deletions_path, "r") as f:
            lines = f.readlines()
            if lines:
                print("\n  [MARKED FOR DELETION]:")
                for line in set(lines):
                    print(f"      {line.strip()}")
                found_changes = True
                
    if not found_changes:
        print("  No files modified or deleted in this run.")
        
    print("="*50)
    
    user_input = input("\nManager: Deploy these changes to Zone B? (y/n): ")
    
    if user_input.lower() == 'y':
        apply_staged_changes()
        print("Deployed successfully.")
        status = "completed"
    else:
        discard_staged_changes()
        print("Deployment cancelled. Staging cleared.")
        status = "rejected"
        
    log_to_db("UPDATE master_jobs SET status=? WHERE job_id=?", (status, state['job_id']))
    return {"status": status}