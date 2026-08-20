from app.reporting.generator import IncidentReportPayload

class ReportExporter:
    """Exports structured Incident Reports into Markdown and HTML formats."""

    @classmethod
    def export_to_markdown(cls, report: IncidentReportPayload) -> str:
        md = []
        md.append(f"# INCIDENT INVESTIGATION REPORT: {report.report_id}")
        md.append(f"**Classification:** `{report.classification}`  ")
        md.append(f"**Investigation ID:** `{report.investigation_id}`  ")
        md.append(f"**Generated At:** `{report.generated_at.isoformat()}`  ")
        md.append(f"**Overall Confidence:** `{(report.confidence_score * 100):.0f}%`  \n")
        md.append("---\n")

        md.append("## 1. Executive Summary")
        md.append(report.executive_summary + "\n")

        md.append("## 2. Incident Overview")
        md.append(report.incident_overview + "\n")

        md.append("## 3. Affected Assets")
        for asset in report.affected_assets:
            md.append(f"- **Host:** `{asset}`")
        md.append("")

        md.append("## 4. Initial Access Vector")
        md.append(report.initial_access + "\n")

        md.append("## 5. MITRE ATT&CK Framework Mapping")
        md.append("| Tactic | Technique | ID | Confidence | Reason |")
        md.append("|---|---|---|---|---|")
        for m in report.mitre_mappings:
            md.append(f"| {m.tactic} | {m.technique} | `{m.technique_id}` | {(m.confidence * 100):.0f}% | {m.reason} |")
        md.append("")

        md.append("## 6. Three-Tier Epistemology Analysis")
        md.append("### A. DIRECTLY OBSERVED TELEMETRY")
        for obs in report.epistemology.observed:
            md.append(f"- [OBSERVED] {obs}")
        md.append("\n### B. INFERRED ATTACK PATTERNS")
        for inf in report.epistemology.inferred:
            md.append(f"- [INFERRED] {inf}")
        md.append("\n### C. UNKNOWN & UNRECORDED GAPS")
        for unk in report.epistemology.unknown:
            md.append(f"- [UNKNOWN] {unk}")
        md.append("")

        md.append("## 7. Threat Indicators of Compromise (IOCs)")
        md.append("| Type | Indicator Value | Context |")
        md.append("|---|---|---|")
        for ind in report.indicators:
            md.append(f"| `{ind.type}` | `{ind.value}` | {ind.context or 'N/A'} |")
        md.append("")

        md.append("## 8. Containment & Remediation Considerations")
        for item in report.containment_considerations:
            md.append(f"- {item}")
        md.append("")

        md.append("## 9. Recommended Next Investigation Steps")
        for item in report.recommended_investigation:
            md.append(f"- {item}")
        md.append("")

        md.append("## 10. Evidence Citation Index")
        for tag, evid in report.evidence_citation_map.items():
            md.append(f"- **{tag}**: Evidence ID `{evid}`")

        return "\n".join(md)

    @classmethod
    def export_to_html(cls, report: IncidentReportPayload) -> str:
        md_content = cls.export_to_markdown(report)
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>SENTINEL-X Incident Report: {report.report_id}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; background-color: #000; color: #EDEDED; line-height: 1.6; padding: 40px; max-width: 900px; margin: 0 auto; }}
  .watermark {{ background: #991b1b; color: #fff; padding: 12px; border-radius: 4px; font-weight: bold; text-align: center; margin-bottom: 30px; letter-spacing: 1px; font-size: 13px; }}
  h1 {{ color: #fff; border-bottom: 1px solid #333; padding-bottom: 10px; font-size: 24px; }}
  h2 {{ color: #fff; border-bottom: 1px solid #222; padding-bottom: 6px; margin-top: 30px; font-size: 18px; }}
  h3 {{ color: #a3a3a3; font-size: 14px; margin-top: 20px; }}
  table {{ width: 100%; border-collapse: collapse; margin: 15px 0; font-size: 13px; }}
  th, td {{ border: 1px solid #262626; padding: 8px 12px; text-align: left; }}
  th {{ background-color: #111; color: #fff; font-weight: 600; }}
  code {{ background: #171717; color: #10b981; padding: 2px 6px; border-radius: 3px; font-family: monospace; font-size: 12px; }}
  ul {{ padding-left: 20px; font-size: 13px; color: #a3a3a3; }}
  li {{ margin-bottom: 6px; }}
  .tag {{ color: #10b981; font-weight: bold; }}
</style>
</head>
<body>
<div class="watermark">{report.classification}</div>
<h1>INCIDENT INVESTIGATION REPORT: {report.report_id}</h1>
<p><strong>Investigation ID:</strong> <code>{report.investigation_id}</code> | <strong>Confidence:</strong> <code>{(report.confidence_score * 100):.0f}%</code> | <strong>Generated:</strong> <code>{report.generated_at.strftime('%Y-%m-%d %H:%M:%S UTC')}</code></p>
<h2>1. Executive Summary</h2>
<p>{report.executive_summary}</p>
<h2>2. Incident Overview</h2>
<p>{report.incident_overview}</p>
<h2>3. Initial Access Vector</h2>
<p>{report.initial_access}</p>
<h2>4. Three-Tier Epistemology Analysis</h2>
<h3>A. Directly Observed Telemetry</h3>
<ul>{"".join(f"<li>{obs}</li>" for obs in report.epistemology.observed)}</ul>
<h3>B. Inferred Attack Patterns</h3>
<ul>{"".join(f"<li>{inf}</li>" for inf in report.epistemology.inferred)}</ul>
<h3>C. Unknown Gaps</h3>
<ul>{"".join(f"<li>{unk}</li>" for unk in report.epistemology.unknown)}</ul>
<h2>5. Containment Considerations</h2>
<ul>{"".join(f"<li>{c}</li>" for c in report.containment_considerations)}</ul>
<h2>6. Evidence Citation Index</h2>
<ul>{"".join(f"<li><strong>{tag}</strong>: Evidence ID <code>{evid}</code></li>" for tag, evid in report.evidence_citation_map.items())}</ul>
</body>
</html>"""

report_exporter = ReportExporter()
