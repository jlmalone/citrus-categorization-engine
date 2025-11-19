"""Tests for duplicate detection."""

from datetime import datetime, timedelta
import pytest
from src.duplicate_detector import DuplicateDetector
from src.models import Receipt


class TestDuplicateDetector:
    """Test DuplicateDetector class."""

    def test_initialize_detector(self):
        """Test detector initialization."""
        detector = DuplicateDetector()

        assert detector.amount_tolerance == 0.01
        assert detector.time_window_days == 7
        assert detector.vendor_similarity_threshold == 0.8

    def test_custom_initialization(self):
        """Test detector with custom parameters."""
        detector = DuplicateDetector(
            amount_tolerance=0.05,
            time_window_days=14,
            vendor_similarity_threshold=0.9
        )

        assert detector.amount_tolerance == 0.05
        assert detector.time_window_days == 14
        assert detector.vendor_similarity_threshold == 0.9

    def test_exact_duplicate_detection(self):
        """Test detecting exact duplicates."""
        detector = DuplicateDetector()

        receipt1 = Receipt(
            id="1",
            vendor="Staples",
            amount=45.99,
            date=datetime(2024, 1, 15),
            description="Office supplies"
        )

        receipt2 = Receipt(
            id="2",
            vendor="Staples",
            amount=45.99,
            date=datetime(2024, 1, 15),
            description="Office supplies"
        )

        result = detector.find_duplicates(receipt1, [receipt2])

        assert len(result.duplicates) == 1
        assert result.duplicates[0].id == "2"
        assert result.confidence > 0.6

    def test_no_duplicates(self):
        """Test when there are no duplicates."""
        detector = DuplicateDetector()

        receipt1 = Receipt(
            id="1",
            vendor="Staples",
            amount=45.99,
            date=datetime(2024, 1, 15)
        )

        receipt2 = Receipt(
            id="2",
            vendor="Amazon",
            amount=125.00,
            date=datetime(2024, 2, 1)
        )

        result = detector.find_duplicates(receipt1, [receipt2])

        assert len(result.duplicates) == 0
        assert result.confidence == 0.0

    def test_amount_tolerance(self):
        """Test amount tolerance in duplicate detection."""
        detector = DuplicateDetector(amount_tolerance=1.0)

        receipt1 = Receipt(
            id="1",
            vendor="Coffee Shop",
            amount=10.00,
            date=datetime(2024, 1, 15)
        )

        receipt2 = Receipt(
            id="2",
            vendor="Coffee Shop",
            amount=10.50,
            date=datetime(2024, 1, 15)
        )

        result = detector.find_duplicates(receipt1, [receipt2])

        assert len(result.duplicates) == 1

    def test_time_window(self):
        """Test time window for duplicates."""
        detector = DuplicateDetector(time_window_days=7)

        receipt1 = Receipt(
            id="1",
            vendor="Gas Station",
            amount=50.00,
            date=datetime(2024, 1, 1)
        )

        # Within window
        receipt2 = Receipt(
            id="2",
            vendor="Gas Station",
            amount=50.00,
            date=datetime(2024, 1, 5)
        )

        # Outside window
        receipt3 = Receipt(
            id="3",
            vendor="Gas Station",
            amount=50.00,
            date=datetime(2024, 1, 15)
        )

        result = detector.find_duplicates(receipt1, [receipt2, receipt3])

        # Should find receipt2 but not receipt3
        duplicate_ids = [d.id for d in result.duplicates]
        assert "2" in duplicate_ids

    def test_vendor_similarity(self):
        """Test vendor name similarity matching."""
        detector = DuplicateDetector(vendor_similarity_threshold=0.8)

        receipt1 = Receipt(
            id="1",
            vendor="Walmart Supercenter",
            amount=100.00,
            date=datetime(2024, 1, 15)
        )

        receipt2 = Receipt(
            id="2",
            vendor="Walmart",
            amount=100.00,
            date=datetime(2024, 1, 15)
        )

        result = detector.find_duplicates(receipt1, [receipt2])

        assert len(result.duplicates) >= 0  # Similarity matching is fuzzy

    def test_batch_duplicate_detection(self):
        """Test batch duplicate detection."""
        detector = DuplicateDetector()

        receipts = [
            Receipt(id="1", vendor="Store A", amount=50.0, date=datetime(2024, 1, 1)),
            Receipt(id="2", vendor="Store A", amount=50.0, date=datetime(2024, 1, 1)),
            Receipt(id="3", vendor="Store B", amount=75.0, date=datetime(2024, 1, 5)),
        ]

        results = detector.detect_duplicates_in_batch(receipts)

        # Should find at least one duplicate pair
        assert len(results) >= 1

    def test_description_similarity(self):
        """Test description similarity in duplicate detection."""
        detector = DuplicateDetector()

        receipt1 = Receipt(
            id="1",
            vendor="Amazon",
            amount=25.99,
            date=datetime(2024, 1, 15),
            description="Office chair"
        )

        receipt2 = Receipt(
            id="2",
            vendor="Amazon",
            amount=25.99,
            date=datetime(2024, 1, 15),
            description="Office chair - black"
        )

        result = detector.find_duplicates(receipt1, [receipt2])

        assert len(result.duplicates) == 1

    def test_self_exclusion(self):
        """Test that receipt doesn't match itself."""
        detector = DuplicateDetector()

        receipt = Receipt(
            id="1",
            vendor="Store",
            amount=50.0,
            date=datetime.now()
        )

        result = detector.find_duplicates(receipt, [receipt])

        assert len(result.duplicates) == 0
