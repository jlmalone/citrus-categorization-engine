"""Tests for duplicate detection"""

import pytest
from datetime import datetime, timedelta
from app.core.duplicate_detector import DuplicateDetector


class TestDuplicateDetector:
    """Test duplicate detection functionality"""

    @pytest.fixture
    def detector(self):
        """Create a duplicate detector"""
        return DuplicateDetector(similarity_threshold=0.85)

    def test_exact_duplicate_detection(self, detector):
        """Test detecting exact duplicates"""
        # Add a receipt
        detector.add_receipt(
            receipt_id="1",
            vendor="Starbucks",
            description="Coffee",
            amount=5.50,
            date=datetime.now()
        )

        # Check for duplicate
        is_dup, dup_id, score = detector.check_duplicate(
            vendor="Starbucks",
            description="Coffee",
            amount=5.50,
            date=datetime.now()
        )

        assert is_dup
        assert dup_id == "1"
        assert score >= 0.85

    def test_similar_duplicate_detection(self, detector):
        """Test detecting similar duplicates"""
        detector.add_receipt(
            receipt_id="1",
            vendor="Starbucks Coffee",
            description="Morning coffee",
            amount=5.50,
            date=datetime.now()
        )

        is_dup, dup_id, score = detector.check_duplicate(
            vendor="Starbucks",
            description="Coffee",
            amount=5.50,
            date=datetime.now()
        )

        assert is_dup
        assert dup_id == "1"

    def test_different_amount_not_duplicate(self, detector):
        """Test that different amounts prevent duplicate detection"""
        detector.add_receipt(
            receipt_id="1",
            vendor="Starbucks",
            description="Coffee",
            amount=5.50,
            date=datetime.now()
        )

        is_dup, dup_id, score = detector.check_duplicate(
            vendor="Starbucks",
            description="Coffee",
            amount=10.00,  # Different amount
            date=datetime.now()
        )

        assert not is_dup

    def test_date_window_filtering(self, detector):
        """Test that date window filters duplicates"""
        old_date = datetime.now() - timedelta(days=30)

        detector.add_receipt(
            receipt_id="1",
            vendor="Starbucks",
            description="Coffee",
            amount=5.50,
            date=old_date
        )

        is_dup, dup_id, score = detector.check_duplicate(
            vendor="Starbucks",
            description="Coffee",
            amount=5.50,
            date=datetime.now(),
            date_window_days=7  # Only look back 7 days
        )

        assert not is_dup  # Too old to be considered

    def test_find_all_duplicates(self, detector):
        """Test finding all duplicate groups"""
        today = datetime.now()

        # Add some duplicates
        detector.add_receipt("1", "Starbucks", "Coffee", 5.50, today)
        detector.add_receipt("2", "Starbucks", "Coffee", 5.50, today)
        detector.add_receipt("3", "Shell", "Gas", 45.00, today)
        detector.add_receipt("4", "Shell", "Gasoline", 45.00, today)
        detector.add_receipt("5", "Subway", "Lunch", 10.00, today)

        duplicates = detector.find_all_duplicates()

        assert len(duplicates) >= 1  # At least one duplicate group
        assert any(len(dup['group']) >= 2 for dup in duplicates)

    def test_cache_management(self, detector):
        """Test cache size and clearing"""
        detector.add_receipt("1", "Vendor1", "Desc1", 10.0, datetime.now())
        detector.add_receipt("2", "Vendor2", "Desc2", 20.0, datetime.now())

        assert detector.get_cache_size() == 2

        detector.clear_cache()
        assert detector.get_cache_size() == 0
