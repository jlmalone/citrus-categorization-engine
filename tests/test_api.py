"""Tests for FastAPI endpoints."""

from datetime import datetime
import pytest
from fastapi.testclient import TestClient
from src.api import app
from src.models import Industry, TaxJurisdiction


client = TestClient(app)


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_root_endpoint(self):
        """Test root health check."""
        response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["service"] == "Citrus Categorization Engine"
        assert data["status"] == "operational"


class TestCategorizationEndpoint:
    """Test categorization endpoints."""

    def test_categorize_receipts(self):
        """Test receipt categorization."""
        request_data = {
            "receipts": [
                {
                    "vendor": "Staples",
                    "amount": 45.99,
                    "date": "2024-01-15T10:00:00",
                    "description": "Office supplies"
                }
            ],
            "industry": "general"
        }

        response = client.post("/categorize", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert len(data["receipts"]) == 1
        assert data["receipts"][0]["category"] is not None
        assert data["receipts"][0]["confidence"] is not None

    def test_categorize_with_tax_jurisdiction(self):
        """Test categorization with tax mapping."""
        request_data = {
            "receipts": [
                {
                    "vendor": "Office Depot",
                    "amount": 75.00,
                    "date": "2024-01-15T10:00:00",
                    "description": "Paper and pens"
                }
            ],
            "industry": "general",
            "tax_jurisdiction": "irs_schedule_c"
        }

        response = client.post("/categorize", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert data["receipts"][0]["tax_category"] is not None

    def test_categorize_multiple_receipts(self):
        """Test categorizing multiple receipts."""
        request_data = {
            "receipts": [
                {
                    "vendor": "Amazon",
                    "amount": 125.00,
                    "date": "2024-01-15T10:00:00"
                },
                {
                    "vendor": "Shell",
                    "amount": 50.00,
                    "date": "2024-01-16T14:30:00"
                },
                {
                    "vendor": "Starbucks",
                    "amount": 5.50,
                    "date": "2024-01-17T08:15:00"
                }
            ],
            "industry": "general"
        }

        response = client.post("/categorize", json=request_data)

        assert response.status_code == 200
        data = response.json()
        assert len(data["receipts"]) == 3
        assert all(r["category"] is not None for r in data["receipts"])


class TestCorrectionEndpoint:
    """Test category correction endpoints."""

    def test_correct_category(self):
        """Test submitting a category correction."""
        # First categorize a receipt
        categorize_request = {
            "receipts": [
                {
                    "vendor": "Test Vendor",
                    "amount": 100.00,
                    "date": "2024-01-15T10:00:00"
                }
            ],
            "industry": "general"
        }

        cat_response = client.post("/categorize", json=categorize_request)
        receipt_id = cat_response.json()["receipts"][0]["id"]

        # Submit correction
        correction_request = {
            "receipt_id": receipt_id,
            "old_category": "Other",
            "new_category": "Office Supplies",
            "timestamp": "2024-01-15T11:00:00"
        }

        response = client.post("/correct", json=correction_request)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["receipt_id"] == receipt_id

    def test_correct_nonexistent_receipt(self):
        """Test correcting a receipt that doesn't exist."""
        correction_request = {
            "receipt_id": "nonexistent-id",
            "old_category": "Other",
            "new_category": "Office Supplies",
            "timestamp": "2024-01-15T11:00:00"
        }

        response = client.post("/correct", json=correction_request)

        assert response.status_code == 404


class TestBulkRecategorization:
    """Test bulk recategorization."""

    def test_bulk_recategorize(self):
        """Test bulk recategorization."""
        # First create some receipts
        categorize_request = {
            "receipts": [
                {
                    "vendor": "Vendor A",
                    "amount": 50.00,
                    "date": "2024-01-15T10:00:00",
                    "category": "Other"
                },
                {
                    "vendor": "Vendor B",
                    "amount": 75.00,
                    "date": "2024-01-16T10:00:00",
                    "category": "Other"
                }
            ],
            "industry": "general"
        }

        client.post("/categorize", json=categorize_request)

        # Bulk recategorize
        bulk_request = {
            "old_category": "Other",
            "new_category": "Office Supplies"
        }

        response = client.post("/bulk-recategorize", json=bulk_request)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["updated_count"] >= 0


class TestDuplicateDetection:
    """Test duplicate detection endpoints."""

    def test_detect_duplicates(self):
        """Test duplicate detection."""
        receipts = [
            {
                "id": "1",
                "vendor": "Staples",
                "amount": 45.99,
                "date": "2024-01-15T10:00:00"
            },
            {
                "id": "2",
                "vendor": "Staples",
                "amount": 45.99,
                "date": "2024-01-15T10:00:00"
            },
            {
                "id": "3",
                "vendor": "Amazon",
                "amount": 100.00,
                "date": "2024-01-16T10:00:00"
            }
        ]

        response = client.post("/detect-duplicates", json=receipts)

        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)


class TestVendorNormalization:
    """Test vendor normalization endpoints."""

    def test_normalize_vendors(self):
        """Test vendor normalization."""
        vendors = [
            "Amazon.com",
            "AMZN",
            "Walmart Supercenter",
            "MSFT"
        ]

        response = client.post("/normalize-vendors", json=vendors)

        assert response.status_code == 200
        data = response.json()
        assert len(data) == 4
        assert all("normalized" in item for item in data)
        assert all("confidence" in item for item in data)


class TestTagSuggestion:
    """Test tag suggestion endpoints."""

    def test_suggest_tags(self):
        """Test tag suggestions."""
        receipts = [
            {
                "vendor": "Google Workspace",
                "amount": 12.00,
                "date": "2024-01-15T10:00:00",
                "description": "Monthly subscription"
            },
            {
                "vendor": "Dell",
                "amount": 1500.00,
                "date": "2024-01-16T10:00:00",
                "description": "Laptop purchase"
            }
        ]

        response = client.post("/suggest-tags", json=receipts)

        assert response.status_code == 200
        data = response.json()
        assert "receipts" in data
        assert len(data["receipts"]) == 2
        assert all("suggested_tags" in item for item in data["receipts"])


class TestCategoryEndpoints:
    """Test category listing endpoints."""

    def test_get_categories_general(self):
        """Test getting categories for general industry."""
        response = client.get("/categories/general")

        assert response.status_code == 200
        data = response.json()
        assert data["industry"] == "general"
        assert isinstance(data["categories"], list)
        assert len(data["categories"]) > 0

    def test_get_categories_restaurant(self):
        """Test getting categories for restaurant industry."""
        response = client.get("/categories/restaurant")

        assert response.status_code == 200
        data = response.json()
        assert data["industry"] == "restaurant"
        assert "Food & Beverage Supplies" in data["categories"]

    def test_get_categories_technology(self):
        """Test getting categories for technology industry."""
        response = client.get("/categories/technology")

        assert response.status_code == 200
        data = response.json()
        assert data["industry"] == "technology"
        assert "Software & SaaS" in data["categories"]


class TestTaxCategoryEndpoints:
    """Test tax category endpoints."""

    def test_get_tax_categories_irs(self):
        """Test getting IRS tax categories."""
        response = client.get("/tax-categories/irs_schedule_c")

        assert response.status_code == 200
        data = response.json()
        assert data["jurisdiction"] == "irs_schedule_c"
        assert isinstance(data["categories"], dict)
        assert len(data["categories"]) > 0

    def test_get_tax_categories_cra(self):
        """Test getting CRA tax categories."""
        response = client.get("/tax-categories/cra")

        assert response.status_code == 200
        data = response.json()
        assert data["jurisdiction"] == "cra"
        assert isinstance(data["categories"], dict)

    def test_get_tax_categories_hmrc(self):
        """Test getting HMRC tax categories."""
        response = client.get("/tax-categories/hmrc")

        assert response.status_code == 200
        data = response.json()
        assert data["jurisdiction"] == "hmrc"
        assert isinstance(data["categories"], dict)


class TestTrainingEndpoint:
    """Test model training endpoints."""

    def test_train_model_insufficient_data(self):
        """Test training with insufficient data."""
        receipts = [
            {
                "vendor": "Test",
                "amount": 10.0,
                "date": "2024-01-15T10:00:00",
                "category": "Office Supplies"
            }
        ]

        response = client.post("/train?industry=general", json=receipts)

        assert response.status_code == 400

    def test_train_model_success(self):
        """Test successful model training."""
        # Create 15 labeled receipts
        receipts = []
        categories = ["Office Supplies", "Software", "Travel"]

        for i in range(15):
            receipts.append({
                "vendor": f"Vendor {i}",
                "amount": 50.0 + i,
                "date": "2024-01-15T10:00:00",
                "description": f"Description {i}",
                "category": categories[i % 3]
            })

        response = client.post("/train?industry=general", json=receipts)

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert "accuracy" in data


class TestModelInfo:
    """Test model information endpoints."""

    def test_get_model_info(self):
        """Test getting model information."""
        response = client.get("/model-info/general")

        assert response.status_code == 200
        data = response.json()
        assert data["industry"] == "general"
        assert "is_trained" in data
        assert "model_type" in data
