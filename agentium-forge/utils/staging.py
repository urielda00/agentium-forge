import os
import shutil
from config import TARGET_DIR, STAGING_DIR

def apply_staged_changes():
    """Applies staged modifications and executes staged deletions."""
    if os.path.exists(STAGING_DIR):
        deletions_path = os.path.join(STAGING_DIR, ".deletions")
        if os.path.exists(deletions_path):
            with open(deletions_path, "r") as f:
                for line in f:
                    target_file = os.path.join(TARGET_DIR, line.strip())
                    if os.path.exists(target_file):
                        try:
                            if os.path.isdir(target_file):
                                shutil.rmtree(target_file)
                            else:
                                os.remove(target_file)
                        except Exception as e:
                            print(f"Warning: Could not delete {target_file}: {e}")
            os.remove(deletions_path)
            
        for item in os.listdir(STAGING_DIR):
            if item == ".deletions": continue
            s = os.path.join(STAGING_DIR, item)
            d = os.path.join(TARGET_DIR, item)
            try:
                if os.path.isdir(s):
                    if os.path.exists(d): shutil.rmtree(d)
                    shutil.copytree(s, d, copy_function=shutil.copy)
                else:
                    shutil.copy(s, d)
            except Exception:
                pass
                
        shutil.rmtree(STAGING_DIR)

def discard_staged_changes():
    """Discards all staged changes by removing the staging directory."""
    if os.path.exists(STAGING_DIR):
        shutil.rmtree(STAGING_DIR)