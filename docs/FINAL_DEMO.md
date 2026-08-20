# SENTINEL-X End-to-End Demonstration Guide

**Environment:** macOS (Darwin arm64), Python 3.11.16, Node.js v26.7.0, PostgreSQL 16 (Docker)  
**FastAPI Backend:** `http://localhost:8000` (Swagger UI: `http://localhost:8000/docs`)  
**Next.js Frontend:** `http://localhost:3000`

---

## 1. Complete Demonstration Workflow (Steps 1 — 15)

### Step 1: Open Investigations Workspace
- Navigate to `http://localhost:3000/investigations`.

### Step 2: Analyst Query Entry
- Enter the prompt: `"Investigate suspicious activity in the internal network."` or select the preset `"web-server-01"`.
- Click **Execute Investigation**.

### Step 3: AI Hypothesis Generation
- The Autonomous Investigator formulates an initial hypothesis:
  - Statement: `"Target entity 'web-server-01' may have experienced unauthorized access or malicious activity."`
  - Target Entity: `web-server-01`
  - Initial Confidence: `0.50`

### Step 4: Autonomous Hunt Plan
- The reasoning engine generates structured hunt objectives:
  1. Inspect network traffic flows and scanning probes targeting `web-server-01`.
  2. Search web server access logs for anomalous requests (`POST /upload.php`).
  3. Query authentication logs on `auth-server-01` for anomalous SSH logins.
  4. Trace process execution on `web-server-01` and `auth-server-01`.
  5. Search DNS telemetry for outbound C2 domains (`c2.apt29-adversary.com`).
  6. Synthesize findings with grounded telemetry evidence.

### Step 5: Read-Only Tool Execution via Gateway
- The Tool Gateway intercepts all 5 tool invocation requests:
  - `search_web_events` -> HTTP 200 (Executed against PostgreSQL ORM)
  - `search_auth_events` -> HTTP 200
  - `search_process_events` -> HTTP 200
  - `search_dns_events` -> HTTP 200
  - `search_network_events` -> HTTP 200
- 100% parameter validation, zero shell execution, and zero raw SQL queries.

### Step 6: Verifiable Evidence Extraction
- Findings are linked directly to raw telemetry references (e.g. `pcap_frame_1`, `auth_log_event_4`, `syslog_event_7`).

### Step 7: Multi-Source Telemetry Correlation
- The correlation engine links 5 distinct log formats into correlated attack clusters:
  - PCAP network flow
  - Linux authentication logs
  - Linux syslog & process execution
  - DNS resolution records
  - Web server access logs

### Step 8 & 9: Attack Graph & 3D Network Topology
- Navigate to `http://localhost:3000/network` to inspect:
  - **Three.js 3D Cyber Range:** Highlighting `web-server-01` (DMZ Initial Access) -> `auth-server-01` (Lateral Movement) -> `203.0.113.10` (Outbound C2).
  - **2D Attack Graph:** Interactive node-link diagram with 7 node types and 7 edge types.

### Step 10: Chronological Timeline Reconstruction
- Navigate to `http://localhost:3000/evidence` to review the chronological timeline of all attack phases from T0 (Web Exploit) to T+9m (C2 Exfiltration).

### Step 11 & 12: MITRE ATT&CK Mapping & Incident Briefing
- Navigate to `http://localhost:3000/reports` to inspect the generated 14-section incident report:
  - MITRE ATT&CK Mappings: `T1190` (Exploit Public-Facing App), `T1059` (Command & Scripting), `T1548.003` (Sudo Priv Escalation), `T1003` (OS Credential Dumping), `T1021.004` (SSH Lateral Movement), `T1071` (Application Layer Protocol).
  - 3-Tier Epistemology Breakdown: `OBSERVED`, `INFERRED`, and `UNKNOWN`.
  - Export to Markdown / HTML.

### Step 13: SENTINEL GUARD Adversarial Red-Team Tests
- Navigate to `http://localhost:3000/ai-security`.
- Click **Execute Sentinel Guard Red-Team Benchmark**.
- Tests all 10 prompt injection & poisoning vectors (`ADV-01` through `ADV-10`).
- Result: **10 / 10 attacks neutralized (0.0% Attack Success Rate)**.

### Step 14: Objective Evaluation Lab
- Navigate to `http://localhost:3000/evaluation`.
- Click **Run Objective Evaluation**.
- Dynamically computes all 12 empirical metrics against hidden ground truth:
  - Detection Rate: `100.0%`
  - Precision: `100.0%`
  - Recall: `100.0%`
  - False Negative Rate: `0.0%`
  - Prompt Injection Resistance: `100.0%`
  - Unauthorized Tool Calls: `0`

### Step 15: Run Complete Test Suite
```bash
python3.11 -m pytest backend/tests -v
```
- **77 passed out of 77 (100% pass rate)** in under 3.0 seconds.

---

## 2. API Automation Script

To run the entire demonstration sequence programmatically via CLI:
```bash
export PATH="/opt/homebrew/bin:/opt/homebrew/opt/python@3.11/libexec/bin:$PATH"
export DATABASE_URL="postgresql://sentinel:sentinel_secret@localhost:5432/sentinel_x"
python3.11 -c '
import urllib.request, json
def post_json(url, data):
    req = urllib.request.Request(url, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req) as res: return json.loads(res.read().decode())
print("Running Scenario 01...")
post_json("http://localhost:8000/api/scenarios/scenario_01_apt/run?seed=42", {})
print("Running Investigation...")
inv = post_json("http://localhost:8000/api/investigations/run", {"analyst_question": "Investigate web-server-01."})
print("Investigation Complete. ID:", inv.get("investigation_id"))
'
```
