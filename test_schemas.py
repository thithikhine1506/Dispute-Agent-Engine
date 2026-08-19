# This script is a validation test that verifies your Pydantic data models work correctly before integrating them into the broader LangGraph agent workflow.
import json
from src.extraction.schemas import DisputeClaim, ExtractedEvidence, DisputeEvaluationResult # Pydantic handles type validation and structure enforcement.

# Test 1: Load dispute claim from mock DB
with open("data/disputes_db.json", "r") as f:
    raw_claims = json.load(f)

claim = DisputeClaim(**raw_claims[0])
print(" DisputeClaim parsed successfully:")
print(f"   Dispute ID: {claim.dispute_id} | Amount: ${claim.claimed_amount}")

# Test 2: Instantiating OCR Output directly
evidence = ExtractedEvidence(
    merchant_name="Target Store #1024",
    transaction_date="2024-03-15",
    total_amount=45.00,
    line_items=["Groceries", "Household Supplies"],
    confidence_score=0.95
)
print("\n ExtractedEvidence instantiated successfully:")
print(f"   Merchant: {evidence.merchant_name} | Total: ${evidence.total_amount}")


