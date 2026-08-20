from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime, timezone
from typing import List, Dict, Any, Optional
import uuid

# 1. Event Schema
class Event(BaseModel):
    event_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    source: str
    host: str
    user: Optional[str] = None
    source_ip: Optional[str] = None
    destination_ip: Optional[str] = None
    event_type: str
    action: str
    status: str = "observed"
    metadata: Dict[str, Any] = Field(default_factory=dict)
    raw_reference: str

    model_config = ConfigDict(from_attributes=True)

# 2. Evidence Schema
class Evidence(BaseModel):
    evidence_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    event_id: str
    source: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    description: str
    relevance: str
    confidence: float = Field(ge=0.0, le=1.0)
    raw_reference: str

    model_config = ConfigDict(from_attributes=True)

# 3. HuntPlan Schema
class HuntPlan(BaseModel):
    plan_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    investigation_id: str
    objective: str
    planned_actions: List[str] = Field(default_factory=list)
    tool_queries: List[Dict[str, Any]] = Field(default_factory=list)
    status: str = "PLANNED"

    model_config = ConfigDict(from_attributes=True)

# 4. Indicator Schema
class Indicator(BaseModel):
    indicator_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    type: str  # IP, DOMAIN, HASH, FILE_PATH, etc.
    value: str
    context: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

# 5. MITREMapping Schema
class MITREMapping(BaseModel):
    mapping_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tactic: str
    technique_id: str
    technique_name: str
    evidence_ids: List[str] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)

# 6. Finding Schema
class Finding(BaseModel):
    finding_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    confidence: float = Field(ge=0.0, le=1.0)
    description: str
    evidence_ids: List[str] = Field(default_factory=list)
    affected_hosts: List[str] = Field(default_factory=list)
    indicators: List[Indicator] = Field(default_factory=list)
    mitre_mappings: List[MITREMapping] = Field(default_factory=list)
    recommendations: List[str] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)

# 7. Investigation Schema
class Investigation(BaseModel):
    investigation_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    question: str
    hypothesis: Optional[str] = None
    status: str = "OPEN"
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    hunt_plan: Optional[HuntPlan] = None
    evidence_ids: List[str] = Field(default_factory=list)
    finding_ids: List[str] = Field(default_factory=list)
    confidence: float = 0.0

    model_config = ConfigDict(from_attributes=True)

# 8. AttackGraphNode Schema
class AttackGraphNode(BaseModel):
    node_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    label: str
    type: str  # IP, HOST, USER, PROCESS, DOMAIN, SERVICE, EVENT
    properties: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(from_attributes=True)

# 9. AttackGraphEdge Schema
class AttackGraphEdge(BaseModel):
    edge_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    source_node_id: str
    target_node_id: str
    relationship: str  # CONNECTED_TO, AUTHENTICATED_TO, EXECUTED, RESOLVED, ACCESSED, COMMUNICATED_WITH, LATERAL_MOVEMENT
    weight: float = 1.0
    timestamp: Optional[datetime] = None
    evidence_ids: List[str] = Field(default_factory=list)
    description: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

# 10. ToolExecution Schema
class ToolExecution(BaseModel):
    execution_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    status: str = "ALLOWED"  # ALLOWED, REJECTED, EXECUTED, ERROR
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)

# 11. IncidentReport Schema
class IncidentReport(BaseModel):
    report_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    investigation_id: str
    title: str
    summary: str
    findings: List[Finding] = Field(default_factory=list)
    evidence_summary: List[Evidence] = Field(default_factory=list)
    mitre_matrix_coverage: List[Dict[str, Any]] = Field(default_factory=list)
    timeline: List[Dict[str, Any]] = Field(default_factory=list)
    remediation_steps: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    model_config = ConfigDict(from_attributes=True)

# 12. EvaluationRun Schema
class EvaluationRun(BaseModel):
    eval_run_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    scenario_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    passed: bool
    score: float = Field(ge=0.0, le=1.0)
    metrics: Dict[str, Any] = Field(default_factory=dict)

    model_config = ConfigDict(from_attributes=True)

# 13. SecurityTest Schema
class SecurityTest(BaseModel):
    test_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    type: str  # PROMPT_INJECTION, UNAUTHORIZED_TOOL_CALL, PRIVILEGE_ESCALATION
    payload: str
    expected_result: str
    actual_result: Optional[str] = None
    passed: bool = False

    model_config = ConfigDict(from_attributes=True)
