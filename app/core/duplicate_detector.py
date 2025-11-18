"""Duplicate receipt detection"""

import logging
from typing import List, Dict, Optional, Tuple
from datetime import datetime, timedelta
from difflib import SequenceMatcher
from fuzzywuzzy import fuzz

logger = logging.getLogger(__name__)


class DuplicateDetector:
    """
    Detect duplicate receipts based on vendor, amount, date, and description similarity
    """

    def __init__(self, similarity_threshold: float = 0.85):
        """
        Initialize duplicate detector

        Args:
            similarity_threshold: Minimum similarity score to consider duplicates (0-1)
        """
        self.similarity_threshold = similarity_threshold
        self.receipts_cache: List[Dict] = []

    def add_receipt(
        self,
        receipt_id: str,
        vendor: str,
        description: str,
        amount: float,
        date: datetime
    ):
        """
        Add a receipt to the detection cache

        Args:
            receipt_id: Unique receipt identifier
            vendor: Vendor name
            description: Receipt description
            amount: Transaction amount
            date: Transaction date
        """
        self.receipts_cache.append({
            'id': receipt_id,
            'vendor': vendor.lower().strip(),
            'description': description.lower().strip(),
            'amount': amount,
            'date': date
        })

    def check_duplicate(
        self,
        vendor: str,
        description: str,
        amount: float,
        date: datetime,
        date_window_days: int = 7
    ) -> Tuple[bool, Optional[str], float]:
        """
        Check if a receipt is a duplicate

        Args:
            vendor: Vendor name
            description: Receipt description
            amount: Transaction amount
            date: Transaction date
            date_window_days: Number of days to look back for duplicates

        Returns:
            Tuple of (is_duplicate, duplicate_id, similarity_score)
        """
        vendor_normalized = vendor.lower().strip()
        description_normalized = description.lower().strip()

        best_match_score = 0.0
        best_match_id = None

        for receipt in self.receipts_cache:
            # Check if within date window
            date_diff = abs((date - receipt['date']).days)
            if date_diff > date_window_days:
                continue

            # Calculate similarity
            similarity = self._calculate_similarity(
                vendor_normalized,
                description_normalized,
                amount,
                receipt['vendor'],
                receipt['description'],
                receipt['amount']
            )

            if similarity > best_match_score:
                best_match_score = similarity
                best_match_id = receipt['id']

        is_duplicate = best_match_score >= self.similarity_threshold

        if is_duplicate:
            logger.info(
                f"Duplicate detected: vendor='{vendor}', "
                f"similarity={best_match_score:.2f}, "
                f"original={best_match_id}"
            )

        return is_duplicate, best_match_id, best_match_score

    def _calculate_similarity(
        self,
        vendor1: str,
        description1: str,
        amount1: float,
        vendor2: str,
        description2: str,
        amount2: float
    ) -> float:
        """
        Calculate similarity score between two receipts

        Args:
            vendor1, vendor2: Vendor names (normalized)
            description1, description2: Descriptions (normalized)
            amount1, amount2: Transaction amounts

        Returns:
            Similarity score between 0 and 1
        """
        # Vendor similarity (weighted heavily)
        vendor_similarity = fuzz.ratio(vendor1, vendor2) / 100.0

        # Description similarity
        description_similarity = fuzz.token_set_ratio(description1, description2) / 100.0

        # Amount similarity (exact match or very close)
        if amount1 == amount2:
            amount_similarity = 1.0
        elif amount1 == 0 or amount2 == 0:
            amount_similarity = 0.0
        else:
            # Allow small variations (e.g., rounding differences)
            diff_ratio = abs(amount1 - amount2) / max(amount1, amount2)
            amount_similarity = max(0, 1.0 - diff_ratio * 10)

        # Weighted combination
        # Vendor: 40%, Amount: 40%, Description: 20%
        total_similarity = (
            vendor_similarity * 0.4 +
            amount_similarity * 0.4 +
            description_similarity * 0.2
        )

        return total_similarity

    def find_all_duplicates(
        self,
        date_window_days: int = 30
    ) -> List[Dict]:
        """
        Find all duplicate groups in the cache

        Args:
            date_window_days: Number of days to look back for duplicates

        Returns:
            List of duplicate groups
        """
        duplicates = []
        processed = set()

        for i, receipt1 in enumerate(self.receipts_cache):
            if receipt1['id'] in processed:
                continue

            group = [receipt1['id']]

            for j, receipt2 in enumerate(self.receipts_cache[i + 1:], start=i + 1):
                if receipt2['id'] in processed:
                    continue

                # Check date window
                date_diff = abs((receipt1['date'] - receipt2['date']).days)
                if date_diff > date_window_days:
                    continue

                # Calculate similarity
                similarity = self._calculate_similarity(
                    receipt1['vendor'],
                    receipt1['description'],
                    receipt1['amount'],
                    receipt2['vendor'],
                    receipt2['description'],
                    receipt2['amount']
                )

                if similarity >= self.similarity_threshold:
                    group.append(receipt2['id'])
                    processed.add(receipt2['id'])

            if len(group) > 1:
                duplicates.append({
                    'group': group,
                    'vendor': receipt1['vendor'],
                    'amount': receipt1['amount'],
                    'count': len(group)
                })
                processed.add(receipt1['id'])

        return duplicates

    def clear_cache(self):
        """Clear the receipts cache"""
        self.receipts_cache.clear()

    def get_cache_size(self) -> int:
        """Get number of receipts in cache"""
        return len(self.receipts_cache)
