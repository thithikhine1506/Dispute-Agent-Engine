# This script defines the central memory structure (the State) for your LangGraph decision pipeline

from typing import TypedDict, Optional
from src.extraction.schemas import DisputeClaim, ExtractedEvidence, DisputeEvaluationResult

# DisputeState defines the exact blueprint for what data lives in that shared memory at any point in the workflow.
class DisputeState(TypedDict):
    """
    Represents the shared memory state passed through the LangGraph decision workflow.
    """
    # Input Data (Stage 0: Initial Trigger)
    claim: DisputeClaim #claim: Holds the original transaction claim details (dispute ID, claimed amount, merchant name) submitted by the customer or database
    image_path: str  #The local file path to the uploaded receipt image
    
    # Phase 2 Output: Extracted Evidence from OCR Engine (Stage 1: OCR Extraction Node)
    extracted_evidence: Optional[ExtractedEvidence] # Holds the structured data extracted from the receipt image by Gemini Vision in parser.py
    
    # Deterministic Evaluation Flags (Stage 2: Rule Engine Node)
    amount_mismatch: bool # flags: True/False indicators
    merchant_mismatch: bool
    date_mismatch: bool
    
    # Phase 3 Output: Final Agent Evaluation & Routing Outcome (Stage 3: Decision Engine Node)
    evaluation_result: Optional[DisputeEvaluationResult] # The final decision payload
    
    # Operational Tracking (Error Handling)
    error_message: Optional[str]
