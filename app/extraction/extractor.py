import json
from typing import Dict, Any, Type
from openai import OpenAI
from pydantic import BaseModel
from app.core.config import settings
from app.core.types import IngestedDocument
from app.validation.schemas import DocumentType, CanonicalOrder

class DataExtractor:
    def __init__(self):
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY)

    def extract(self, doc_type: DocumentType, doc: IngestedDocument) -> Dict[str, Any]:
        # Using Canonical Schema for ALL orders
        schema_model = CanonicalOrder
        json_schema = schema_model.model_json_schema()
        
        context_text = f"--- RAW TEXT ---\n{doc.full_text}\n\n--- DETECTED TABLES ---\n"
        for page in doc.pages:
            for table in page.tables:
                context_text += f"\n[Table on Page {page.page_num}]\n{table}\n"

        # Simplified System Prompt for Canonical Extraction
        system_prompt = f"""You are an expert document understanding AI.
Task: Extract structured data from the document into the provided JSON Schema.

--------------------
SCHEMA:
--------------------
{json.dumps(json_schema, indent=2)}

--------------------
RULES:
--------------------
1. Extract EXACTLY what you see. Do not invent data.
2. If a field is missing in the document, return null.
3. For 'items', capture all line items.
4. **Distinguish `supplier_article_id` (Lief.-Art.-Nr) from `article_id` (Buyer Art No) and `color_code`.**
5. `supplier_article_id` is usually long (e.g., 560965...), `size_code` is often 5-digits (40500), `color_code` is short (020).
6. Ignore distinct 'Inhalt' headers if they are just pack sizes, unless they map to quantity.
7. Return VALID JSON only.
"""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4o", 
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": context_text}
                ],
                response_format={"type": "json_object"}
            )
            
            content = response.choices[0].message.content
            if not content:
                raise ValueError("Empty response from LLM")
                
            return json.loads(content)
            
        except Exception as e:
            print(f"Error during extraction: {e}")
            raise
