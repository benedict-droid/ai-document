from app.core.types import IngestedDocument
from app.validation.schemas import DocumentType

class DocumentClassifier:
    def classify(self, doc: IngestedDocument) -> DocumentType:
        text = doc.full_text.lower()
        
        # Heuristics - prioritized order
        
        if "lieferschein" in text or "delivery note" in text:
            return DocumentType.DELIVERY_NOTE
            
        if "rechnung" in text or "invoice" in text:
            # Sometimes invoices also say "order", so Invoice check should be before Order usually, 
            # or check "Invoice No" etc.
            return DocumentType.INVOICE
            
        if "bestellung" in text or "order" in text or "auftrag" in text:
            return DocumentType.ORDER
        
        # Default fallback
        return DocumentType.ORDER
