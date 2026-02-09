from typing import Dict, Any, Union, List
from pydantic import ValidationError
from app.validation.schemas import DocumentType, DeliveryNoteDocument, ComplexOrderDocument

class DataValidator:
    def validate_schema(self, doc_type: DocumentType, data: Dict[str, Any]) -> Union[ComplexOrderDocument, DeliveryNoteDocument]:
        if doc_type == DocumentType.DELIVERY_NOTE:
            return DeliveryNoteDocument(**data)
        else:
            return ComplexOrderDocument(**data)

    def validate_business_rules(self, model: Union[ComplexOrderDocument, DeliveryNoteDocument]) -> List[str]:
        errors = []
        
        if isinstance(model, ComplexOrderDocument):
            # Check Grand Total Integrity
            calculated_grand_total = 0
            
            for i, item in enumerate(model.items):
                item_qty = 0
                for c_qty in item.color_quantities:
                    item_qty += c_qty.quantity
                    if c_qty.quantity < 0:
                        errors.append(f"Item {item.article_id} Size {item.size_code} Color {c_qty.color_code} has negative quantity")
                
                calculated_grand_total += item_qty
                
                # Check Item Total match (if source provided total_quantity)
                if item.total_quantity > 0 and item.total_quantity != item_qty:
                     errors.append(f"Item {item.article_id} total mismatch: Sum({item_qty}) != Stated({item.total_quantity})")
            
            if model.order_summary.grand_total_quantity > 0:
                if model.order_summary.grand_total_quantity != calculated_grand_total:
                     errors.append(f"Grand Total mismatch: Calculated({calculated_grand_total}) != Stated({model.order_summary.grand_total_quantity})")
                    
        elif isinstance(model, DeliveryNoteDocument):
             for i, item in enumerate(model.items):
                if item.quantity <= 0:
                    errors.append(f"Item {i+1} ({item.article_number}) has invalid quantity: {item.quantity}")

        return errors
