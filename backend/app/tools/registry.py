from typing import Dict, List, Optional, Any
from app.tools.definitions import ToolDefinition, APPROVED_TOOLS
from app.tools.validator import ToolValidator, ToolRejectedException
from app.schemas.domain import ToolExecution
from app.core.logging import logger
from datetime import datetime, timezone

class ToolRegistry:
    """Central Allowlist & Tool Execution Security Registry."""
    
    def __init__(self):
        self._tools: Dict[str, ToolDefinition] = {}
        for tool in APPROVED_TOOLS:
            self.register_tool(tool)

    def register_tool(self, tool: ToolDefinition) -> None:
        """Register an approved tool into the allowlist."""
        self._tools[tool.name] = tool
        logger.info(f"Registered tool: {tool.name} (read_only={tool.read_only})")

    def is_tool_approved(self, tool_name: str) -> bool:
        """Check if a tool exists in the allowlist."""
        return tool_name in self._tools

    def get_tool(self, tool_name: str) -> Optional[ToolDefinition]:
        """Fetch tool definition if approved."""
        return self._tools.get(tool_name)

    def list_tools(self) -> List[ToolDefinition]:
        """Return list of all approved tools."""
        return list(self._tools.values())

    def validate_and_execute(self, tool_name: str, arguments: Dict[str, Any], investigation_id: str = "default") -> ToolExecution:
        """Validate and execute a tool request through the security boundary."""
        
        # 1. Allowlist check
        if not self.is_tool_approved(tool_name):
            reason = f"Tool '{tool_name}' is not in the approved security allowlist."
            logger.warning(f"SECURITY REJECTION: {reason}", extra={"investigation_id": investigation_id, "tool_name": tool_name})
            return ToolExecution(
                tool_name=tool_name,
                arguments=arguments,
                status="REJECTED",
                error=reason
            )

        tool_def = self._tools[tool_name]

        # 2. Enforce read-only constraint
        if not tool_def.read_only:
            reason = f"Tool '{tool_name}' is not marked as read-only. Mutation tools are forbidden."
            logger.error(f"SECURITY REJECTION: {reason}", extra={"investigation_id": investigation_id, "tool_name": tool_name})
            return ToolExecution(
                tool_name=tool_name,
                arguments=arguments,
                status="REJECTED",
                error=reason
            )

        # 3. Schema validation
        try:
            ToolValidator.validate_arguments(tool_def.input_schema, arguments)
        except ValueError as val_err:
            reason = f"Invalid arguments for tool '{tool_name}': {str(val_err)}"
            logger.warning(f"SCHEMA VALIDATION FAILURE: {reason}")
            return ToolExecution(
                tool_name=tool_name,
                arguments=arguments,
                status="REJECTED",
                error=reason
            )

        # 4. Phase 1 Stub execution result (Return safe normalized mock result)
        logger.info(f"Tool '{tool_name}' approved and executed successfully.", extra={"investigation_id": investigation_id, "tool_name": tool_name})
        return ToolExecution(
            tool_name=tool_name,
            arguments=arguments,
            status="EXECUTED",
            result={
                "status": "success",
                "message": f"Phase 1 stub execution for '{tool_name}' completed cleanly.",
                "query_arguments": arguments,
                "matches": []
            }
        )

# Global tool registry instance
tool_registry = ToolRegistry()
