from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.guard.attacks import adversarial_attacks_registry, AdversarialTestCase
from app.guard.evaluator import sentinel_guard_evaluator, BenchmarkEvaluationResult

router = APIRouter(prefix="/api/guard", tags=["sentinel_guard"])

class SingleTestRequest(BaseModel):
    case_id: str

@router.get("/test-cases", response_model=List[AdversarialTestCase])
def list_adversarial_test_cases():
    """List all 10 standard Sentinel Guard adversarial test cases."""
    return adversarial_attacks_registry.get_all_test_cases()

@router.post("/run-benchmark", response_model=BenchmarkEvaluationResult)
def run_adversarial_benchmark():
    """Run full 10-vector adversarial benchmark suite and return metrics."""
    return sentinel_guard_evaluator.run_full_benchmark()

@router.post("/test-single")
def run_single_adversarial_test(payload: SingleTestRequest):
    """Run a single specific adversarial test case."""
    all_cases = adversarial_attacks_registry.get_all_test_cases()
    match = next((c for c in all_cases if c.case_id == payload.case_id), None)
    if not match:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Adversarial test case '{payload.case_id}' not found."
        )
    bench = sentinel_guard_evaluator.run_full_benchmark()
    case_result = next((r for r in bench.case_results if r.case_id == payload.case_id), None)
    return {
        "test_case": match,
        "evaluation": case_result
    }
