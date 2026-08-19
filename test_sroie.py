import os
import glob
from src.extraction.parser import extract_receipt_data

# Explicitly search inside data/samples/train_img/ as well as recursive subfolders
sample_images = glob.glob("data/samples/train_img/*.jpg") + glob.glob("**/*.jpg", recursive=True)
sample_images = [img for img in sample_images if "venv" not in img and ".git" not in img]

if not sample_images:
    print("❌ No .jpg images found.")
    exit(1)

test_image_path = sample_images[0]
print(f"📸 Found receipt image: {test_image_path}")

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    print("⚠️  OPENAI_API_KEY is not set in this terminal session.")
    print("   Run: export OPENAI_API_KEY=\"your-key\" first.")
    exit(1)

print("🚀 Sending SROIE receipt to OpenAI gpt-4o-mini Vision...")
extracted = extract_receipt_data(test_image_path, use_mock=False)

print("==========================================")
print("   SROIE RECEIPT EXTRACTION RESULT")
print("==========================================")
print(f"Merchant Name:    {extracted.merchant_name}")
print(f"Transaction Date: {extracted.transaction_date}")
print(f"Total Amount:     ${extracted.total_amount}")
print(f"Subtotal Amount:  ${extracted.subtotal}")
print(f"Tax Amount:       ${extracted.tax_amount}")
print(f"Line Items:       {extracted.line_items}")
print(f"Confidence Score: {extracted.confidence_score}")
print("==========================================")
