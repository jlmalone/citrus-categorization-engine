"""Main categorization engine"""

import logging
from typing import Tuple, List, Optional, Dict
from datetime import datetime

from app.models.ml_models import CategorizationModel
from app.data.categories import get_category, CATEGORY_HIERARCHY
from app.data.industry_templates import get_category_for_industry
from app.data.tax_mapping import TaxJurisdiction, map_category_to_tax
from app.core.config import settings

logger = logging.getLogger(__name__)


class SmartCategorizer:
    """
    Smart categorization engine that combines:
    - ML-based categorization
    - Industry templates
    - Category hierarchies
    - Tax mappings
    """

    def __init__(self, model_type: str = None):
        """Initialize the categorizer"""
        self.model_type = model_type or settings.ml_model_type
        self.ml_model = CategorizationModel(model_type=self.model_type)
        self.correction_history: List[Dict] = []

    def categorize(
        self,
        vendor: str,
        description: str,
        amount: float,
        date: datetime,
        industry: Optional[str] = None,
        tax_jurisdiction: TaxJurisdiction = TaxJurisdiction.IRS_SCHEDULE_C
    ) -> Dict:
        """
        Categorize a receipt using ML and rules

        Args:
            vendor: Vendor name
            description: Receipt description
            amount: Transaction amount
            date: Transaction date
            industry: Optional industry context
            tax_jurisdiction: Tax jurisdiction for mapping

        Returns:
            Dictionary with categorization results
        """
        # Try ML model first if trained
        if self.ml_model.is_trained:
            category_id, confidence = self.ml_model.predict(vendor, description)

            # If confidence is low and industry is provided, use industry template
            if confidence < settings.ml_confidence_threshold and industry:
                industry_category = get_category_for_industry(industry, vendor, description)
                if industry_category != "uncategorized":
                    category_id = industry_category
                    confidence = 0.6  # Medium confidence for rule-based

        # Fallback to industry templates
        elif industry:
            category_id = get_category_for_industry(industry, vendor, description)
            confidence = 0.5
        # Last resort: keyword matching
        else:
            category_id = self._keyword_match(vendor, description)
            confidence = 0.3

        # Get category details
        category = get_category(category_id)
        if not category:
            category = get_category("uncategorized")
            category_id = "uncategorized"
            confidence = 0.0

        # Get tax mapping
        tax_info = map_category_to_tax(category_id, tax_jurisdiction)

        result = {
            "category_id": category_id,
            "category_name": category.name,
            "confidence": confidence,
            "tax_mapping": tax_info,
            "method": "ml" if self.ml_model.is_trained else "rules"
        }

        return result

    def _keyword_match(self, vendor: str, description: str) -> str:
        """
        Fallback keyword matching for categorization

        Args:
            vendor: Vendor name
            description: Receipt description

        Returns:
            Category ID
        """
        text = f"{vendor} {description}".lower()

        # Score each category based on keyword matches
        scores = {}
        for cat_id, category in CATEGORY_HIERARCHY.items():
            score = 0
            for keyword in category.keywords:
                if keyword.lower() in text:
                    score += 1
            if score > 0:
                scores[cat_id] = score

        if scores:
            # Return category with highest score
            return max(scores.items(), key=lambda x: x[1])[0]

        return "uncategorized"

    def train_model(
        self,
        training_data: List[Dict]
    ) -> Dict[str, float]:
        """
        Train the ML model with historical data

        Args:
            training_data: List of dicts with 'vendor', 'description', 'category_id'

        Returns:
            Training metrics
        """
        if len(training_data) < settings.min_samples_per_category:
            raise ValueError(
                f"Need at least {settings.min_samples_per_category} samples per category"
            )

        vendors = [item['vendor'] for item in training_data]
        descriptions = [item['description'] for item in training_data]
        categories = [item['category_id'] for item in training_data]

        metrics = self.ml_model.train(vendors, descriptions, categories)

        # Save model
        try:
            self.ml_model.save(settings.model_path, settings.vectorizer_path)
        except Exception as e:
            logger.warning(f"Failed to save model: {e}")

        return metrics

    def load_model(self):
        """Load a pre-trained model from disk"""
        try:
            self.ml_model.load(settings.model_path, settings.vectorizer_path)
            logger.info("Model loaded successfully")
        except FileNotFoundError:
            logger.warning("No saved model found. Model needs to be trained.")
        except Exception as e:
            logger.error(f"Error loading model: {e}")

    def record_correction(
        self,
        receipt_id: str,
        vendor: str,
        description: str,
        predicted_category: str,
        correct_category: str,
        reason: Optional[str] = None
    ):
        """
        Record a user correction for future learning

        Args:
            receipt_id: Receipt identifier
            vendor: Vendor name
            description: Receipt description
            predicted_category: What the model predicted
            correct_category: What the correct category should be
            reason: Optional reason for correction
        """
        correction = {
            "receipt_id": receipt_id,
            "vendor": vendor,
            "description": description,
            "predicted_category": predicted_category,
            "correct_category": correct_category,
            "reason": reason,
            "timestamp": datetime.now()
        }

        self.correction_history.append(correction)
        logger.info(f"Correction recorded: {receipt_id} - {predicted_category} -> {correct_category}")

        # Check if we should retrain
        if len(self.correction_history) >= settings.ml_retrain_threshold:
            logger.info(f"Reached {settings.ml_retrain_threshold} corrections. Consider retraining.")

    def get_corrections(self) -> List[Dict]:
        """Get all recorded corrections"""
        return self.correction_history

    def get_metrics(self) -> Dict:
        """Get model performance metrics"""
        return {
            "model_type": self.model_type,
            "is_trained": self.ml_model.is_trained,
            "last_trained": self.ml_model.last_trained,
            "training_size": self.ml_model.training_size,
            "corrections_count": len(self.correction_history),
            "categories": self.ml_model.categories
        }

    def get_top_predictions(
        self,
        vendor: str,
        description: str,
        k: int = 3
    ) -> List[Tuple[str, float]]:
        """
        Get top K category predictions

        Args:
            vendor: Vendor name
            description: Receipt description
            k: Number of predictions to return

        Returns:
            List of (category_id, confidence) tuples
        """
        if not self.ml_model.is_trained:
            return [(self._keyword_match(vendor, description), 0.3)]

        return self.ml_model.predict_top_k(vendor, description, k)
