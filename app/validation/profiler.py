
from enum import Enum
from typing import List, Dict, Any
from app.validation.schemas import CanonicalOrder

class DocumentProfile(str, Enum):
    STANDARD = "standard"
    KAUFLAND_EDI = "kaufland_edi"
    WIBU_MANUAL = "wibu_manual"

class ProfileDetector:
    @staticmethod
    def detect(text: str) -> DocumentProfile:
        text_lower = text.lower()
        
        # Heuristics for Kaufland
        # - "Kaufland"
        # - Specific GLN sequences if known (e.g. 4300175690768)
        if "kaufland" in text_lower or "4300175690768" in text:
            return DocumentProfile.KAUFLAND_EDI
            
        # Heuristics for WiBU
        if "wibu" in text_lower:
            return DocumentProfile.WIBU_MANUAL
            
        return DocumentProfile.STANDARD

class ValidationEngine:
    @staticmethod
    def validate(order: CanonicalOrder, profile: DocumentProfile) -> List[str]:
        errors = []
        
        # --- Universal Rules (Apply to all) ---
        if not order.items:
            errors.append("Order must have at least one item.")
            
        # --- Profile-Specific Rules ---
        if profile == DocumentProfile.KAUFLAND_EDI:
            if not order.buyer_gln:
                errors.append("Critical (EDI): Buyer GLN is required.")
            if not order.delivery_gln:
                errors.append("Critical (EDI): Delivery GLN is required.")
            if not order.order_number:
                errors.append("Critical (EDI): Order Number is required.")
                
        elif profile == DocumentProfile.WIBU_MANUAL:
            if not order.buyer_name:
                errors.append("Manual Order: Buyer Name is required.")
        
        # --- Logic Checks (Math) ---
        # existing total check logic can go here
        
        return errors

