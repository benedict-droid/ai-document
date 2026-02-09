import json
from enum import Enum
from typing import Dict, Any, Union, List, Optional
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from app.ingestion.parser import TextractParser
from app.extraction.extractor import DataExtractor
from app.validation.profiler import ProfileDetector, ValidationEngine, DocumentProfile
from app.validation.schemas import CanonicalOrder

app = FastAPI(title="Document AI API")

# Enable CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, restrict this
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ExtractionResponse(BaseModel):
    document_type: str
    data: CanonicalOrder
    validation_errors: List[str]

@app.post("/api/extract", response_model=ExtractionResponse)
async def extract_document(file: UploadFile = File(...)):
    try:
        content = await file.read()
        textract_json = json.loads(content)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid JSON file")

    try:
        # 1. Ingestion
        parser = TextractParser()
        ingested_doc = parser.parse(textract_json)
        
        # 2. Profiling (Layer 1)
        profile = ProfileDetector.detect(ingested_doc.full_text)
        
        # 3. Extraction (Layer 2)
        extractor = DataExtractor()
        # We pass DocumentType.ORDER but internally it uses CanonicalOrder
        raw_data = extractor.extract(DocumentType.ORDER, ingested_doc)
        
        # 4. Validation (Layer 3)
        # Convert raw dict to CanonicalOrder model
        try:
            canonical_order = CanonicalOrder(**raw_data)
            validation_errors = ValidationEngine.validate(canonical_order, profile)
        except Exception as e:
            validation_errors = [f"Schema Error: {str(e)}"]
            # Fallback: create empty or partial order to return structure
            canonical_order = CanonicalOrder()

        return ExtractionResponse(
            document_type=profile.value,
            data=canonical_order,
            validation_errors=validation_errors
        )
        
    except Exception as e:
        print(f"Pipeline Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/save")
async def save_document(data: Dict[str, Any]):
    # Mock save to DB
    print("SAVING DOCUMENT:", json.dumps(data, indent=2))
    return {"status": "success", "message": "Document saved successfully"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
