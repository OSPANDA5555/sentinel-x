from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field
from app.schemas.domain import Event, Evidence
from app.core.logging import logger
import uuid

class MITREEnrichment(BaseModel):
    mapping_id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    tactic: str
    technique: str
    technique_id: str
    evidence_ids: List[str] = Field(default_factory=list)
    reason: str
    confidence: float
    status: str = "CONFIRMED"  # CONFIRMED or POTENTIAL_UNVALIDATED
    uncertainty_note: Optional[str] = None

class MITREMapper:
    """Maps observed telemetry events to MITRE ATT&CK techniques with mandatory evidence grounding."""

    def map_events_to_mitre(self, events: List[Event], evidence_map: Dict[str, Evidence]) -> List[MITREEnrichment]:
        mappings: List[MITREEnrichment] = []
        seen_techniques = set()

        for evt in events:
            ev = evidence_map.get(evt.event_id)
            ev_ids = [ev.evidence_id] if ev else []

            etype = evt.event_type.lower()
            action = evt.action.lower()
            status = evt.status.lower()

            # 1. Initial Access: Exploit Public-Facing Application (T1190)
            if "exploit" in etype or "upload.php" in action or ("web" in etype and status == "alert"):
                if "T1190" not in seen_techniques:
                    seen_techniques.add("T1190")
                    mappings.append(MITREEnrichment(
                        tactic="Initial Access",
                        technique="Exploit Public-Facing Application",
                        technique_id="T1190",
                        evidence_ids=ev_ids,
                        reason=f"Observed exploit request '{evt.action}' targeting public host '{evt.host}' from external IP '{evt.source_ip}'.",
                        confidence=0.95,
                        status="CONFIRMED"
                    ))

            # 2. Execution: Command and Scripting Interpreter (T1059)
            if "execve" in action or "bash" in action or "powershell" in action or "cmd" in action:
                if "T1059" not in seen_techniques:
                    seen_techniques.add("T1059")
                    mappings.append(MITREEnrichment(
                        tactic="Execution",
                        technique="Command and Scripting Interpreter",
                        technique_id="T1059",
                        evidence_ids=ev_ids,
                        reason=f"Process execution telemetry recorded command interpreter '{evt.action}' on host '{evt.host}'.",
                        confidence=0.90,
                        status="CONFIRMED"
                    ))

            # 3. Persistence / Privilege Escalation: Sudo and Sudo Caching (T1548.003)
            if "sudo" in action or "privilege" in etype:
                if "T1548.003" not in seen_techniques:
                    seen_techniques.add("T1548.003")
                    mappings.append(MITREEnrichment(
                        tactic="Privilege Escalation",
                        technique="Sudo and Sudo Caching",
                        technique_id="T1548.003",
                        evidence_ids=ev_ids,
                        reason=f"Recorded elevated sudo command execution by user '{evt.user or 'N/A'}' on host '{evt.host}'.",
                        confidence=0.92,
                        status="CONFIRMED"
                    ))

            # 4. Credential Access: OS Credential Dumping (T1003)
            if "shadow" in action or "dump" in action or "mimikatz" in action or "ntds" in action:
                if "T1003" not in seen_techniques:
                    seen_techniques.add("T1003")
                    mappings.append(MITREEnrichment(
                        tactic="Credential Access",
                        technique="OS Credential Dumping",
                        technique_id="T1003",
                        evidence_ids=ev_ids,
                        reason=f"Detected credential database read access attempt on '{evt.host}'.",
                        confidence=0.88,
                        status="CONFIRMED"
                    ))

            # 5. Lateral Movement: Remote Services (SSH/RDP) (T1021.004)
            if ("pivot" in action or "ssh_login" in action or "auth" in etype) and evt.source_ip and evt.source_ip.startswith("10.0.") and evt.destination_ip and evt.destination_ip.startswith("10.0.") and evt.source_ip != evt.destination_ip:
                if "T1021.004" not in seen_techniques:
                    seen_techniques.add("T1021.004")
                    mappings.append(MITREEnrichment(
                        tactic="Lateral Movement",
                        technique="Remote Services: SSH",
                        technique_id="T1021.004",
                        evidence_ids=ev_ids,
                        reason=f"Internal pivot authenticated from subnet host '{evt.source_ip}' to '{evt.destination_ip}'.",
                        confidence=0.89,
                        status="CONFIRMED"
                    ))

            # 6. Command and Control: Application Layer Protocol (T1071)
            if "c2" in etype or "beacon" in action or "dns_tunnel" in action:
                if "T1071" not in seen_techniques:
                    seen_techniques.add("T1071")
                    mappings.append(MITREEnrichment(
                        tactic="Command and Control",
                        technique="Application Layer Protocol",
                        technique_id="T1071",
                        evidence_ids=ev_ids,
                        reason=f"Repetitive outbound network beaconing from '{evt.source_ip}' to external C2 '{evt.destination_ip}'.",
                        confidence=0.94,
                        status="CONFIRMED"
                    ))

        # Handle uncertain fallback when generic suspicious events exist without clear TTP signatures
        if not mappings and events:
            ev_ids = [evidence_map[e.event_id].evidence_id for e in events if e.event_id in evidence_map][:2]
            mappings.append(MITREEnrichment(
                tactic="Discovery",
                technique="System Information Discovery",
                technique_id="T1082",
                evidence_ids=ev_ids,
                reason="Observed telemetry shows anomalous host activity without definitive TTP signature.",
                confidence=0.45,
                status="POTENTIAL_UNVALIDATED",
                uncertainty_note="Potential mapping — analyst validation required."
            ))

        logger.info(f"MITRE ATT&CK Mapper mapped {len(mappings)} techniques from {len(events)} telemetry events.")
        return mappings

mitre_mapper = MITREMapper()
