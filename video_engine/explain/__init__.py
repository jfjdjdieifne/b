"""Visual explanation intelligence: research dossier -> verified explanation plan."""
from .dossier import (
    CausalEdge,
    Claim,
    Concept,
    Dossier,
    DossierError,
    Source,
    ValidationReport,
    topological_order,
    validate_dossier,
)
from .strategy import REPRESENTATIONS, RepresentationChoice, choose_representation
from .compiler import ExplanationPlan, compile_explanation, explain_plan

__all__ = [
    "CausalEdge",
    "Claim",
    "Concept",
    "Dossier",
    "DossierError",
    "Source",
    "ValidationReport",
    "topological_order",
    "validate_dossier",
    "REPRESENTATIONS",
    "RepresentationChoice",
    "choose_representation",
    "ExplanationPlan",
    "compile_explanation",
    "explain_plan",
]
