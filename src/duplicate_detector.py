"""Duplicate receipt detection."""

from datetime import timedelta
from typing import List, Tuple
from difflib import SequenceMatcher

from .models import Receipt, DuplicateCheck


class DuplicateDetector:
    """Detects duplicate receipts."""

    def __init__(
        self,
        amount_tolerance: float = 0.01,
        time_window_days: int = 7,
        vendor_similarity_threshold: float = 0.8
    ):
        """Initialize duplicate detector."""
        self.amount_tolerance = amount_tolerance
        self.time_window_days = time_window_days
        self.vendor_similarity_threshold = vendor_similarity_threshold

    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """Calculate string similarity ratio."""
        return SequenceMatcher(None, str1.lower(), str2.lower()).ratio()

    def _is_amount_match(self, amount1: float, amount2: float) -> bool:
        """Check if amounts match within tolerance."""
        return abs(amount1 - amount2) <= self.amount_tolerance

    def _is_time_match(self, receipt1: Receipt, receipt2: Receipt) -> bool:
        """Check if receipts are within time window."""
        time_diff = abs((receipt1.date - receipt2.date).days)
        return time_diff <= self.time_window_days

    def _is_vendor_match(self, vendor1: str, vendor2: str) -> bool:
        """Check if vendors match."""
        similarity = self._calculate_similarity(vendor1, vendor2)
        return similarity >= self.vendor_similarity_threshold

    def find_duplicates(self, receipt: Receipt, receipts: List[Receipt]) -> DuplicateCheck:
        """Find potential duplicates for a receipt."""
        duplicates = []
        total_score = 0
        matches = 0

        for candidate in receipts:
            if candidate.id == receipt.id:
                continue

            score = 0
            factors = 0

            # Check amount
            if self._is_amount_match(receipt.amount, candidate.amount):
                score += 0.4
                factors += 1

            # Check vendor
            if self._is_vendor_match(receipt.vendor, candidate.vendor):
                score += 0.3
                factors += 1

            # Check time window
            if self._is_time_match(receipt, candidate):
                score += 0.2
                factors += 1

            # Check description similarity if available
            if receipt.description and candidate.description:
                desc_similarity = self._calculate_similarity(
                    receipt.description,
                    candidate.description
                )
                if desc_similarity > 0.7:
                    score += 0.1
                    factors += 1

            # If score is high enough, it's a potential duplicate
            if score >= 0.6:
                duplicates.append(candidate)
                total_score += score
                matches += 1

        confidence = (total_score / matches) if matches > 0 else 0.0

        return DuplicateCheck(
            receipt=receipt,
            duplicates=duplicates,
            confidence=confidence
        )

    def detect_duplicates_in_batch(
        self,
        receipts: List[Receipt]
    ) -> List[DuplicateCheck]:
        """Detect duplicates in a batch of receipts."""
        results = []

        for i, receipt in enumerate(receipts):
            # Compare with all other receipts
            other_receipts = receipts[:i] + receipts[i+1:]
            duplicate_check = self.find_duplicates(receipt, other_receipts)

            if duplicate_check.duplicates:
                results.append(duplicate_check)

        return results
