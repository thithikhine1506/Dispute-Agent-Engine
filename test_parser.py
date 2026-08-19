import os
from src.extraction.parser import extract_receipt_data

# Test 1: Mock extraction mode (No API call required)
print("--- Running Test 1: Mock Receipt Parser ---")
mock_evidence = extract_receipt_data(image_input="data/samples/sample_receipt.jpg", use_mock=True)
print("✅ Mock Extraction Result:")
print(f"   Merchant:   {mock_evidence.merchant_name}")
print(f"   Total:      ${mock_evidence.total_amount}")
print(f"   Confidence: {mock_evidence.confidence_score}\n")

# Test 2: Live OpenAI API Key check
api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    print("--- Running Test 2: OPENAI_API_KEY Status ---")
    print("✅ API Key detected! Parser is ready for live vision extraction.")
else:
    print("ℹ️  OPENAI_API_KEY not detected in current shell session.")
