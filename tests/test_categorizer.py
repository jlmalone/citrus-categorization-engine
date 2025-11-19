"""Tests for ML categorization engine."""

from datetime import datetime
import pytest
from src.categorizer import CategorizationEngine
from src.models import Receipt, Industry, CategoryCorrection


class TestCategorizationEngine:
    """Test CategorizationEngine class."""

    def test_initialize_engine(self):
        """Test engine initialization."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        assert engine.industry == Industry.GENERAL
        assert not engine.is_trained
        assert engine.accuracy is None
        assert len(engine.categories) > 0

    def test_industry_categories(self):
        """Test industry-specific categories."""
        restaurant_engine = CategorizationEngine(industry=Industry.RESTAURANT)
        tech_engine = CategorizationEngine(industry=Industry.TECHNOLOGY)

        assert "Food & Beverage Supplies" in restaurant_engine.categories
        assert "Software & SaaS" in tech_engine.categories

    def test_rule_based_prediction(self):
        """Test rule-based prediction before training."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipt = Receipt(
            vendor="Staples",
            amount=25.50,
            date=datetime.now(),
            description="Paper and pens"
        )

        category, confidence = engine.predict(receipt)

        assert isinstance(category, str)
        assert 0 <= confidence <= 1
        assert category == "Office Supplies"

    def test_software_detection(self):
        """Test software category detection."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipt = Receipt(
            vendor="Adobe",
            amount=52.99,
            date=datetime.now(),
            description="Creative Cloud subscription"
        )

        category, confidence = engine.predict(receipt)

        assert category == "Software"

    def test_food_detection(self):
        """Test food category detection."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipt = Receipt(
            vendor="Chipotle",
            amount=12.50,
            date=datetime.now(),
            description="Lunch"
        )

        category, confidence = engine.predict(receipt)

        assert category == "Food & Dining"

    def test_categorize_batch(self):
        """Test batch categorization."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipts = [
            Receipt(vendor="Staples", amount=25.0, date=datetime.now()),
            Receipt(vendor="Shell Gas", amount=40.0, date=datetime.now()),
            Receipt(vendor="Google Workspace", amount=12.0, date=datetime.now())
        ]

        categorized = engine.categorize_batch(receipts)

        assert len(categorized) == 3
        assert all(r.category is not None for r in categorized)
        assert all(r.confidence is not None for r in categorized)

    def test_learn_from_correction(self):
        """Test learning from corrections."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        correction = CategoryCorrection(
            receipt_id="123",
            old_category="Other",
            new_category="Office Supplies",
            timestamp=datetime.now()
        )

        engine.learn_from_correction(correction)

        assert len(engine.correction_history) == 1
        assert engine.correction_history[0].receipt_id == "123"

    def test_training_requires_minimum_data(self):
        """Test that training requires minimum receipts."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        # Too few receipts
        receipts = [
            Receipt(
                vendor="Test",
                amount=10.0,
                date=datetime.now(),
                category="Office Supplies"
            )
        ]

        with pytest.raises(ValueError, match="at least 10"):
            engine.train(receipts)

    def test_training_with_sufficient_data(self):
        """Test training with sufficient labeled data."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        # Create 15 labeled receipts
        receipts = []
        categories = ["Office Supplies", "Software", "Travel"]

        for i in range(15):
            category = categories[i % 3]
            receipts.append(
                Receipt(
                    vendor=f"Vendor {i}",
                    amount=50.0 + i,
                    date=datetime.now(),
                    description=f"Description for {category}",
                    category=category
                )
            )

        accuracy = engine.train(receipts)

        assert engine.is_trained
        assert engine.accuracy is not None
        assert 0 <= accuracy <= 1

    def test_extract_features(self):
        """Test feature extraction from receipt."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipt = Receipt(
            vendor="Amazon Web Services",
            amount=100.0,
            date=datetime.now(),
            description="Cloud hosting",
            raw_text="AWS Invoice Cloud Services"
        )

        features = engine._extract_features(receipt)

        assert "amazon" in features.lower()
        assert "cloud" in features.lower()

    def test_model_types(self):
        """Test different model types."""
        rf_engine = CategorizationEngine(
            industry=Industry.GENERAL,
            model_type="random_forest"
        )
        lr_engine = CategorizationEngine(
            industry=Industry.GENERAL,
            model_type="logistic_regression"
        )

        assert rf_engine.model_type == "random_forest"
        assert lr_engine.model_type == "logistic_regression"

    def test_prediction_confidence(self):
        """Test that predictions include confidence scores."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipt = Receipt(
            vendor="Microsoft",
            amount=15.0,
            date=datetime.now(),
            description="Office 365"
        )

        category, confidence = engine.predict(receipt)

        assert confidence > 0
        assert confidence <= 1
