from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
from app.schemas.domain import Investigation, ToolExecution
from app.core.logging import logger

class AIProvider(ABC):
    """Provider-Agnostic AI Interface for SENTINEL-X AI Investigator."""

    @abstractmethod
    async def analyze_investigation(self, investigation: Investigation, context_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze investigation context and produce hypothesis or tool call plan."""
        pass

    @abstractmethod
    async def synthesize_finding(self, investigation_id: str, evidence_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Synthesize findings from validated evidence."""
        pass

class MockAIProvider(AIProvider):
    """Deterministic Mock AI Provider for testing and offline analysis."""

    def __init__(self, model_name: str = "mock-sentinel-v1"):
        self.model_name = model_name
        logger.info(f"Initialized MockAIProvider with model: {self.model_name}")

    async def analyze_investigation(self, investigation: Investigation, context_events: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "model": self.model_name,
            "hypothesis": f"Hypothesis for question: {investigation.question}",
            "recommended_tool": "search_auth_events",
            "recommended_arguments": {"host": "srv-domain-controller-01"},
            "confidence": 0.85
        }

    async def synthesize_finding(self, investigation_id: str, evidence_list: List[Dict[str, Any]]) -> Dict[str, Any]:
        return {
            "model": self.model_name,
            "investigation_id": investigation_id,
            "title": "Suspicious Authentication Anomaly Detected",
            "severity": "HIGH",
            "confidence": 0.90,
            "description": "Mock AI provider synthesized finding based on evidence provenance.",
            "recommendations": ["Isolate user credentials", "Audit domain controller security logs"]
        }

def get_ai_provider(provider_type: str = "mock", model_name: str = "sentinel-investigator-v1") -> AIProvider:
    """Factory function for instantiating AI providers without vendor lock-in."""
    if provider_type.lower() in ["mock", "test", "offline"]:
        return MockAIProvider(model_name=model_name)
    # Stubs for future real providers (Google Gemini / OpenAI / Claude)
    logger.info(f"Requested provider '{provider_type}' defaulting to MockAIProvider for Phase 1.")
    return MockAIProvider(model_name=model_name)
