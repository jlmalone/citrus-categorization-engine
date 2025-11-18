"""Learning from user corrections"""

import logging
from typing import List, Dict, Optional
from datetime import datetime
from collections import defaultdict

logger = logging.getLogger(__name__)


class ActiveLearner:
    """
    Active learning system that improves categorization based on user corrections
    """

    def __init__(self):
        self.corrections: List[Dict] = []
        self.correction_patterns: Dict[str, Dict] = defaultdict(lambda: {
            'count': 0,
            'corrections': []
        })

    def add_correction(
        self,
        vendor: str,
        description: str,
        wrong_category: str,
        correct_category: str,
        receipt_id: Optional[str] = None,
        reason: Optional[str] = None
    ):
        """
        Record a correction

        Args:
            vendor: Vendor name
            description: Receipt description
            wrong_category: Incorrectly predicted category
            correct_category: Correct category
            receipt_id: Optional receipt identifier
            reason: Optional reason for correction
        """
        correction = {
            'vendor': vendor,
            'description': description,
            'wrong_category': wrong_category,
            'correct_category': correct_category,
            'receipt_id': receipt_id,
            'reason': reason,
            'timestamp': datetime.now()
        }

        self.corrections.append(correction)

        # Track patterns for this vendor
        vendor_key = vendor.lower().strip()
        pattern = self.correction_patterns[vendor_key]
        pattern['count'] += 1
        pattern['corrections'].append({
            'from': wrong_category,
            'to': correct_category,
            'timestamp': datetime.now()
        })

        logger.info(f"Correction recorded for vendor '{vendor}': {wrong_category} -> {correct_category}")

    def get_vendor_pattern(self, vendor: str) -> Optional[Dict]:
        """
        Get correction pattern for a vendor

        Args:
            vendor: Vendor name

        Returns:
            Pattern information if available
        """
        vendor_key = vendor.lower().strip()
        pattern = self.correction_patterns.get(vendor_key)

        if pattern and pattern['count'] > 0:
            # Find most common correction
            category_counts = defaultdict(int)
            for corr in pattern['corrections']:
                category_counts[corr['to']] += 1

            if category_counts:
                most_common_category = max(category_counts.items(), key=lambda x: x[1])
                return {
                    'vendor': vendor,
                    'suggested_category': most_common_category[0],
                    'correction_count': pattern['count'],
                    'confidence': most_common_category[1] / pattern['count']
                }

        return None

    def should_override_prediction(
        self,
        vendor: str,
        predicted_category: str,
        confidence_threshold: float = 0.7
    ) -> Optional[str]:
        """
        Check if we should override ML prediction based on correction history

        Args:
            vendor: Vendor name
            predicted_category: ML model's prediction
            confidence_threshold: Minimum confidence to override

        Returns:
            Override category if applicable, None otherwise
        """
        pattern = self.get_vendor_pattern(vendor)

        if pattern:
            # If we have strong evidence this vendor should be a different category
            if (pattern['correction_count'] >= 3 and
                pattern['confidence'] >= confidence_threshold and
                pattern['suggested_category'] != predicted_category):

                logger.info(
                    f"Overriding prediction for '{vendor}': "
                    f"{predicted_category} -> {pattern['suggested_category']} "
                    f"(based on {pattern['correction_count']} corrections)"
                )
                return pattern['suggested_category']

        return None

    def get_training_data_from_corrections(self) -> List[Dict]:
        """
        Convert corrections into training data format

        Returns:
            List of training samples
        """
        training_data = []

        for correction in self.corrections:
            training_data.append({
                'vendor': correction['vendor'],
                'description': correction['description'],
                'category_id': correction['correct_category']
            })

        return training_data

    def get_correction_stats(self) -> Dict:
        """
        Get statistics about corrections

        Returns:
            Dictionary with correction statistics
        """
        if not self.corrections:
            return {
                'total_corrections': 0,
                'unique_vendors': 0,
                'category_changes': {}
            }

        # Count category changes
        category_changes = defaultdict(int)
        for corr in self.corrections:
            change_key = f"{corr['wrong_category']} -> {corr['correct_category']}"
            category_changes[change_key] += 1

        # Get unique vendors
        unique_vendors = len(set(corr['vendor'].lower() for corr in self.corrections))

        return {
            'total_corrections': len(self.corrections),
            'unique_vendors': unique_vendors,
            'category_changes': dict(category_changes),
            'vendors_with_patterns': len(self.correction_patterns)
        }

    def get_suggestions_for_retraining(self, min_corrections: int = 10) -> Dict:
        """
        Get suggestions for model retraining

        Args:
            min_corrections: Minimum corrections before suggesting retraining

        Returns:
            Retraining suggestions
        """
        stats = self.get_correction_stats()

        suggestions = {
            'should_retrain': stats['total_corrections'] >= min_corrections,
            'correction_count': stats['total_corrections'],
            'training_samples_available': len(self.get_training_data_from_corrections()),
            'reason': []
        }

        if stats['total_corrections'] >= min_corrections:
            suggestions['reason'].append(
                f"Accumulated {stats['total_corrections']} corrections"
            )

        if stats['unique_vendors'] >= 5:
            suggestions['reason'].append(
                f"Corrections span {stats['unique_vendors']} unique vendors"
            )

        return suggestions
