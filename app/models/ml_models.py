"""Machine Learning models for categorization"""

import os
import joblib
import numpy as np
from typing import List, Tuple, Optional, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_recall_fscore_support
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class CategorizationModel:
    """ML-based categorization model"""

    def __init__(self, model_type: str = "random_forest"):
        """
        Initialize the categorization model

        Args:
            model_type: "logistic_regression" or "random_forest"
        """
        self.model_type = model_type
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),
            stop_words='english',
            min_df=2
        )

        if model_type == "logistic_regression":
            self.classifier = LogisticRegression(
                max_iter=1000,
                random_state=42,
                class_weight='balanced'
            )
        else:  # random_forest
            self.classifier = RandomForestClassifier(
                n_estimators=100,
                random_state=42,
                class_weight='balanced',
                max_depth=20
            )

        self.is_trained = False
        self.last_trained = None
        self.training_size = 0
        self.categories = []

    def _prepare_text(self, vendor: str, description: str) -> str:
        """Combine vendor and description into a single text for classification"""
        return f"{vendor} {description}".lower().strip()

    def train(
        self,
        vendors: List[str],
        descriptions: List[str],
        categories: List[str],
        test_size: float = 0.2
    ) -> Dict[str, float]:
        """
        Train the model

        Args:
            vendors: List of vendor names
            descriptions: List of receipt descriptions
            categories: List of category labels
            test_size: Proportion of data to use for testing

        Returns:
            Dictionary with training metrics
        """
        if len(vendors) != len(descriptions) or len(vendors) != len(categories):
            raise ValueError("All input lists must have the same length")

        if len(vendors) < 10:
            raise ValueError("Need at least 10 training samples")

        # Prepare text data
        texts = [self._prepare_text(v, d) for v, d in zip(vendors, descriptions)]

        # Store unique categories
        self.categories = sorted(list(set(categories)))

        # Split data
        # Calculate test_size based on number of unique categories
        unique_categories = len(set(categories))
        min_test_size = unique_categories + 5  # Ensure enough samples in test set

        if len(texts) >= min_test_size * 2:
            # Use stratified split if we have enough samples
            try:
                X_train, X_test, y_train, y_test = train_test_split(
                    texts, categories, test_size=test_size, random_state=42, stratify=categories
                )
            except ValueError:
                # Fallback to non-stratified if stratification fails
                X_train, X_test, y_train, y_test = train_test_split(
                    texts, categories, test_size=test_size, random_state=42
                )
        else:
            # Too few samples for stratified split - adjust test_size
            adjusted_test_size = max(0.1, min(len(texts) // 5, unique_categories + 2) / len(texts))
            X_train, X_test, y_train, y_test = train_test_split(
                texts, categories, test_size=adjusted_test_size, random_state=42
            )

        # Vectorize
        X_train_vec = self.vectorizer.fit_transform(X_train)
        X_test_vec = self.vectorizer.transform(X_test)

        # Train
        self.classifier.fit(X_train_vec, y_train)

        # Evaluate
        y_pred = self.classifier.predict(X_test_vec)
        accuracy = accuracy_score(y_test, y_pred)
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred, average='weighted', zero_division=0
        )

        self.is_trained = True
        self.last_trained = datetime.now()
        self.training_size = len(vendors)

        metrics = {
            "accuracy": float(accuracy),
            "precision": float(precision),
            "recall": float(recall),
            "f1_score": float(f1),
            "training_samples": len(X_train),
            "test_samples": len(X_test)
        }

        logger.info(f"Model trained with {metrics['training_samples']} samples. "
                   f"Accuracy: {metrics['accuracy']:.2%}")

        return metrics

    def predict(
        self,
        vendor: str,
        description: str,
        return_confidence: bool = True
    ) -> Tuple[str, float]:
        """
        Predict category for a receipt

        Args:
            vendor: Vendor name
            description: Receipt description
            return_confidence: Whether to return confidence score

        Returns:
            Tuple of (predicted_category, confidence_score)
        """
        if not self.is_trained:
            raise ValueError("Model not trained yet")

        text = self._prepare_text(vendor, description)
        text_vec = self.vectorizer.transform([text])

        prediction = self.classifier.predict(text_vec)[0]

        if return_confidence:
            # Get probability scores
            if hasattr(self.classifier, 'predict_proba'):
                probabilities = self.classifier.predict_proba(text_vec)[0]
                confidence = float(max(probabilities))
            else:
                # For models without predict_proba, use decision function
                decision = self.classifier.decision_function(text_vec)[0]
                # Normalize to 0-1 range
                confidence = float(1.0 / (1.0 + np.exp(-decision.max())))
        else:
            confidence = 1.0

        return prediction, confidence

    def predict_top_k(
        self,
        vendor: str,
        description: str,
        k: int = 3
    ) -> List[Tuple[str, float]]:
        """
        Get top K category predictions with confidence scores

        Args:
            vendor: Vendor name
            description: Receipt description
            k: Number of top predictions to return

        Returns:
            List of (category, confidence) tuples
        """
        if not self.is_trained:
            raise ValueError("Model not trained yet")

        text = self._prepare_text(vendor, description)
        text_vec = self.vectorizer.transform([text])

        if hasattr(self.classifier, 'predict_proba'):
            probabilities = self.classifier.predict_proba(text_vec)[0]
            top_k_indices = np.argsort(probabilities)[-k:][::-1]

            results = [
                (self.classifier.classes_[i], float(probabilities[i]))
                for i in top_k_indices
            ]
        else:
            # Fallback for models without predict_proba
            prediction, confidence = self.predict(vendor, description)
            results = [(prediction, confidence)]

        return results

    def save(self, model_path: str, vectorizer_path: str):
        """Save model and vectorizer to disk"""
        if not self.is_trained:
            raise ValueError("Cannot save untrained model")

        os.makedirs(os.path.dirname(model_path), exist_ok=True)
        os.makedirs(os.path.dirname(vectorizer_path), exist_ok=True)

        model_data = {
            'classifier': self.classifier,
            'model_type': self.model_type,
            'is_trained': self.is_trained,
            'last_trained': self.last_trained,
            'training_size': self.training_size,
            'categories': self.categories
        }

        joblib.dump(model_data, model_path)
        joblib.dump(self.vectorizer, vectorizer_path)

        logger.info(f"Model saved to {model_path}")

    def load(self, model_path: str, vectorizer_path: str):
        """Load model and vectorizer from disk"""
        if not os.path.exists(model_path) or not os.path.exists(vectorizer_path):
            raise FileNotFoundError("Model or vectorizer file not found")

        model_data = joblib.load(model_path)
        self.vectorizer = joblib.load(vectorizer_path)

        self.classifier = model_data['classifier']
        self.model_type = model_data['model_type']
        self.is_trained = model_data['is_trained']
        self.last_trained = model_data['last_trained']
        self.training_size = model_data['training_size']
        self.categories = model_data.get('categories', [])

        logger.info(f"Model loaded from {model_path}")

    def get_feature_importance(self, top_n: int = 20) -> Dict[str, List[Tuple[str, float]]]:
        """
        Get feature importance for each category

        Args:
            top_n: Number of top features to return per category

        Returns:
            Dictionary mapping category to list of (feature, importance) tuples
        """
        if not self.is_trained:
            raise ValueError("Model not trained yet")

        feature_names = self.vectorizer.get_feature_names_out()
        importance_by_category = {}

        if self.model_type == "random_forest":
            # For Random Forest, get feature importances
            importances = self.classifier.feature_importances_
            top_indices = np.argsort(importances)[-top_n:][::-1]

            importance_by_category["overall"] = [
                (feature_names[i], float(importances[i]))
                for i in top_indices
            ]
        elif self.model_type == "logistic_regression":
            # For Logistic Regression, get coefficients per class
            for i, category in enumerate(self.classifier.classes_):
                if len(self.classifier.classes_) == 2:
                    # Binary classification
                    coefs = self.classifier.coef_[0]
                else:
                    # Multi-class classification
                    coefs = self.classifier.coef_[i]

                top_indices = np.argsort(np.abs(coefs))[-top_n:][::-1]
                importance_by_category[category] = [
                    (feature_names[idx], float(coefs[idx]))
                    for idx in top_indices
                ]

        return importance_by_category
