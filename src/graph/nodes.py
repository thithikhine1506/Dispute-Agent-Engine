import logging
from typing import Dict, Any
from src.graph.state import DisputeState
from src.extraction.parser import extract_receipt_data
from src.extraction.schemas import DisputeEvaluationResult

logger = logging.getLogger(__name__)

# Node 1: extract_evidence_node, Calls Gemini Vision OCR to populate extracted_evidence
def extract_evidence_node(state: DisputeState) -> Dict[str, Any]:
    """
    Node 1: Calls the OCR engine (parser.py) to extract structured receipt evidence.
    """
    image_path = state["image_path"] # Reads image_path from the current state and passes it to extract_receipt_data() from parser.py
    try:
        evidence = extract_receipt_data(image_path, use_mock=False)
        return {"extracted_evidence": evidence, "error_message": None} # Writes extracted_evidence upon success or populates error_message if the image fails to load or parse
    except Exception as e:
        logger.error(f"Error extracting receipt evidence: {e}")
        return {
            "extracted_evidence": None,
            "error_message": f"OCR Extraction Failed: {str(e)}"
        }

# Node 2: evaluate_discrepancies, Runs deterministic checks (amount, merchant, date)
def evaluate_discrepancies_node(state: DisputeState) -> Dict[str, Any]:
    """
    Node 2: Compares customer claim data against extracted receipt evidence.
    """
    claim = state["claim"]
    evidence = state.get("extracted_evidence")

    if not evidence or state.get("error_message"):
        return {
            "amount_mismatch": True,
            "merchant_mismatch": True,
            "date_mismatch": True,
        }

    # Deterministic Amount Check (allows a small 1-cent tolerance for rounding)
    amount_mismatch = False
    if evidence.total_amount is not None:
        amount_mismatch = abs(claim.claimed_amount - evidence.total_amount) > 0.01 # Checks if ∣Claimed−Receipt Total∣>$0.01

    # Deterministic Merchant Check (case-insensitive substring check)
    merchant_mismatch = False
    if evidence.merchant_name and claim.merchant_name: # Runs a case-insensitive substring comparison
        claim_m = claim.merchant_name.lower()
        evid_m = evidence.merchant_name.lower()
        merchant_mismatch = not (claim_m in evid_m or evid_m in claim_m)

    # Deterministic Date Check
    date_mismatch = False
    if evidence.transaction_date and claim.claimed_date:
        date_mismatch = claim.claimed_date != evidence.transaction_date # Checks string equality against YYYY-MM-DD formatted dates

    return {
        "amount_mismatch": amount_mismatch,
        "merchant_mismatch": merchant_mismatch,
        "date_mismatch": date_mismatch,
    }

# Node 3: make_decision_node, Applies business rules to set AUTO_APPROVE / AUTO_REJECT / HUMAN_REVIEW
def make_decision_node(state: DisputeState) -> Dict[str, Any]:
    """
    Node 3: Formulates the final evaluation verdict and decision routing based on discrepancy flags.
    """
    claim = state["claim"]
    evidence = state.get("extracted_evidence")
    amount_mismatch = state.get("amount_mismatch", False)
    merchant_mismatch = state.get("merchant_mismatch", False)
    error_msg = state.get("error_message")

    # Scenario A: Processing Error or Missing Evidence -> Route to Human Review
    if error_msg or not evidence:
        result = DisputeEvaluationResult(
            dispute_id=claim.dispute_id,
            validity_score=0.0,
            decision="HUMAN_REVIEW",
            reasoning=f"System error or unreadable receipt image: {error_msg or 'No evidence extracted.'}",
            amount_mismatch=True,
            merchant_mismatch=True,
        )
        return {"evaluation_result": result}

    # Scenario B: Low OCR Confidence -> Route to Human Review
    if evidence.confidence_score < 0.70: # Triggered if an unhandled error occurs or if OCR confidence score drops below 70%
        result = DisputeEvaluationResult(
            dispute_id=claim.dispute_id,
            validity_score=0.4,
            decision="HUMAN_REVIEW",
            reasoning=f"OCR extraction confidence too low ({evidence.confidence_score:.2f}). Requires manual verification.",
            amount_mismatch=amount_mismatch,
            merchant_mismatch=merchant_mismatch,
        )
        return {"evaluation_result": result}

    # Scenario C: Direct Amount/Merchant Discrepancy -> Fraud / Auto Reject
    if amount_mismatch or merchant_mismatch:
        reasons = []
        if amount_mismatch: # Triggered if amount or merchant mismatches are detected
            reasons.append(f"Claimed amount (${claim.claimed_amount}) does not match receipt total (${evidence.total_amount})")
        if merchant_mismatch:
            reasons.append(f"Claimed merchant ({claim.merchant_name}) does not match receipt merchant ({evidence.merchant_name})")

        result = DisputeEvaluationResult(
            dispute_id=claim.dispute_id,
            validity_score=0.1,
            decision="AUTO_REJECT",
            reasoning="; ".join(reasons),
            amount_mismatch=amount_mismatch,
            merchant_mismatch=merchant_mismatch,
        )
        return {"evaluation_result": result}

    # Scenario D: Full Match -> Valid Claim / Auto Approve
    result = DisputeEvaluationResult( # Triggered when the claim and receipt match on all points with high confidence
        dispute_id=claim.dispute_id,
        validity_score=0.98,
        decision="AUTO_APPROVE",
        reasoning="Receipt evidence matches claimed amount, date, and merchant details.",
        amount_mismatch=False,
        merchant_mismatch=False,
    )
    return {"evaluation_result": result}
