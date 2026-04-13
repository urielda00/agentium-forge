import os
from langchain_core.tools import tool
from config import TARGET_DIR, STAGING_DIR

def validate_path(file_path: str, use_staging=True) -> str:
    """Ensures paths stay within the allowed boundaries and prevents nested staging."""
    clean_path = file_path.strip().lstrip('./\\')
    
    if clean_path.startswith(".staged/"):
        clean_path = clean_path[8:] 
    elif clean_path.startswith("staged/"):
        clean_path = clean_path[7:]
    elif clean_path == ".staged" or clean_path == "staged":
        clean_path = "" 
        
    root = STAGING_DIR if use_staging else TARGET_DIR
    
    try:
        if not os.path.exists(STAGING_DIR):
            os.makedirs(STAGING_DIR, mode=0o777, exist_ok=True)
    except Exception as e:
        print(f"Critical error: Could not create staging dir: {e}")
        
    abs_path = os.path.abspath(os.path.join(root, clean_path))
    
    if not abs_path.startswith(root):
        raise PermissionError(f"Security Block: Access denied to {abs_path}")
        
    return abs_path

@tool
def read_file(file_path: str) -> str:
    """Reads from .staged if exists, otherwise from base target."""
    try:
        staged_path = os.path.join(STAGING_DIR, file_path)
        path_to_read = staged_path if os.path.exists(staged_path) else os.path.join(TARGET_DIR, file_path)
        
        if not os.path.exists(path_to_read):
            return f"Error: File {file_path} not found."
            
        with open(path_to_read, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error reading: {str(e)}"

@tool
def write_file(file_path: str, content: str) -> str:
    """Stages a file change in the .staged directory."""
    try:
        safe_path = validate_path(file_path)
        os.makedirs(os.path.dirname(safe_path), exist_ok=True)
        with open(safe_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"Successfully staged changes for {file_path} in draft mode."
    except Exception as e:
        return f"Error staging file: {str(e)}"

@tool
def list_files(directory_path: str = ".") -> str:
    """Lists files from both staging and target to show the 'merged' state."""
    try:
        safe_path = validate_path(directory_path)
        items = os.listdir(safe_path) if os.path.exists(safe_path) else os.listdir(os.path.join(TARGET_DIR, directory_path))
        return "\n".join(items) if items else "Directory is empty."
    except Exception as e:
        return f"Error listing files: {str(e)}"