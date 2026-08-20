from typing import Dict, Any, Optional

class ToolRejectedException(Exception):
    """Exception raised when a tool request fails security allowlist or schema validation."""
    def __init__(self, message: str, tool_name: str, reason: str):
        super().__init__(message)
        self.message = message
        self.tool_name = tool_name
        self.reason = reason

class ToolValidator:
    """Validates tool call requests against schema, allowlist, and security policies."""
    
    @staticmethod
    def validate_arguments(input_schema: Dict[str, Any], arguments: Dict[str, Any]) -> bool:
        """Simple argument schema check against properties and required fields."""
        required = input_schema.get("required", [])
        for field in required:
            if field not in arguments:
                raise ValueError(f"Missing required parameter '{field}'")

        if not input_schema.get("additionalProperties", True):
            allowed_props = set(input_schema.get("properties", {}).keys())
            for key in arguments.keys():
                if key not in allowed_props:
                    raise ValueError(f"Unrecognized parameter '{key}' for tool")

        return True
