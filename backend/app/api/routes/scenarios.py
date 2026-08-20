from fastapi import APIRouter, HTTPException, Query, status
from typing import List, Dict, Any
from pydantic import BaseModel
from app.range.scenario_runner import scenario_runner, ScenarioStatus
from app.range.topology import range_topology, CyberRangeTopology

router = APIRouter(prefix="/api/scenarios", tags=["scenarios"])

class RunScenarioRequest(BaseModel):
    seed: int = 42

@router.get("", response_model=List[Dict[str, Any]])
def list_scenarios():
    """List available synthetic cyber range scenarios."""
    return scenario_runner.list_scenarios()

@router.get("/topology", response_model=CyberRangeTopology)
def get_cyber_range_topology():
    """Return synthetic cyber range network topology and host profiles."""
    return range_topology

@router.post("/{scenario_id}/run", response_model=ScenarioStatus)
def run_scenario(scenario_id: str, payload: RunScenarioRequest = RunScenarioRequest()):
    """Run a synthetic scenario deterministically and populate telemetry."""
    try:
        return scenario_runner.run_scenario(scenario_id=scenario_id, seed=payload.seed)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error executing scenario '{scenario_id}': {str(e)}"
        )

@router.post("/{scenario_id}/reset", response_model=ScenarioStatus)
def reset_scenario(scenario_id: str):
    """Reset scenario state and purge generated synthetic events from database."""
    try:
        return scenario_runner.reset_scenario(scenario_id=scenario_id)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error resetting scenario '{scenario_id}': {str(e)}"
        )

@router.get("/{scenario_id}/status", response_model=ScenarioStatus)
def get_scenario_status(scenario_id: str):
    """Query current execution status of a scenario."""
    return scenario_runner.get_status(scenario_id=scenario_id)
