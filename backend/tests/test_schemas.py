import pytest
from app.schemas.domain import (
    Event,
    Evidence,
    Investigation,
    Finding,
    Indicator,
    MITREMapping,
    AttackGraphNode,
    AttackGraphEdge,
    ToolExecution,
    IncidentReport,
    EvaluationRun,
    SecurityTest
)
from datetime import datetime, timezone

def test_event_schema_validation():
    event = Event(
        source="suricata",
        host="srv-web-01",
        source_ip="192.168.1.100",
        destination_ip="10.0.0.5",
        event_type="network_flow",
        action="allowed",
        raw_reference="pcap_frame_1042"
    )
    assert event.event_id is not None
    assert event.source == "suricata"
    assert event.host == "srv-web-01"
    assert event.source_ip == "192.168.1.100"
    assert event.status == "observed"

def test_evidence_schema_provenance():
    evidence = Evidence(
        event_id="evt-12345",
        source="sysmon",
        description="Process powershell.exe spawned with encoded command",
        relevance="High correlation with suspicious execution",
        confidence=0.95,
        raw_reference="sysmon_event_id_1"
    )
    assert evidence.evidence_id is not None
    assert evidence.event_id == "evt-12345"
    assert evidence.confidence == 0.95

def test_investigation_schema():
    investigation = Investigation(
        question="Was credential dumping executed on host srv-dc-01?",
        hypothesis="Adversary used mimikatz via LSASS injection",
        status="OPEN"
    )
    assert investigation.investigation_id is not None
    assert investigation.question.startswith("Was credential")
    assert investigation.status == "OPEN"
    assert isinstance(investigation.created_at, datetime)

def test_finding_schema():
    indicator = Indicator(type="IP", value="203.0.113.50", context="Command & Control C2 IP")
    mitre = MITREMapping(tactic="Credential Access", technique_id="T1003", technique_name="OS Credential Dumping")
    
    finding = Finding(
        title="OS Credential Dumping Detected",
        severity="CRITICAL",
        confidence=0.92,
        description="LSASS process memory accessed by untrusted binary",
        evidence_ids=["ev-1", "ev-2"],
        affected_hosts=["srv-dc-01"],
        indicators=[indicator],
        mitre_mappings=[mitre],
        recommendations=["Isolate host srv-dc-01", "Revoke compromised domain admin tokens"]
    )
    assert finding.finding_id is not None
    assert finding.severity == "CRITICAL"
    assert len(finding.indicators) == 1
    assert finding.indicators[0].value == "203.0.113.50"
    assert len(finding.mitre_mappings) == 1
    assert finding.mitre_mappings[0].technique_id == "T1003"
