import os
import shutil
import tempfile
import logging
import json
from fastapi import FastAPI, HTTPException, File, UploadFile, Form
from pydantic import ValidationError
from src.extraction.schemas import DisputeClaim, DisputeEvaluationResult
from src.graph.workflow import dispute_app

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Dispute Resolution Agent API",
    description="Automated receipt evidence parsing and dispute decision engine with file upload support.",
    version="2.0.0",
)


@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "dispute-agent-engine"}


@app.post("/evaluate-dispute", response_model=DisputeEvaluationResult)
async def evaluate_dispute(
    claim_data: str = Form(
        ...,
        description="JSON string containing DisputeClaim attributes",
        example='{"dispute_id":"DSP-99201","transaction_id":"TXN-40291","customer_id":"CUST-883","claimed_amount":7.60,"claimed_date":"2018-03-22","reason_code":"INCORRECT_AMOUNT","merchant_name":"UNIHAKKA INTERNATIONAL SDN BHD"}'
    ),
    receipt_image: UploadFile = File(..., description="Uploaded receipt image file (JPG, PNG, WEBP)")
):
    """
    Accepts a dispute claim JSON string and an uploaded receipt image file,
    saves the image temporarily, passes it through the LangGraph state machine,
    and returns the decision verdict.
    """
    # 1. Parse JSON string into Pydantic model
    try:
        raw_json = json.loads(claim_data)
        claim = DisputeClaim(**raw_json)
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON format in claim_data: {e}")
    except ValidationError as e:
        raise HTTPException(status_code=422, detail=e.errors())

    # 2. Save uploaded file temporarily on disk for processing
    temp_dir = tempfile.mkdtemp()
    temp_file_path = os.path.join(temp_dir, receipt_image.filename or "receipt.jpg")

    try:
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(receipt_image.file, buffer)

        initial_state = {
            "claim": claim,
            "image_path": temp_file_path,
            "extracted_evidence": None,
            "amount_mismatch": False,
            "merchant_mismatch": False,
            "date_mismatch": False,
            "evaluation_result": None,
            "error_message": None,
        }

        # 3. Execute LangGraph workflow
        final_state = dispute_app.invoke(initial_state)
        evaluation_result = final_state.get("evaluation_result")

        if not evaluation_result:
            raise HTTPException(
                status_code=500,
                detail="Workflow completed without producing a decision result.",
            )

        return evaluation_result

    except Exception as e:
        logger.error(f"Error processing dispute evaluation: {e}")
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        # Cleanup temporary file and directory
        if os.path.exists(temp_file_path):
            os.remove(temp_file_path)
        if os.path.exists(temp_dir):
            os.rmdir(temp_dir)
