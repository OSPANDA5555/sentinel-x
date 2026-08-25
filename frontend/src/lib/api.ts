import { mockEngine } from "./mockData";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || (typeof window !== "undefined" && window.location.hostname === "localhost" ? "http://localhost:8000" : "");

export async function safeFetch<T>(
  endpoint: string,
  options: RequestInit = {},
  fallbackGenerator: () => T
): Promise<T> {
  // If API_BASE is empty (e.g. deployed on Vercel without external backend URL), immediately return rich fallback
  if (!API_BASE) {
    return fallbackGenerator();
  }

  try {
    const controller = new AbortController();
    const timeoutId = setTimeout(() => controller.abort(), 3500); // 3.5s timeout

    const res = await fetch(`${API_BASE}${endpoint}`, {
      ...options,
      signal: controller.signal,
    });
    clearTimeout(timeoutId);

    if (res.ok) {
      return await res.json();
    }
  } catch (err) {
    // If backend is unreachable or mixed-content error on HTTPS, fallback seamlessly
    console.warn(`[SENTINEL-X] Live API unreachable at ${endpoint}, utilizing client-side simulation engine.`);
  }

  return fallbackGenerator();
}

export const api = {
  getScenarioStatus: () =>
    safeFetch("/api/scenarios/scenario_01_apt/status", {}, mockEngine.getScenarioStatus),

  runScenario: (scenarioId: string = "scenario_01_apt", seed: number = 42) =>
    safeFetch(
      `/api/scenarios/${scenarioId}/run?seed=${seed}`,
      { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" },
      () => mockEngine.runScenario(scenarioId)
    ),

  resetScenario: (scenarioId: string = "scenario_01_apt") =>
    safeFetch(
      `/api/scenarios/${scenarioId}/reset`,
      { method: "POST", headers: { "Content-Type": "application/json" }, body: "{}" },
      () => mockEngine.resetScenario(scenarioId)
    ),

  runInvestigation: (question: string) =>
    safeFetch(
      "/api/investigations/run",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ analyst_question: question }),
      },
      () => mockEngine.runInvestigation(question)
    ),

  extractEvidence: (investigationId: string = "default") =>
    safeFetch(
      "/api/evidence/extract",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ investigation_id: investigationId }),
      },
      () => ({ total_events: 130, extracted_evidence_count: 130, clusters_count: 8, indicators_count: 7 })
    ),

  getTimeline: (investigationId: string = "default") =>
    safeFetch(`/api/evidence/timeline/${investigationId}`, {}, mockEngine.getTimeline),

  getIndicators: (investigationId: string = "default") =>
    safeFetch(`/api/evidence/indicators/${investigationId}`, {}, mockEngine.getIndicators),

  getAttackGraph: (investigationId: string = "default") =>
    safeFetch(`/api/evidence/graph/${investigationId}`, {}, mockEngine.getAttackGraph),

  generateReport: (investigationId: string = "default") =>
    safeFetch(
      "/api/reports/generate",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ investigation_id: investigationId }),
      },
      mockEngine.getReport
    ),

  runGuardBenchmark: (scenarioId: string = "scenario_01_apt") =>
    safeFetch(
      "/api/guard/run-benchmark",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenario_id: scenarioId }),
      },
      mockEngine.runGuardBenchmark
    ),

  runEvaluation: (scenarioId: string = "scenario_01_apt", mode: string = "normal", seed: number = 42) =>
    safeFetch(
      "/api/evaluations/run",
      {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenario_id: scenarioId, mode, seed }),
      },
      () => mockEngine.runEvaluation(scenarioId, mode, seed)
    ),

  compareEvaluation: (scenarioId: string = "scenario_01_apt", seed: number = 42) =>
    safeFetch(
      `/api/evaluations/compare?scenario_id=${scenarioId}&seed=${seed}`,
      {},
      () => mockEngine.getEvaluationCompare(scenarioId, seed)
    ),
};
