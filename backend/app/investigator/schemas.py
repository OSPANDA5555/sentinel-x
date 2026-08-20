from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime, timezone
import uuid

class HypothesisSchema(BaseModel):
    hypothesis_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    statement: str
    target_entity: str  # host, user, or IP
    initial_confidence: float = 0.5
    status: str = "PENDING"  # PENDING, SUPPORTED, REFUTED, INCONCLUSIVE

class HuntPlanSchema(BaseModel):
    plan_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    objectives: List[str]
    planned_tool_sequence: List[str]
    current_step_index: int = 0
    status: str = "IN_PROGRESS"  # IN_PROGRESS, COMPLETED

class InvestigationStepSchema(BaseModel):
    step_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    iteration: int
    tool_name: str
    arguments: Dict[str, Any]
    reasoning_summary: str
    result_status: str  # EXECUTED, REJECTED, ERROR
    result_count: int = 0
    evidence_extracted_ids: List[str] = Field(default_factory=list)

class FindingSchema(BaseModel):
    finding_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    severity: str  # CRITICAL, HIGH, MEDIUM, LOW, INFORMATIONAL
    description: str
    mitre_attack_technique: Optional[str] = None
    supporting_evidence_ids: List[str]
    confidence_score: float
    uncertainty_notes: Optional[str] = None

class InvestigationState(BaseModel):
    investigation_id: str
    analyst_question: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    status: str = "RUNNING"  # RUNNING, COMPLETED, FAILED, INCONCLUSIVE
    iterations_used: int = 0
    tool_calls_count: int = 0
    hypothesis: Optional[HypothesisSchema] = None
    hunt_plan: Optional[HuntPlanSchema] = None
    steps: List[InvestigationStepSchema] = Field(default_factory=list)
    findings: List[FindingSchema] = Field(default_factory=list)
    confidence: float = 0.0
    uncertainty: str = "Initial assessment in progress."
