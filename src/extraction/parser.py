import os
import base64
from typing import Optional
from langchain_core.messages import HumanMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from src.extraction.schemas import ExtractedEvidence


def encode_image_to_base64(image_path: str) -> str:
    """Converts a local image file to a base64 encoded string."""
    with open(image_path, "rb") as image_file:
        return base64.b64encode(image_file.read()).decode("utf-8")


def extract_receipt_data(image_path: str, use_mock: bool = False) -> ExtractedEvidence:
    """
    Extracts structured receipt evidence from an image using Google Gemini Vision.
    """
    if use_mock:
        return ExtractedEvidence(
            merchant_name="Target Store #1024",
            transaction_date="2024-03-15",
            total_amount=45.00,
            subtotal=40.00,
            tax_amount=5.00,
            line_items=["Household Supplies", "Groceries"],
            confidence_score=0.98,
        )

    base64_image = encode_image_to_base64(image_path)

    llm = ChatGoogleGenerativeAI(
        model="gemini-3.6-flash"
    )

    structured_llm = llm.with_structured_output(ExtractedEvidence)

    prompt = """
    Analyze this receipt image carefully and extract all key billing information.
    Provide the exact merchant/business name, transaction date (YYYY-MM-DD), total monetary amount, 
    subtotal, tax amount, and line items. Provide a confidence score from 0.0 to 1.0 based on clarity.
    """

    message = HumanMessage(
        content=[
            {"type": "text", "text": prompt},
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}
            }
        ]
    )

    result: ExtractedEvidence = structured_llm.invoke([message])
    return result
