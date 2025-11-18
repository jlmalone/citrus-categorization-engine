"""Tests for FastAPI endpoints"""

import pytest
from fastapi.testclient import TestClient
from datetime import datetime

from app.main import app

client = TestClient(app)


class TestAPIEndpoints:
    """Test API endpoints"""

    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/api/v1/health")
        assert response.status_code == 200

        data = response.json()
        assert data['status'] == 'healthy'
        assert 'version' in data
        assert 'model_loaded' in data

    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200

        data = response.json()
        assert 'name' in data
        assert data['status'] == 'running'

    def test_categorize_receipt(self):
        """Test receipt categorization endpoint"""
        receipt_data = {
            "vendor": "Staples",
            "description": "Office supplies",
            "amount": 50.0,
            "date": datetime.now().isoformat()
        }

        response = client.post("/api/v1/categorize", json=receipt_data)
        assert response.status_code == 200

        data = response.json()
        assert 'category_id' in data
        assert 'category_name' in data
        assert 'confidence' in data
        assert 'tax_mapping' in data
        assert 'suggested_tags' in data
        assert 'is_duplicate' in data

    def test_list_categories(self):
        """Test listing categories"""
        response = client.get("/api/v1/categories")
        assert response.status_code == 200

        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert 'id' in data[0]
        assert 'name' in data[0]

    def test_list_industries(self):
        """Test listing industries"""
        response = client.get("/api/v1/industries")
        assert response.status_code == 200

        data = response.json()
        assert 'industries' in data
        assert isinstance(data['industries'], list)
        assert len(data['industries']) > 0

    def test_get_tax_category(self):
        """Test getting tax category"""
        response = client.get("/api/v1/tax-categories/fuel")
        assert response.status_code == 200

        data = response.json()
        assert 'code' in data
        assert 'name' in data

    def test_normalize_vendor(self):
        """Test vendor normalization"""
        response = client.get("/api/v1/vendor/normalize?vendor=Staples Inc.")
        assert response.status_code == 200

        data = response.json()
        assert 'original' in data
        assert 'normalized' in data

    def test_correction_stats(self):
        """Test getting correction statistics"""
        response = client.get("/api/v1/stats/corrections")
        assert response.status_code == 200

        data = response.json()
        assert 'stats' in data
        assert 'retraining' in data

    def test_tag_suggestions(self):
        """Test tag suggestions"""
        params = {
            "vendor": "Staples",
            "description": "Office supplies",
            "category_id": "office_supplies",
            "amount": 50.0,
            "date": datetime.now().isoformat()
        }

        response = client.get("/api/v1/tags/suggest", params=params)
        assert response.status_code == 200

        data = response.json()
        assert 'suggestions' in data
        assert isinstance(data['suggestions'], list)
