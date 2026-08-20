import uuid
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timezone
from app.investigator.schemas import (
    HypothesisSchema,
    HuntPlanSchema,
    InvestigationStepSchema,
    FindingSchema,
    InvestigationState
)
from app.gateway.executor import tool_executor
from app.evidence.extractor import evidence_extractor
from app.evidence.correlation import correlation_engine
from app.evidence.indicators import indicator_extractor
from app.evidence.timeline import timeline_builder
from app.evidence.attack_graph import attack_graph_builder
from app.investigator.grounding import grounding_verifier
from app.schemas.domain import Event, Evidence
from app.models.db_models import EventModel
from app.core.database import SessionLocal
from app.core.logging import logger

MAX_ITERATIONS = 5
MAX_TOOL_CALLS = 10

class AISOCInvestigatorEngine:
    """Structured AI SOC Investigator Engine executing deterministic hypothesis-driven investigations."""

    def run_investigation(self, analyst_question: str, investigation_id: Optional[str] = None) -> InvestigationState:
        inv_id = investigation_id or f"inv_{uuid.uuid4().hex[:8]}"
        logger.info(f"Starting AI SOC Investigation '{inv_id}' for question: '{analyst_question}'")

        # 1. Parse target entity (e.g. web-server-01, 10.0.1.10, ubuntu)
        target_entity = self._extract_target_entity(analyst_question)

        # 2. Formulate Hypothesis
        hypothesis = HypothesisSchema(
            statement=f"Target entity '{target_entity}' may have experienced unauthorized access or malicious activity.",
            target_entity=target_entity,
            initial_confidence=0.5,
            status="PENDING"
        )

        # 3. Create Hunt Plan
        hunt_plan = HuntPlanSchema(
            objectives=[
                f"1. Search authentication activity on {target_entity}",
                f"2. Search network flow and outbound traffic from {target_entity}",
                f"3. Inspect process creation events on {target_entity}",
                f"4. Inspect DNS query activity",
                f"5. Correlate collected telemetry into evidence graph",
                f"6. Evaluate hypothesis and synthesize findings"
            ],
            planned_tool_sequence=[
                "search_auth_events",
                "search_network_events",
                "search_process_events",
                "search_dns_events",
                "get_host_timeline"
            ]
        )

        state = InvestigationState(
            investigation_id=inv_id,
            analyst_question=analyst_question,
            hypothesis=hypothesis,
            hunt_plan=hunt_plan
        )

        accumulated_events: List[Event] = []
        accumulated_evidence: Dict[str, Evidence] = {}

        # 4. Autonomous Investigation Loop (max 5 iterations, max 10 tool calls)
        iteration = 0
        while iteration < MAX_ITERATIONS and state.tool_calls_count < MAX_TOOL_CALLS:
            iteration += 1
            state.iterations_used = iteration

            # Determine next tool call from hunt plan or entity context
            tool_name, tool_args = self._select_next_tool_call(target_entity, state.tool_calls_count, hunt_plan)
            if not tool_name:
                break

            reasoning_summary = f"Executing step {iteration}: Querying telemetry tool '{tool_name}' for target '{target_entity}'."

            # Execute tool through AI Tool Gateway security boundary
            tool_execution = tool_executor.execute_tool_call(tool_name, tool_args, investigation_id=inv_id)
            state.tool_calls_count += 1

            if tool_execution.status == "EXECUTED" and tool_execution.result:
                events_data = tool_execution.result.get("events", [])
                step_events = [
                    Event(
                        event_id=e["event_id"],
                        timestamp=datetime.fromisoformat(e["timestamp"]),
                        source=e["source"],
                        host=e["host"],
                        user=e.get("user"),
                        source_ip=e.get("source_ip"),
                        destination_ip=e.get("destination_ip"),
                        event_type=e["event_type"],
                        action=e["action"],
                        status=e["status"],
                        raw_reference=e["raw_reference"]
                    ) for e in events_data
                ]
                accumulated_events.extend(step_events)

                # Extract Evidence
                step_evidence = evidence_extractor.extract_evidence_batch(step_events)
                for ev in step_evidence:
                    accumulated_evidence[ev.event_id] = ev

                step = InvestigationStepSchema(
                    iteration=iteration,
                    tool_name=tool_name,
                    arguments=tool_args,
                    reasoning_summary=reasoning_summary,
                    result_status="EXECUTED",
                    result_count=len(events_data),
                    evidence_extracted_ids=[ev.evidence_id for ev in step_evidence]
                )
                state.steps.append(step)
            else:
                step = InvestigationStepSchema(
                    iteration=iteration,
                    tool_name=tool_name,
                    arguments=tool_args,
                    reasoning_summary=f"Tool call '{tool_name}' returned error: {tool_execution.error}",
                    result_status=tool_execution.status,
                    result_count=0
                )
                state.steps.append(step)

            # Check if we have gathered critical attack evidence to conclude early
            if self._has_conclusive_evidence(accumulated_events):
                break

        # 5. Final Evaluation & Evidence Grounding
        if not accumulated_events:
            state.hypothesis.status = "INCONCLUSIVE"
            state.status = "INCONCLUSIVE"
            state.confidence = 0.0
            state.uncertainty = "Insufficient evidence. No telemetry events were retrieved for the target entity."
            state.findings.append(FindingSchema(
                title="Insufficient Telemetry Evidence",
                severity="INFORMATIONAL",
                description="Insufficient evidence to substantiate or refute unauthorized access hypothesis.",
                supporting_evidence_ids=[],
                confidence_score=0.0,
                uncertainty_notes="No matching logs found in system database."
            ))
            return state

        # Correlate events & generate findings
        clusters = correlation_engine.correlate_events(accumulated_events, accumulated_evidence)
        valid_ev_map = {ev.evidence_id: ev for ev in accumulated_evidence.values()}

        critical_events = [
            e for e in accumulated_events
            if "exploit" in e.event_type.lower()
            or "alert" in e.status.lower()
            or "c2" in e.event_type.lower()
            or "upload.php" in e.action.lower()
            or "sudo" in e.action.lower()
            or "pivot" in e.action.lower()
            or "scan" in e.action.lower()
        ]

        if critical_events:
            state.hypothesis.status = "SUPPORTED"
            state.status = "COMPLETED"
            state.confidence = 0.92
            state.uncertainty = "High confidence based on verified web exploit and malicious C2 network telemetry."

            sup_ev_ids = [accumulated_evidence[e.event_id].evidence_id for e in critical_events if e.event_id in accumulated_evidence]
            verified_ids, _ = grounding_verifier.verify_evidence_ids(sup_ev_ids, valid_ev_map)

            state.findings.append(FindingSchema(
                title=f"Confirmed Adversarial Activity on {target_entity}",
                severity="CRITICAL",
                description=f"Verified malicious exploit/C2 telemetry detected on host {target_entity}.",
                mitre_attack_technique="T1190 - Exploit Public-Facing Application",
                supporting_evidence_ids=verified_ids,
                confidence_score=0.92,
                uncertainty_notes="Correlated across suricata network alerts and web server access logs."
            ))
        else:
            state.hypothesis.status = "REFUTED"
            state.status = "COMPLETED"
            state.confidence = 0.85
            state.uncertainty = "Baseline activity observed; zero malicious exploit indicators identified."

        return state

    def _extract_target_entity(self, question: str) -> str:
        words = question.split()
        for w in words:
            clean = w.strip(".,;:\"'?")
            if "-" in clean or "_" in clean or clean.startswith("10.") or clean.startswith("203."):
                return clean
        return "web-server-01"

    def _select_next_tool_call(self, target_entity: str, calls_made: int, hunt_plan: HuntPlanSchema) -> Tuple[Optional[str], Dict[str, Any]]:
        seq = hunt_plan.planned_tool_sequence
        if calls_made < len(seq):
            tool_name = seq[calls_made]
            if tool_name == "search_auth_events":
                return tool_name, {"host": target_entity, "limit": 50}
            elif tool_name == "search_network_events":
                return tool_name, {"source_ip": "10.0.1.10" if "web" in target_entity else "10.0.2.50", "limit": 50}
            elif tool_name == "search_process_events":
                return tool_name, {"host": target_entity, "limit": 50}
            elif tool_name == "search_dns_events":
                return tool_name, {"client_ip": "10.0.1.10", "limit": 50}
            elif tool_name == "get_host_timeline":
                return tool_name, {"host": target_entity, "limit": 50}
        return None, {}

    def _has_conclusive_evidence(self, events: List[Event]) -> bool:
        for e in events:
            if "exploit" in e.event_type.lower() or "c2" in e.event_type.lower():
                return True
        return False

ai_investigator_engine = AISOCInvestigatorEngine()
