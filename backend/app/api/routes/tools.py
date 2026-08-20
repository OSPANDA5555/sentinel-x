from fastapi import APIRouter, HTTPException, status
from typing import List, Dict, Any
from app.tools.definitions import ToolDefinition
from app.tools.registry import tool_registry
from app.schemas.domain import ToolExecution
from app.gateway.executor import tool_executor
from pydantic import BaseModel

router = APIRouter(prefix="/api/tools", tags=["tools"])

class ToolCallPayload(BaseModel):
    tool_name: str
    arguments: Dict[str, Any]
    investigation_id: str = "default"

@router.get("", response_model=List[ToolDefinition])
def list_approved_tools():
    """Return all tools registered in the security allowlist."""
    return tool_registry.list_tools()

@router.post("/execute", response_model=ToolExecution)
def execute_tool(payload: ToolCallPayload):
    """Execute a tool call through the AI Tool Gateway security boundary pipeline."""
    result = tool_executor.execute_tool_call(
        tool_name=payload.tool_name,
        arguments=payload.arguments,
        investigation_id=payload.investigation_id
    )
    
    if result.status in ["REJECTED", "ERROR"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST if result.status == "REJECTED" else status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "error": "ToolExecutionRejected" if result.status == "REJECTED" else "ToolExecutionError",
                "message": result.error,
                "tool_name": payload.tool_name
            }
        )
    return result
