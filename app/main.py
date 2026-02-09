import json
import sys
from pydantic import ValidationError

from app.ingestion.parser import TextractParser
# from app.classification.classifier import DocumentClassifier # Legacy
from app.extraction.extractor import DataExtractor
from app.validation.profiler import ProfileDetector, ValidationEngine, DocumentProfile
from app.validation.schemas import CanonicalOrder, DocumentType
from app.output.writer import OutputWriter

def process_document(textract_path: str, output_path: str):
    print(f"Processing: {textract_path}")
    
    # 1. Ingestion
    with open(textract_path, 'r') as f:
        raw_data = json.load(f)
    
    parser = TextractParser()
    ingested_doc = parser.parse(raw_data)
    print("Ingestion complete. Extracted text length:", len(ingested_doc.full_text))
    
    # 2. Profiling (Layer 1)
    profile = ProfileDetector.detect(ingested_doc.full_text)
    print(f"Detected Profile: {profile.value}")
    
    # 3. Extraction (Layer 2)
    extractor = DataExtractor()
    try: 
        # We pass DocumentType.ORDER as a placeholder/default for now
        raw_extracted_data = extractor.extract(DocumentType.ORDER, ingested_doc)
        print("Extraction complete.")
    except Exception as e:
        print(f"Extraction failed: {e}")
        return

    # 4. Validation (Layer 3)
    try:
        # Convert raw dict to CanonicalOrder model
        canonical_order = CanonicalOrder(**raw_extracted_data)
        validation_errors = ValidationEngine.validate(canonical_order, profile)
        
        if validation_errors:
            print("Business Rule Violations:")
            for err in validation_errors:
                print(f"- {err}")
            print("Marking for Manual Review...")
        else:
            print("Validation passed. Order is clean.")
            
    except ValidationError as e:
        print(f"Schema Validation Errors:\n{e}")
        return

    # 5. Output
    writer = OutputWriter()
    writer.write_json(canonical_order, output_path)
    writer.print_summary(canonical_order)
    print(f"Result written to {output_path}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python -m app.main <input_textract.json> <output.json>")
        sys.exit(1)
    
    process_document(sys.argv[1], sys.argv[2])
