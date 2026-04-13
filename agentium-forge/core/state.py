from typing import TypedDict, Annotated, List, Optional, Dict, Any
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages

class ForgeState(TypedDict):
    job_id: str
    prompt: str
    messages: Annotated[List[AnyMessage], add_messages]
    
    current_agent: str
    next_agent: Optional[str]
    status: str
    
    work_plan: List[Dict[str, Any]]
    current_task_index: int
    
    total_cost_usd: float
    total_tokens: int
    active_agents: List[str]
    qa_loop_count: int
    
    has_errors: bool
    current_error_msg: Optional[str]
    
    requires_human_approval: bool
    is_sudo_mode: bool