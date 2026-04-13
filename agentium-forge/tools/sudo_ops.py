import os
import shutil
from pathlib import Path
from langchain_core.tools import tool
from config import TARGET_DIR, STAGING_DIR
from tools.file_ops import validate_path

@tool
def stage_deletion(filename_or_pattern: str) -> str:
    """Searches for a file recursively in the project and stages it for deletion."""
    target = Path(TARGET_DIR)
    staging = Path(STAGING_DIR)
    
    try:
        staging.mkdir(parents=True, exist_ok=True)
    except:
        pass
        
    # Search for the file in all subdirectories
    matches = list(target.rglob(filename_or_pattern))
    # Filter out the .staged directory to prevent accidental draft deletion
    matches = [m for m in matches if ".staged" not in m.parts] 
    
    if not matches:
        return f"Warning: Could not find '{filename_or_pattern}' anywhere in the project."
        
    deletions_file = staging / ".deletions"
    found_paths = []
    
    # Write exact paths to the manifest file
    with open(deletions_file, "a") as f:
        for match in matches:
            rel_path = str(match.relative_to(target))
            f.write(rel_path + "\n")
            found_paths.append(rel_path)
            
    return f"Found and staged for deletion: {', '.join(found_paths)}"

@tool
def delete_file(file_path: str) -> str:
    """Deletes a file or directory specifically from the .staged environment."""
    try:
        safe_path = validate_path(file_path)
        if os.path.isfile(safe_path):
            os.remove(safe_path)
        elif os.path.isdir(safe_path):
            shutil.rmtree(safe_path)
        else:
            return f"Error: {file_path} not found in staging."
        return f"Successfully deleted {file_path} from staging."
    except Exception as e:
        return f"Error deleting file: {str(e)}"

@tool
def sudo_delete_file(file_path: str) -> str:
    """SUDO COMMAND: Deletes a file directly from the PRODUCTION target directory. Bypasses staging."""
    try:
        abs_path = os.path.abspath(os.path.join(TARGET_DIR, file_path.strip().lstrip('./\\')))
        
        if not abs_path.startswith(TARGET_DIR):
            return "Security Block: Path out of bounds."
            
        if os.path.isfile(abs_path):
            os.remove(abs_path)
            return f"SUDO SUCCESS: Permanently deleted file {file_path} from production."
        elif os.path.isdir(abs_path):
            shutil.rmtree(abs_path)
            return f"SUDO SUCCESS: Permanently deleted directory {file_path} from production."
        else:
            return f"Not found in production: {file_path}"
    except Exception as e:
        return f"SUDO ERROR: {str(e)}"