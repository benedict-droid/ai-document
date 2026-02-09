from dataclasses import dataclass
from typing import List, Dict, Any, Optional

@dataclass
class DocumentPage:
    page_num: int
    text_lines: List[str]
    # Encoded tables as markdown or similar text representation for LLM
    tables: List[str] 
    raw_text: str

@dataclass
class IngestedDocument:
    pages: List[DocumentPage]
    full_text: str # Linearized text for classification
    metadata: Dict[str, Any]
