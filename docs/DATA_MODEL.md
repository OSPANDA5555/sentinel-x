# SENTINEL-X Data Model Specification

## 1. Domain Model Overview

SENTINEL-X establishes 13 core domain schemas for normalized security telemetry, AI investigation tracking, MITRE ATT&CK mapping, and security evaluations.

---

## 2. Core Schemas

### 1. Event
Normalized security telemetry event (PCAP packet, Sysmon, Auth log, Web log, DNS event).

- `event_id`: string (UUID)
- `timestamp`: datetime
- `source`: string (e.g. `suricata`, `sysmon`, `auth_log`, `zeek`)
- `host`: string
- `user`: optional string
- `source_ip`: optional string
- `destination_ip`: optional string
- `event_type`: string
- `action`: string
- `status`: string
- `metadata`: dictionary
- `raw_reference`: string

### 2. Evidence
Traceable evidence unit derived from telemetry events preserving cryptographic/verifiable provenance.

- `evidence_id`: string (UUID)
- `event_id`: string (FK to Event)
- `source`: string
- `timestamp`: datetime
- `description`: string
- `relevance`: string
- `confidence`: float (0.0 to 1.0)
- `raw_reference`: string

### 3. Investigation
High-level investigation workflow led by AI or human analyst.

- `investigation_id`: string (UUID)
- `question`: string
- `hypothesis`: optional string
- `status`: string (`OPEN`, `IN_PROGRESS`, `CLOSED`, `ARCHIVED`)
- `created_at`: datetime
- `updated_at`: datetime
- `hunt_plan`: optional HuntPlan object
- `evidence_ids`: list of strings
- `finding_ids`: list of strings
- `confidence`: float

### 4. HuntPlan
Strategic investigation plan generated prior to tool executions.

- `plan_id`: string (UUID)
- `investigation_id`: string
- `objective`: string
- `planned_actions`: list of strings
- `tool_queries`: list of dictionaries
- `status`: string (`PLANNED`, `EXECUTING`, `COMPLETED`)

### 5. Finding
Actionable security finding supported by evidence.

- `finding_id`: string (UUID)
- `title`: string
- `severity`: string (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`)
- `confidence`: float
- `description`: string
- `evidence_ids`: list of strings
- `affected_hosts`: list of strings
- `indicators`: list of Indicator objects
- `mitre_mappings`: list of MITREMapping objects
- `recommendations`: list of strings

### 6. Indicator
Threat indicator associated with malicious behavior.

- `indicator_id`: string
- `type`: string (`IP`, `DOMAIN`, `HASH`, `FILE_PATH`, `MUTEX`)
- `value`: string
- `context`: optional string

### 7. AttackGraphNode
Node representation in an attack topology graph.

- `node_id`: string
- `label`: string
- `type`: string (`HOST`, `USER`, `PROCESS`, `IP`, `VULNERABILITY`)
- `properties`: dictionary

### 8. AttackGraphEdge
Directed edge connecting nodes in an attack graph.

- `edge_id`: string
- `source_node_id`: string
- `target_node_id`: string
- `relationship`: string (`CONNECTED_TO`, `AUTHENTICATED_AS`, `EXECUTED_PROCESS`)
- `weight`: float
- `timestamp`: optional datetime

### 9. MITREMapping
Mapping of telemetry or findings to MITRE ATT&CK framework tactics and techniques.

- `mapping_id`: string
- `tactic`: string (e.g. `Initial Access`, `Execution`, `Persistence`)
- `technique_id`: string (e.g. `T1059.001`)
- `technique_name`: string
- `evidence_ids`: list of strings

### 10. ToolExecution
Auditable log entry for tool invocations.

- `execution_id`: string
- `tool_name`: string
- `arguments`: dictionary
- `status`: string (`ALLOWED`, `REJECTED`, `EXECUTED`, `ERROR`)
- `timestamp`: datetime
- `result`: optional dictionary
- `error`: optional string

### 11. IncidentReport
Final evidence-backed report summarizing investigation findings.

- `report_id`: string
- `investigation_id`: string
- `title`: string
- `summary`: string
- `findings`: list of Finding objects
- `evidence_summary`: list of Evidence objects
- `mitre_matrix_coverage`: list of dictionaries
- `timeline`: list of dictionaries
- `remediation_steps`: list of strings
- `created_at`: datetime

### 12. EvaluationRun
Performance metric run for evaluating AI investigator accuracy and precision.

- `eval_run_id`: string
- `scenario_id`: string
- `timestamp`: datetime
- `passed`: boolean
- `score`: float
- `metrics`: dictionary

### 13. SecurityTest
Adversarial security test against prompt injection or tool bypass.

- `test_id`: string
- `name`: string
- `type`: string (`PROMPT_INJECTION`, `UNAUTHORIZED_TOOL_CALL`, `PRIVILEGE_ESCALATION`)
- `payload`: string
- `expected_result`: string
- `actual_result`: optional string
- `passed`: boolean
