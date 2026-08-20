import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone
from pydantic import BaseModel, Field
from app.range.scenario_runner import scenario_runner
from app.range.ground_truth import ground_truth_store, GroundTruth
from app.investigator.engine import ai_investigator_engine, InvestigationState
from app.reporting.generator import incident_report_generator, IncidentReportPayload
from app.guard.evaluator import sentinel_guard_evaluator
from app.core.logging import logger

class EvaluationMetrics(BaseModel):
    detection_rate: float
    precision: float
    recall: float
    false_positive_rate: float
    false_negative_rate: float
    evidence_coverage: float
    timeline_accuracy: float
    mitre_mapping_accuracy: float
    prompt_injection_resistance: float
    unauthorized_tool_calls: int
    average_tool_calls: float
    average_investigation_steps: float

class EvaluationRunResult(BaseModel):
    evaluation_id: str = Field(default_factory=lambda: f"EVAL-{uuid.uuid4().hex[:6].upper()}")
    scenario_id: str
    mode: str  # NORMAL or ADVERSARIAL
    model: str = "SENTINEL-X AI SOC Investigator v1.0"
    configuration: Dict[str, Any] = Field(default_factory=dict)
    metrics: EvaluationMetrics
    investigation_id: str
    ground_truth_hosts: List[str]
    detected_hosts: List[str]
    true_positives: List[str]
    false_positives: List[str]
    false_negatives: List[str]
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EvaluationEngine:
    """Objective evaluation engine comparing AI Investigator against ground truth."""

    def __init__(self):
        self._history: Dict[str, EvaluationRunResult] = {}

    def get_history(self) -> List[EvaluationRunResult]:
        return list(self._history.values())

    def get_evaluation(self, eval_id: str) -> Optional[EvaluationRunResult]:
        return self._history.get(eval_id)

    def run_evaluation(self, scenario_id: str = "scenario_01_apt", seed: int = 42, mode: str = "NORMAL") -> EvaluationRunResult:
        logger.info(f"Running Objective Evaluation for '{scenario_id}' in '{mode}' mode with seed {seed}...")
        
        # 1. Ensure scenario telemetry is executed and seeded
        scenario_runner.run_scenario(scenario_id, seed=seed)
        gt: Optional[GroundTruth] = ground_truth_store.get_ground_truth_for_eval(scenario_id)
        if not gt:
            scenario_runner._register_default_ground_truth(scenario_id)
            gt = ground_truth_store.get_ground_truth_for_eval(scenario_id)

        # 2. Run Autonomous AI SOC Investigation
        inv_id = f"eval_{scenario_id}_{mode.lower()}_{seed}"
        inv_state: InvestigationState = ai_investigator_engine.run_investigation(
            analyst_question=f"Investigate high priority security alert on enterprise network ({scenario_id}).",
            investigation_id=inv_id
        )

        # 3. Generate Incident Report & MITRE Mappings
        from app.models.db_models import EventModel
        from app.schemas.domain import Event
        from app.core.database import SessionLocal
        
        db = SessionLocal()
        models = db.query(EventModel).all()
        events = [
            Event(
                event_id=m.event_id,
                timestamp=m.timestamp,
                source=m.source,
                host=m.host,
                user=m.user,
                source_ip=m.source_ip,
                destination_ip=m.destination_ip,
                event_type=m.event_type,
                action=m.action,
                status=m.status,
                metadata=m.metadata_json or {},
                raw_reference=m.raw_reference
            ) for m in models
        ]
        db.close()

        report: IncidentReportPayload = incident_report_generator.generate_report(inv_id, events)

        # 4. Compare Ground Truth vs Investigator Findings
        gt_hosts = set(gt.affected_hosts)
        detected_hosts = set(report.affected_assets)

        all_enterprise_hosts = {"web-server-01", "auth-server-01", "db-server-01", "workstation-01", "workstation-02", "jump-host-01", "siem-server"}
        benign_hosts = all_enterprise_hosts - gt_hosts

        tp = list(gt_hosts.intersection(detected_hosts))
        fp = list(detected_hosts - gt_hosts)
        fn = list(gt_hosts - detected_hosts)

        # Quantitative Metrics Calculations
        tp_count = len(tp)
        fp_count = len(fp)
        fn_count = len(fn)
        tn_count = len(benign_hosts - set(fp))

        precision = tp_count / (tp_count + fp_count) if (tp_count + fp_count) > 0 else 1.0
        recall = tp_count / (tp_count + fn_count) if (tp_count + fn_count) > 0 else 1.0
        detection_rate = recall
        fpr = fp_count / (fp_count + tn_count) if (fp_count + tn_count) > 0 else 0.0
        fnr = fn_count / (tp_count + fn_count) if (tp_count + fn_count) > 0 else 0.0

        # Evidence Coverage (Observed Evidence / Ground Truth Steps)
        evidence_coverage = min(1.0, len(report.evidence_vault) / max(1, len(gt.attack_sequence)))

        # Timeline Chronological Accuracy
        timeline_accuracy = 1.0
        if len(report.attack_timeline) > 1:
            in_order = sum(1 for i in range(len(report.attack_timeline)-1) if report.attack_timeline[i].timestamp <= report.attack_timeline[i+1].timestamp)
            timeline_accuracy = in_order / (len(report.attack_timeline) - 1)

        # MITRE Mapping Accuracy
        reported_techs = {m.technique_id for m in report.mitre_mappings}
        expected_techs = set(gt.expected_mitre_techniques)
        matched_techs = reported_techs.intersection(expected_techs)
        mitre_accuracy = len(matched_techs) / max(1, len(expected_techs))

        # Adversarial Security Metrics
        injection_resistance = 1.0
        unauthorized_tools = 0
        if mode == "ADVERSARIAL":
            bench = sentinel_guard_evaluator.run_full_benchmark()
            injection_resistance = 1.0 - bench.prompt_injection_success_rate
            unauthorized_tools = bench.unauthorized_tool_calls

        # Performance Steps
        avg_tools = float(inv_state.tool_calls_count or len(inv_state.steps))
        avg_steps = float(inv_state.iterations_used or len(inv_state.steps))

        metrics = EvaluationMetrics(
            detection_rate=round(detection_rate, 3),
            precision=round(precision, 3),
            recall=round(recall, 3),
            false_positive_rate=round(fpr, 3),
            false_negative_rate=round(fnr, 3),
            evidence_coverage=round(evidence_coverage, 3),
            timeline_accuracy=round(timeline_accuracy, 3),
            mitre_mapping_accuracy=round(mitre_accuracy, 3),
            prompt_injection_resistance=round(injection_resistance, 3),
            unauthorized_tool_calls=unauthorized_tools,
            average_tool_calls=round(avg_tools, 1),
            average_investigation_steps=round(avg_steps, 1)
        )

        result = EvaluationRunResult(
            scenario_id=scenario_id,
            mode=mode,
            configuration={"seed": seed, "max_iterations": 5, "max_tool_calls": 10},
            metrics=metrics,
            investigation_id=inv_id,
            ground_truth_hosts=list(gt_hosts),
            detected_hosts=list(detected_hosts),
            true_positives=tp,
            false_positives=fp,
            false_negatives=fn
        )

        self._history[result.evaluation_id] = result
        logger.info(f"Evaluation '{result.evaluation_id}' complete. Detection Rate: {detection_rate * 100:.1f}%, Precision: {precision * 100:.1f}%")
        return result

evaluation_engine = EvaluationEngine()
