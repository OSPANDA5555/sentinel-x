import time
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta
from app.models.db_models import EventModel
from app.schemas.domain import Event, ToolExecution
from app.core.database import SessionLocal
from app.gateway.security import GatewaySecurityChecker, GatewaySecurityException
from app.gateway.rate_limiter import gateway_rate_limiter, RateLimitExceededException
from app.gateway.audit import audit_logger
from app.tools.definitions import ToolDefinition
from app.tools.validator import ToolValidator
from app.tools.registry import tool_registry
from app.core.logging import logger

class ToolExecutorEngine:
    """Executes approved read-only tools against the PostgreSQL Event Store through the AI Tool Gateway."""

    def execute_tool_call(self, tool_name: str, arguments: Dict[str, Any], investigation_id: str = "default") -> ToolExecution:
        start_time = time.time()
        
        # 1. Allowlist inspection
        if not tool_registry.is_tool_approved(tool_name):
            reason = f"Tool '{tool_name}' is not in the approved security allowlist."
            audit_logger.log_execution(investigation_id, tool_name, arguments, 0.0, 0, "REJECTED", error=reason)
            return ToolExecution(tool_name=tool_name, arguments=arguments, status="REJECTED", error=reason)

        tool_def = tool_registry.get_tool(tool_name)
        if not tool_def or not tool_def.read_only:
            reason = f"Tool '{tool_name}' is forbidden because it is not marked as read-only."
            audit_logger.log_execution(investigation_id, tool_name, arguments, 0.0, 0, "REJECTED", error=reason)
            return ToolExecution(tool_name=tool_name, arguments=arguments, status="REJECTED", error=reason)

        # 2. Schema validation
        try:
            ToolValidator.validate_arguments(tool_def.input_schema, arguments)
        except Exception as val_err:
            reason = f"Schema validation failed for tool '{tool_name}': {str(val_err)}"
            audit_logger.log_execution(investigation_id, tool_name, arguments, 0.0, 0, "REJECTED", error=reason)
            return ToolExecution(tool_name=tool_name, arguments=arguments, status="REJECTED", error=reason)

        # 3. Gateway Security & Bounds checks (max limit=500, time ranges, string injections)
        try:
            GatewaySecurityChecker.validate_tool_call_security(tool_name, arguments)
        except GatewaySecurityException as sec_err:
            reason = f"Security limit violation: {sec_err.message}"
            audit_logger.log_execution(investigation_id, tool_name, arguments, 0.0, 0, "REJECTED", error=reason)
            return ToolExecution(tool_name=tool_name, arguments=arguments, status="REJECTED", error=reason)

        # 4. Rate Limiting (max 30 calls/min per investigation_id)
        try:
            gateway_rate_limiter.check_and_record(investigation_id)
        except RateLimitExceededException as rate_err:
            reason = rate_err.message
            audit_logger.log_execution(investigation_id, tool_name, arguments, 0.0, 0, "REJECTED", error=reason)
            return ToolExecution(tool_name=tool_name, arguments=arguments, status="REJECTED", error=reason)

        # 5. Read-Only Query Execution
        db = SessionLocal()
        try:
            results = self._dispatch_read_only_query(db, tool_name, arguments)
            duration_ms = (time.time() - start_time) * 1000.0
            
            audit_logger.log_execution(
                investigation_id=investigation_id,
                tool_name=tool_name,
                arguments=arguments,
                duration_ms=duration_ms,
                result_count=len(results),
                status="EXECUTED"
            )

            return ToolExecution(
                tool_name=tool_name,
                arguments=arguments,
                status="EXECUTED",
                result={
                    "status": "success",
                    "tool_name": tool_name,
                    "result_count": len(results),
                    "execution_time_ms": duration_ms,
                    "events": results
                }
            )

        except Exception as e:
            duration_ms = (time.time() - start_time) * 1000.0
            reason = f"Database query execution failed: {str(e)}"
            logger.error(reason)
            audit_logger.log_execution(investigation_id, tool_name, arguments, duration_ms, 0, "ERROR", error=reason)
            return ToolExecution(tool_name=tool_name, arguments=arguments, status="ERROR", error=reason)
        finally:
            db.close()

    def _dispatch_read_only_query(self, db, tool_name: str, args: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Dispatch query to read-only database ORM query based on tool_name."""
        limit = args.get("limit", 100)
        query = db.query(EventModel)

        if tool_name == "search_auth_events":
            query = query.filter(EventModel.event_type.ilike("%auth%"))
            if args.get("user"):
                query = query.filter(EventModel.user.ilike(f"%{args['user']}%"))
            if args.get("host"):
                query = query.filter(EventModel.host == args["host"])
            if args.get("source_ip"):
                query = query.filter(EventModel.source_ip == args["source_ip"])

        elif tool_name == "search_network_events":
            query = query.filter(EventModel.event_type.in_(["network_flow", "network_scan", "outbound_c2"]))
            if args.get("source_ip"):
                query = query.filter(EventModel.source_ip == args["source_ip"])
            if args.get("destination_ip"):
                query = query.filter(EventModel.destination_ip == args["destination_ip"])

        elif tool_name == "search_dns_events":
            query = query.filter(EventModel.event_type == "dns_resolution")
            if args.get("client_ip"):
                query = query.filter(EventModel.source_ip == args["client_ip"])

        elif tool_name == "search_process_events":
            query = query.filter(EventModel.event_type.in_(["process_creation", "privilege_escalation"]))
            if args.get("host"):
                query = query.filter(EventModel.host == args["host"])
            if args.get("user"):
                query = query.filter(EventModel.user == args["user"])

        elif tool_name == "search_web_events":
            query = query.filter(EventModel.event_type.in_(["web_request", "web_exploit"]))
            if args.get("client_ip"):
                query = query.filter(EventModel.source_ip == args["client_ip"])

        elif tool_name == "get_host_timeline":
            query = query.filter(EventModel.host == args["host"]).order_by(EventModel.timestamp.asc())

        elif tool_name == "get_ip_activity":
            ip = args["ip_address"]
            query = query.filter((EventModel.source_ip == ip) | (EventModel.destination_ip == ip))

        elif tool_name == "get_user_activity":
            username = args["username"]
            query = query.filter(EventModel.user == username)

        elif tool_name == "get_related_events":
            event_id = args["event_id"]
            ref_evt = db.query(EventModel).filter(EventModel.event_id == event_id).first()
            if ref_evt:
                query = query.filter(
                    (EventModel.host == ref_evt.host) | 
                    (EventModel.source_ip == ref_evt.source_ip) | 
                    (EventModel.user == ref_evt.user)
                )

        records = query.limit(limit).all()
        return [
            {
                "event_id": r.event_id,
                "timestamp": r.timestamp.isoformat(),
                "source": r.source,
                "host": r.host,
                "user": r.user,
                "source_ip": r.source_ip,
                "destination_ip": r.destination_ip,
                "event_type": r.event_type,
                "action": r.action,
                "status": r.status,
                "raw_reference": r.raw_reference
            } for r in records
        ]

tool_executor = ToolExecutorEngine()
