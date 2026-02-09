import pytest
from app.classification.classifier import DocumentClassifier
from app.validation.validator import DataValidator
from app.core.types import IngestedDocument
from app.validation.schemas import DocumentType, OrderDocument, OrderTotals

def test_classifier_delivery_note():
    doc = IngestedDocument(
        pages=[],
        full_text="This is a Lieferschein for you",
        metadata={}
    )
    classifier = DocumentClassifier()
    assert classifier.classify(doc) == DocumentType.DELIVERY_NOTE

def test_classifier_order():
    doc = IngestedDocument(
        pages=[],
        full_text="Purchase Order #123",
        metadata={}
    )
    classifier = DocumentClassifier()
    # It might return ORDER or PURCHASE_ORDER depending on logic, my classifier returns ORDER for 'Order' keyword fallback
    assert classifier.classify(doc) == DocumentType.ORDER

def test_validation_logic():
    validator = DataValidator()
    
    # Valid model
    valid_order = OrderDocument(
        document_type=DocumentType.ORDER,
        quantity=1,
        items=[],
        totals=OrderTotals(net=100, tax=19, gross=119)
    )
    errors = validator.validate_business_rules(valid_order)
    assert len(errors) == 0

    # Invalid totals
    invalid_order = OrderDocument(
        document_type=DocumentType.ORDER,
        items=[],
        totals=OrderTotals(net=100, tax=19, gross=500)
    )
    errors = validator.validate_business_rules(invalid_order)
    assert len(errors) == 1
    assert "Totals mismatch" in errors[0]
