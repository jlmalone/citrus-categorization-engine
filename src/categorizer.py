"""ML-based categorization engine."""

import re
from datetime import datetime
from typing import List, Optional, Tuple, Dict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import joblib

from .models import Receipt, Industry, CategoryCorrection


class CategorizationEngine:
    """ML-powered receipt categorization engine."""

    # Industry-specific category templates
    INDUSTRY_CATEGORIES = {
        Industry.RESTAURANT: [
            "Food & Beverage Supplies",
            "Kitchen Equipment",
            "Dining Supplies",
            "Cleaning Supplies",
            "Utilities",
            "Marketing",
            "Rent",
            "Payroll",
            "Licenses & Permits"
        ],
        Industry.RETAIL: [
            "Inventory",
            "POS Systems",
            "Store Fixtures",
            "Marketing",
            "Rent",
            "Utilities",
            "Shipping",
            "Packaging Supplies",
            "Insurance"
        ],
        Industry.SERVICES: [
            "Professional Services",
            "Software & Tools",
            "Office Supplies",
            "Marketing",
            "Travel",
            "Insurance",
            "Rent",
            "Utilities",
            "Equipment"
        ],
        Industry.HEALTHCARE: [
            "Medical Supplies",
            "Equipment",
            "Software",
            "Insurance",
            "Licenses & Permits",
            "Utilities",
            "Marketing",
            "Professional Development",
            "Office Supplies"
        ],
        Industry.TECHNOLOGY: [
            "Software & SaaS",
            "Hardware",
            "Cloud Services",
            "Internet & Hosting",
            "Office Supplies",
            "Marketing",
            "Travel",
            "Professional Services",
            "Equipment"
        ],
        Industry.GENERAL: [
            "Office Supplies",
            "Software",
            "Internet",
            "Phone",
            "Utilities",
            "Rent",
            "Insurance",
            "Travel",
            "Marketing",
            "Advertising",
            "Legal Fees",
            "Accounting",
            "Consulting",
            "Repairs",
            "Maintenance",
            "Shipping",
            "Banking Fees",
            "Food & Dining",
            "Fuel",
            "Vehicle",
            "Hotels",
            "Other"
        ]
    }

    def __init__(self, industry: Industry = Industry.GENERAL, model_type: str = "random_forest"):
        """Initialize the categorization engine."""
        self.industry = industry
        self.model_type = model_type
        self.categories = self.INDUSTRY_CATEGORIES[industry]
        self.vectorizer = TfidfVectorizer(max_features=100, ngram_range=(1, 2))

        if model_type == "random_forest":
            self.model = RandomForestClassifier(n_estimators=100, random_state=42)
        else:
            self.model = LogisticRegression(max_iter=1000, random_state=42)

        self.is_trained = False
        self.accuracy = None
        self.correction_history: List[CategoryCorrection] = []

    def _extract_features(self, receipt: Receipt) -> str:
        """Extract text features from receipt."""
        features = []

        if receipt.vendor:
            features.append(receipt.vendor.lower())

        if receipt.description:
            features.append(receipt.description.lower())

        if receipt.raw_text:
            features.append(receipt.raw_text.lower())

        return " ".join(features)

    def train(self, receipts: List[Receipt]) -> float:
        """Train the model on labeled receipts."""
        if len(receipts) < 10:
            raise ValueError("Need at least 10 labeled receipts to train")

        # Extract features and labels
        texts = [self._extract_features(r) for r in receipts]
        labels = [r.category for r in receipts]

        # Filter out receipts without categories
        valid_data = [(t, l) for t, l in zip(texts, labels) if l is not None]
        if len(valid_data) < 10:
            raise ValueError("Need at least 10 receipts with categories")

        texts, labels = zip(*valid_data)

        # Vectorize
        X = self.vectorizer.fit_transform(texts)

        # Split and train
        X_train, X_test, y_train, y_test = train_test_split(
            X, labels, test_size=0.2, random_state=42
        )

        self.model.fit(X_train, y_train)

        # Calculate accuracy
        y_pred = self.model.predict(X_test)
        self.accuracy = accuracy_score(y_test, y_pred)
        self.is_trained = True

        return self.accuracy

    def predict(self, receipt: Receipt) -> Tuple[str, float]:
        """Predict category for a receipt."""
        if not self.is_trained:
            # Use rule-based prediction
            return self._rule_based_predict(receipt)

        text = self._extract_features(receipt)
        X = self.vectorizer.transform([text])

        # Get prediction and confidence
        category = self.model.predict(X)[0]

        # Get probability scores
        if hasattr(self.model, 'predict_proba'):
            probas = self.model.predict_proba(X)[0]
            confidence = float(max(probas))
        else:
            confidence = 0.7  # Default confidence for models without probability

        return category, confidence

    def _rule_based_predict(self, receipt: Receipt) -> Tuple[str, float]:
        """Rule-based prediction when model is not trained."""
        text = self._extract_features(receipt).lower()

        # Simple keyword matching
        rules = {
            "Office Supplies": ["office", "paper", "printer", "staples", "pens", "supplies"],
            "Software": ["software", "saas", "subscription", "adobe", "microsoft", "google workspace"],
            "Internet": ["internet", "wifi", "comcast", "at&t", "verizon"],
            "Utilities": ["electric", "gas", "water", "utility", "power"],
            "Food & Dining": ["restaurant", "cafe", "food", "dining", "lunch", "dinner"],
            "Travel": ["hotel", "airfare", "airline", "uber", "lyft", "taxi"],
            "Fuel": ["gas station", "fuel", "chevron", "shell", "exxon"],
            "Marketing": ["ads", "advertising", "marketing", "facebook ads", "google ads"],
            "Insurance": ["insurance"],
            "Legal Fees": ["legal", "attorney", "lawyer"],
            "Accounting": ["accounting", "bookkeeping", "tax"],
        }

        for category, keywords in rules.items():
            if category in self.categories:
                for keyword in keywords:
                    if keyword in text:
                        return category, 0.6

        # Default category
        return "Other", 0.3

    def categorize_batch(self, receipts: List[Receipt]) -> List[Receipt]:
        """Categorize a batch of receipts."""
        for receipt in receipts:
            if receipt.category is None:
                category, confidence = self.predict(receipt)
                receipt.category = category
                receipt.confidence = confidence

        return receipts

    def learn_from_correction(self, correction: CategoryCorrection):
        """Learn from user corrections."""
        self.correction_history.append(correction)

    def retrain_with_corrections(self, base_receipts: List[Receipt]) -> float:
        """Retrain model including correction history."""
        # This would normally update the training data with corrections
        # For now, we just store them
        if len(base_receipts) >= 10:
            return self.train(base_receipts)
        return self.accuracy or 0.0

    def save_model(self, path: str):
        """Save model to disk."""
        model_data = {
            'model': self.model,
            'vectorizer': self.vectorizer,
            'industry': self.industry,
            'model_type': self.model_type,
            'is_trained': self.is_trained,
            'accuracy': self.accuracy,
            'categories': self.categories
        }
        joblib.dump(model_data, path)

    @classmethod
    def load_model(cls, path: str) -> 'CategorizationEngine':
        """Load model from disk."""
        model_data = joblib.load(path)
        engine = cls(industry=model_data['industry'], model_type=model_data['model_type'])
        engine.model = model_data['model']
        engine.vectorizer = model_data['vectorizer']
        engine.is_trained = model_data['is_trained']
        engine.accuracy = model_data['accuracy']
        engine.categories = model_data['categories']
        return engine
