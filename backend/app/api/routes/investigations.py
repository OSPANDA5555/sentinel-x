from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from app.investigator.schemas import InvestigationState
from app.investigator.engine import ai_investigator_engine

router = APIRouter(prefix="/api/investigations", tags=["investigations"])

class StartInvestigationRequest(BaseModel):
    analyst_question: str
    investigation_id: Optional[str] = None

# In-memory store for investigation states
active_investigations: Dict[str, InvestigationState] = {}

@router.post("/run", response_model=InvestigationState)
def run_investigation(payload: StartInvestigationRequest):
    """Run structured AI investigation for an analyst question."""
    if not payload.analyst_question.strip():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Analyst question cannot be empty."
        )

    state = ai_investigator_engine.run_investigation(
        analyst_question=payload.analyst_question,
        investigation_id=payload.investigation_id
    )
    active_investigations[state.investigation_id] = state
    return state

@router.get("/{investigation_id}", response_model=InvestigationState)
def get_investigation_state(investigation_id: str):
    """Fetch active or completed investigation state by ID."""
    if investigation_id not in active_investigations:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Investigation '{investigation_id}' not found."
        )
    return active_investigations[investigation_id]
