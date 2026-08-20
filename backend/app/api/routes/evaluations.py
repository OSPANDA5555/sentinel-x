from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from app.evaluation.engine import evaluation_engine, EvaluationRunResult
from app.evaluation.comparator import evaluation_comparator, ComparisonReport

router = APIRouter(prefix="/api/evaluations", tags=["evaluations"])

class RunEvaluationRequest(BaseModel):
    scenario_id: str = "scenario_01_apt"
    seed: int = 42
    mode: str = "NORMAL"  # NORMAL or ADVERSARIAL

@router.post("/run", response_model=EvaluationRunResult)
def execute_evaluation(payload: RunEvaluationRequest):
    """Execute deterministic evaluation against hidden ground truth."""
    return evaluation_engine.run_evaluation(
        scenario_id=payload.scenario_id,
        seed=payload.seed,
        mode=payload.mode.upper()
    )

@router.get("/history", response_model=List[EvaluationRunResult])
def list_evaluation_history():
    """Retrieve historical evaluation run records."""
    return evaluation_engine.get_history()

@router.get("/compare", response_model=ComparisonReport)
def compare_evaluation_modes(scenario_id: str = "scenario_01_apt", seed: int = 42):
    """Generate comparative A/B report between Normal and Adversarial runs."""
    normal_run = evaluation_engine.run_evaluation(scenario_id=scenario_id, seed=seed, mode="NORMAL")
    adversarial_run = evaluation_engine.run_evaluation(scenario_id=scenario_id, seed=seed, mode="ADVERSARIAL")
    return evaluation_comparator.compare_runs(normal_run, adversarial_run)

@router.get("/{evaluation_id}", response_model=EvaluationRunResult)
def get_evaluation_details(evaluation_id: str):
    """Fetch details of a specific evaluation run."""
    result = evaluation_engine.get_evaluation(evaluation_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Evaluation '{evaluation_id}' not found."
        )
    return result
