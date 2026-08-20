from datetime import datetime, timezone
from typing import Dict, Any, Optional
from app.models.db_models import ToolExecutionModel
from app.core.database import SessionLocal
from app.core.logging import logger

class AuditLogger:
    """Audit logger recording every AI tool execution attempt in PostgreSQL."""

    def log_execution(
        self,
        investigation_id: str,
        tool_name: str,
        arguments: Dict[str, Any],
        duration_ms: float,
        result_count: int,
        status: str,
        error: Optional[str] = None
    ) -> None:
        """Write execution audit record to database and structured JSON logs."""
        timestamp = datetime.now(timezone.utc)
        
        # 1. Log to structured application logger
        logger.info(
            f"TOOL AUDIT: tool='{tool_name}' status='{status}' duration='{duration_ms:.2f}ms' count={result_count}",
            extra={
                "investigation_id": investigation_id,
                "tool_name": tool_name
            }
        )

        # 2. Persist audit record in PostgreSQL tool_executions table
        db = SessionLocal()
        try:
            audit_record = ToolExecutionModel(
                tool_name=tool_name,
                arguments=arguments,
                status=status,
                timestamp=timestamp,
                result={"result_count": result_count, "duration_ms": duration_ms},
                error=error
            )
            db.add(audit_record)
            db.commit()
        except Exception as e:
            db.rollback()
            logger.error(f"Failed writing tool audit record to database: {str(e)}")
        finally:
            db.close()

audit_logger = AuditLogger()
