import base64
from typing import Any, Dict
from pdf_extractor import extract_pdf_from_bytes
import json

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    Simulated AWS Lambda handler.
    Expects `event["body"]` to contain base64-encoded PDF bytes.
    For now, this is just for local testing / structure.
    """
    try:
        body = event.get("body")
        if not body:
            return {
                "statusCode": 400,
                "body": "No body provided"
            }
        if event.get("isBase64Encoded", False):
            pdf_bytes = base64.b64decode(body)
        else:
            pdf_bytes = body if isinstance(body, (bytes, bytearray)) else body.encode("utf-8")

        text, tables_csv = extract_pdf_from_bytes(pdf_bytes)

        return {
            "statusCode": 200,
            "body": json.dumps({
                "success": True,
                "data": {
                    "text": text,
                    "tablesCsv": tables_csv,
                },
                "error": None,
            }),
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "body": json.dumps({
                "success": False,
                "data": None,
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": str(e),
                },
            }),
        }
    
if __name__ == "__main__":
    # Local test: read sample.pdf and simulate a Lambda event
    pdf_path = "src/sample.pdf"  # sample.pdf is in quickpdf_backend/
    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()

    # Simulate an API Gateway event with base64-encoded body
    import base64
    encoded = base64.b64encode(pdf_bytes).decode("utf-8")

    event = {
        "body": encoded,
        "isBase64Encoded": True,
    }

    result = lambda_handler(event, None)
    print("STATUS:", result.get("statusCode"))
    print("BODY PREVIEW:", str(result.get("body"))[:500])
