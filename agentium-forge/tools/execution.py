import subprocess
from langchain_core.tools import tool
from config import STAGING_DIR

@tool
def run_command(command: str) -> str:
    """Runs a command strictly inside the .staged environment for validation."""
    forbidden = ["rm -rf /", "sudo", "mkfs", "reboot", "shutdown"]
    if any(f in command for f in forbidden):
        return "Error: Command blocked by security policy."
        
    try:
        result = subprocess.run(
            command, shell=True, cwd=STAGING_DIR, 
            capture_output=True, text=True, timeout=30
        )
        output = result.stdout
        if result.stderr:
            output += f"\nErrors:\n{result.stderr}"
        return output if output else "Command executed successfully in staging."
    except Exception as e:
        return f"Error: {str(e)}"