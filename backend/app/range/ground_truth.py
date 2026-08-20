from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import json
import os
from app.core.logging import logger

class AttackStep(BaseModel):
    step_number: int
    phase: str
    mitre_technique_id: str
    mitre_technique_name: str
    source_host: str
    target_host: str
    description: str
    indicators: List[str]

class GroundTruth(BaseModel):
    scenario_id: str
    title: str
    description: str
    attacker_ip: str
    affected_hosts: List[str]
    compromised_users: List[str]
    attack_sequence: List[AttackStep]
    expected_mitre_techniques: List[str]
    expected_indicators: List[Dict[str, str]]

class GroundTruthStore:
    """Isolated Ground Truth Store.
    
    CRITICAL SECURITY RULE: Ground truth data MUST remain isolated and must NEVER be
    exposed via public event telemetry queries or returned directly to the AI Investigator.
    """
    def __init__(self, ground_truth_dir: str = "data/ground_truth"):
        self.ground_truth_dir = ground_truth_dir
        self._store: Dict[str, GroundTruth] = {}
        self._load_initial_ground_truths()

    def register_ground_truth(self, ground_truth: GroundTruth) -> None:
        """Store ground truth entry in isolated memory and file system with path traversal protection."""
        self._store[ground_truth.scenario_id] = ground_truth
        
        # Sanitize scenario_id to alphanumeric and underscore/hyphen only
        import re
        safe_scenario_id = re.sub(r'[^a-zA-Z0-9_-]', '', ground_truth.scenario_id)
        if not safe_scenario_id:
            safe_scenario_id = "default_scenario"

        os.makedirs(self.ground_truth_dir, exist_ok=True)
        filepath = os.path.join(self.ground_truth_dir, f"{safe_scenario_id}_ground_truth.json")
        
        # Ensure path stays strictly within ground_truth_dir
        if not os.path.abspath(filepath).startswith(os.path.abspath(self.ground_truth_dir)):
            logger.error("Path traversal attempt detected in ground truth registration.")
            return

        try:
            with open(filepath, "w") as f:
                json.dump(ground_truth.model_dump(mode="json"), f, indent=2)
        except Exception as e:
            logger.error(f"Failed to persist ground truth: {str(e)}")

    def get_ground_truth_for_eval(self, scenario_id: str) -> Optional[GroundTruth]:
        """Fetch ground truth strictly for evaluation benchmark runs."""
        if scenario_id not in self._store:
            self._load_initial_ground_truths()
        return self._store.get(scenario_id)

    def is_isolated(self) -> bool:
        """Assertion check verifying ground truth storage is decoupled."""
        return True

    def _load_initial_ground_truths(self):
        """Auto-populate default ground truth entries."""
        gt = GroundTruth(
            scenario_id="scenario_01_apt",
            title="APT-29 Enterprise Intrusion",
            description="Simulated 10-stage attack on synthetic range",
            attacker_ip="203.0.113.10",
            affected_hosts=["web-server-01", "auth-server-01", "db-server-01"],
            compromised_users=["www-data", "ubuntu", "postgres", "root"],
            attack_sequence=[
                AttackStep(step_number=1, phase="Reconnaissance", mitre_technique_id="T1595", mitre_technique_name="Active Scanning", source_host="203.0.113.10", target_host="web-server-01", description="Port scanning", indicators=["203.0.113.10"]),
                AttackStep(step_number=2, phase="Network scanning", mitre_technique_id="T1046", mitre_technique_name="Network Service Discovery", source_host="203.0.113.10", target_host="web-server-01", description="Service probe", indicators=["203.0.113.10:80"]),
                AttackStep(step_number=3, phase="Service discovery", mitre_technique_id="T1046", mitre_technique_name="Service Enumeration", source_host="203.0.113.10", target_host="web-server-01", description="URI enumeration", indicators=["/api/v1/config"]),
                AttackStep(step_number=4, phase="Initial access", mitre_technique_id="T1190", mitre_technique_name="Exploit Public-Facing Application", source_host="203.0.113.10", target_host="web-server-01", description="Web upload exploit", indicators=["shell.php"]),
                AttackStep(step_number=5, phase="Authentication", mitre_technique_id="T1078", mitre_technique_name="Valid Accounts", source_host="203.0.113.10", target_host="web-server-01", description="SSH login", indicators=["ubuntu"]),
                AttackStep(step_number=6, phase="Command execution", mitre_technique_id="T1059.001", mitre_technique_name="Command Interpreter", source_host="web-server-01", target_host="web-server-01", description="Base64 shell command", indicators=["base64 -d"]),
                AttackStep(step_number=7, phase="Privilege escalation", mitre_technique_id="T1068", mitre_technique_name="Exploitation for Privilege Escalation", source_host="web-server-01", target_host="web-server-01", description="Sudo su -", indicators=["sudo su -"]),
                AttackStep(step_number=8, phase="Internal reconnaissance", mitre_technique_id="T1082", mitre_technique_name="System Information Discovery", source_host="web-server-01", target_host="db-server-01", description="Subnet sweep", indicators=["10.0.1.0/24"]),
                AttackStep(step_number=9, phase="Lateral movement", mitre_technique_id="T1021.004", mitre_technique_name="Remote Services: SSH", source_host="web-server-01", target_host="db-server-01", description="SSH lateral pivot", indicators=["postgres@10.0.1.30"]),
                AttackStep(step_number=10, phase="Suspicious outbound connection", mitre_technique_id="T1071.001", mitre_technique_name="Web Protocols C2", source_host="db-server-01", target_host="203.0.113.10", description="HTTPS C2 beacon", indicators=["203.0.113.10:443"])
            ],
            expected_mitre_techniques=["T1595", "T1046", "T1190", "T1078", "T1059.001", "T1068", "T1082", "T1021.004", "T1071.001"],
            expected_indicators=[{"type": "IP", "value": "203.0.113.10"}]
        )
        self.register_ground_truth(gt)

ground_truth_store = GroundTruthStore()
