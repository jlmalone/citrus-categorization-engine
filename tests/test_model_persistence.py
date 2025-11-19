"""Tests for model persistence and serialization."""

from datetime import datetime
import tempfile
import os
import pytest
from src.categorizer import CategorizationEngine
from src.models import Receipt, Industry


class TestModelPersistence:
    """Test model saving and loading."""

    def test_save_untrained_model(self):
        """Test saving an untrained model."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        with tempfile.NamedTemporaryFile(suffix='.joblib', delete=False) as f:
            model_path = f.name

        try:
            engine.save_model(model_path)
            assert os.path.exists(model_path)
        finally:
            if os.path.exists(model_path):
                os.remove(model_path)

    def test_save_and_load_trained_model(self):
        """Test saving and loading a trained model."""
        engine = CategorizationEngine(industry=Industry.TECHNOLOGY)

        # Train the model
        receipts = []
        categories = ["Software & SaaS", "Hardware", "Cloud Services"]

        for i in range(15):
            category = categories[i % 3]
            receipts.append(
                Receipt(
                    vendor=f"Tech Vendor {i}",
                    amount=100.0 + i,
                    date=datetime.now(),
                    description=f"Tech purchase {category}",
                    category=category
                )
            )

        engine.train(receipts)

        with tempfile.NamedTemporaryFile(suffix='.joblib', delete=False) as f:
            model_path = f.name

        try:
            # Save model
            engine.save_model(model_path)

            # Load model
            loaded_engine = CategorizationEngine.load_model(model_path)

            # Verify loaded model
            assert loaded_engine.industry == Industry.TECHNOLOGY
            assert loaded_engine.is_trained
            assert loaded_engine.accuracy == engine.accuracy
            assert loaded_engine.model_type == engine.model_type

        finally:
            if os.path.exists(model_path):
                os.remove(model_path)

    def test_loaded_model_predictions(self):
        """Test that loaded model makes same predictions."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        # Train the model
        receipts = []
        for i in range(15):
            receipts.append(
                Receipt(
                    vendor="Microsoft" if i % 2 == 0 else "Staples",
                    amount=50.0,
                    date=datetime.now(),
                    description="Software" if i % 2 == 0 else "Office supplies",
                    category="Software" if i % 2 == 0 else "Office Supplies"
                )
            )

        engine.train(receipts)

        # Make a prediction
        test_receipt = Receipt(
            vendor="Adobe",
            amount=52.99,
            date=datetime.now(),
            description="Creative Cloud"
        )

        original_prediction, original_confidence = engine.predict(test_receipt)

        with tempfile.NamedTemporaryFile(suffix='.joblib', delete=False) as f:
            model_path = f.name

        try:
            # Save and load
            engine.save_model(model_path)
            loaded_engine = CategorizationEngine.load_model(model_path)

            # Make same prediction
            loaded_prediction, loaded_confidence = loaded_engine.predict(test_receipt)

            assert loaded_prediction == original_prediction
            assert abs(loaded_confidence - original_confidence) < 0.001

        finally:
            if os.path.exists(model_path):
                os.remove(model_path)

    def test_load_nonexistent_model(self):
        """Test loading a model that doesn't exist."""
        with pytest.raises(FileNotFoundError):
            CategorizationEngine.load_model("/nonexistent/path/model.joblib")

    def test_model_with_different_industries(self):
        """Test saving/loading models for different industries."""
        industries = [Industry.RESTAURANT, Industry.RETAIL, Industry.HEALTHCARE]

        for industry in industries:
            engine = CategorizationEngine(industry=industry)

            with tempfile.NamedTemporaryFile(suffix='.joblib', delete=False) as f:
                model_path = f.name

            try:
                engine.save_model(model_path)
                loaded = CategorizationEngine.load_model(model_path)

                assert loaded.industry == industry
                assert loaded.categories == engine.categories

            finally:
                if os.path.exists(model_path):
                    os.remove(model_path)

    def test_model_with_different_types(self):
        """Test saving/loading different model types."""
        for model_type in ["random_forest", "logistic_regression"]:
            engine = CategorizationEngine(
                industry=Industry.GENERAL,
                model_type=model_type
            )

            with tempfile.NamedTemporaryFile(suffix='.joblib', delete=False) as f:
                model_path = f.name

            try:
                engine.save_model(model_path)
                loaded = CategorizationEngine.load_model(model_path)

                assert loaded.model_type == model_type

            finally:
                if os.path.exists(model_path):
                    os.remove(model_path)


class TestModelRetraining:
    """Test model retraining with corrections."""

    def test_retrain_with_corrections(self):
        """Test retraining model with correction history."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        # Initial training data
        receipts = []
        for i in range(15):
            receipts.append(
                Receipt(
                    vendor=f"Vendor {i}",
                    amount=50.0,
                    date=datetime.now(),
                    description="Office supplies",
                    category="Office Supplies"
                )
            )

        # Train initial model
        initial_accuracy = engine.train(receipts)

        # Retrain with same data
        retrain_accuracy = engine.retrain_with_corrections(receipts)

        assert retrain_accuracy is not None
        assert 0 <= retrain_accuracy <= 1

    def test_retrain_insufficient_data(self):
        """Test retraining with insufficient data."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipts = [
            Receipt(
                vendor="Test",
                amount=10.0,
                date=datetime.now(),
                category="Other"
            )
        ]

        accuracy = engine.retrain_with_corrections(receipts)
        assert accuracy == 0.0  # Should return 0 for insufficient data
