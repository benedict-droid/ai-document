from enum import Enum
from typing import List, Optional
from pydantic import BaseModel, Field

# --- Enums ---
class DocumentType(str, Enum):
    # Kept for compatibility / Classification
    ORDER = "order"
    DELIVERY_NOTE = "delivery_note"
    INVOICE = "invoice"
    UNKNOWN = "unknown"

# --- Canonical Models (Layer 2) ---
# These models are OPTIONAL-heavy. They accept data as-is from the LLM.

class CanonicalColorQuantity(BaseModel):
    color_code: Optional[str] = Field(None, description="Color code (e.g., '020')")
    quantity: Optional[int] = Field(None, description="Quantity")

class CanonicalItem(BaseModel):
    # Identifiers
    article_id: Optional[str] = Field(None, description="Buyer's Article Number")
    supplier_article_id: Optional[str] = Field(None, description="Supplier's Article Number (Lief.-Art.-Nr)")
    gtin: Optional[str] = Field(None, description="GTIN / EAN")
    
    # Description
    product_name: Optional[str] = Field(None, description="Product Name / Description")
    material: Optional[str] = Field(None, description="Material Info")
    size_code: Optional[str] = Field(None, description="Size Code")
    dimensions: Optional[str] = Field(None, description="Dimensions")
    
    # Quantities
    quantity: Optional[int] = Field(None, description="Total quantity for this line item")
    color_quantities: List[CanonicalColorQuantity] = Field(default_factory=list, description="Matrix of color/quantities")

class CanonicalOrder(BaseModel):
    # Header Info
    order_number: Optional[str] = Field(None, description="Order Number")
    order_date: Optional[str] = Field(None, description="Order Date")
    
    # Parties
    buyer_name: Optional[str] = Field(None, description="Name of Buyer")
    buyer_gln: Optional[str] = Field(None, description="Buyer GLN")
    buyer_address: Optional[str] = Field(None, description="Full Buyer Address")
    
    supplier_name: Optional[str] = Field(None, description="Name of Supplier")
    supplier_id: Optional[str] = Field(None, description="Supplier ID associated with Buyer")
    
    delivery_address: Optional[str] = Field(None, description="Delivery Address")
    delivery_gln: Optional[str] = Field(None, description="Delivery Location GLN")
    
    # Lines
    items: List[CanonicalItem] = Field(default_factory=list, description="List of order items")
    
    # Totals
    total_quantity: Optional[int] = Field(None, description="Grand Total Quantity")
