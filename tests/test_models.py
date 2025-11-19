"""Tests for data models."""

from datetime import datetime
import pytest
from src.models import (
    Receipt,
    Industry,
    TaxJurisdiction,
    CategorizationRequest,
    CategoryCorrection,
    BulkRecategorizationRequest
)


class TestReceipt:
    """Test Receipt model."""

    def test_create_receipt(self):
        """Test creating a basic receipt."""
        receipt = Receipt(
            vendor="Staples",
            amount=45.99,
            date=datetime(2024, 1, 15),
            description="Office supplies"
        )

        assert receipt.vendor == "Staples"
        assert receipt.amount == 45.99
        assert receipt.description == "Office supplies"
        assert receipt.tags == []
        assert receipt.industry == Industry.GENERAL

    def test_receipt_with_category(self):
        """Test receipt with category and confidence."""
        receipt = Receipt(
            vendor="Amazon",
            amount=125.50,
            date=datetime.now(),
            category="Office Supplies",
            confidence=0.92
        )

        assert receipt.category == "Office Supplies"
        assert receipt.confidence == 0.92

    def test_receipt_with_tags(self):
        """Test receipt with tags."""
        receipt = Receipt(
            vendor="Google",
            amount=500.00,
            date=datetime.now(),
            tags=["recurring", "tax_deductible"]
        )

        assert len(receipt.tags) == 2
        assert "recurring" in receipt.tags


class TestEnums:
    """Test enum types."""

    def test_industry_enum(self):
        """Test Industry enum values."""
        assert Industry.RESTAURANT == "restaurant"
        assert Industry.RETAIL == "retail"
        assert Industry.GENERAL == "general"

    def test_tax_jurisdiction_enum(self):
        """Test TaxJurisdiction enum values."""
        assert TaxJurisdiction.IRS_SCHEDULE_C == "irs_schedule_c"
        assert TaxJurisdiction.CRA == "cra"
        assert TaxJurisdiction.HMRC == "hmrc"


class TestCategorizationRequest:
    """Test CategorizationRequest model."""

    def test_create_request(self):
        """Test creating categorization request."""
        receipts = [
            Receipt(vendor="Test", amount=10.0, date=datetime.now())
        ]

        request = CategorizationRequest(
            receipts=receipts,
            industry=Industry.TECHNOLOGY,
            tax_jurisdiction=TaxJurisdiction.IRS_SCHEDULE_C
        )

        assert len(request.receipts) == 1
        assert request.industry == Industry.TECHNOLOGY
        assert request.tax_jurisdiction == TaxJurisdiction.IRS_SCHEDULE_C


class TestCategoryCorrection:
    """Test CategoryCorrection model."""

    def test_create_correction(self):
        """Test creating a category correction."""
        correction = CategoryCorrection(
            receipt_id="123",
            old_category="Other",
            new_category="Office Supplies"
        )

        assert correction.receipt_id == "123"
        assert correction.old_category == "Other"
        assert correction.new_category == "Office Supplies"
        assert isinstance(correction.timestamp, datetime)


class TestBulkRecategorizationRequest:
    """Test BulkRecategorizationRequest model."""

    def test_create_bulk_request(self):
        """Test creating bulk recategorization request."""
        request = BulkRecategorizationRequest(
            old_category="Misc",
            new_category="Office Supplies",
            receipt_ids=["1", "2", "3"]
        )

        assert request.old_category == "Misc"
        assert request.new_category == "Office Supplies"
        assert len(request.receipt_ids) == 3

    def test_bulk_request_all_receipts(self):
        """Test bulk request without specific IDs."""
        request = BulkRecategorizationRequest(
            old_category="Misc",
            new_category="Office Supplies"
        )

        assert request.receipt_ids is None
