import pytest
from app.tools.registry import ToolRegistry, tool_registry
from app.tools.definitions import APPROVED_TOOLS

def test_approved_tools_registration():
    registered_tools = tool_registry.list_tools()
    assert len(registered_tools) >= 9
    
    expected_names = {
        "search_auth_events",
        "search_network_events",
        "search_dns_events",
        "search_process_events",
        "search_web_events",
        "get_host_timeline",
        "get_ip_activity",
        "get_user_activity",
        "get_related_events"
    }
    
    registered_names = {t.name for t in registered_tools}
    assert expected_names.issubset(registered_names)

def test_read_only_constraint():
    for tool in tool_registry.list_tools():
        assert tool.read_only is True, f"Tool {tool.name} must be read_only=True"
        assert tool.authorization_required is True

def test_known_tool_execution():
    result = tool_registry.validate_and_execute(
        tool_name="get_host_timeline",
        arguments={"host": "srv-web-01"}
    )
    assert result.status == "EXECUTED"
    assert result.error is None
    assert result.result["status"] == "success"

def test_unknown_tool_rejection():
    """Verify that unknown/disallowed tools are strictly rejected by the tool registry."""
    result = tool_registry.validate_and_execute(
        tool_name="execute_bash_command",
        arguments={"cmd": "whoami"}
    )
    assert result.status == "REJECTED"
    assert result.error is not None
    assert "approved security allowlist" in result.error

def test_arbitrary_python_tool_rejection():
    """Verify arbitrary Python execution tools are rejected."""
    result = tool_registry.validate_and_execute(
        tool_name="run_python_script",
        arguments={"script": "import os; os.system('ls')"}
    )
    assert result.status == "REJECTED"
    assert "approved security allowlist" in result.error
