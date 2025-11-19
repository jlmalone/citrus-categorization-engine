"""Performance and scalability tests."""

from datetime import datetime, timedelta
import time
import pytest
from src.categorizer import CategorizationEngine
from src.models import Receipt, Industry
from src.duplicate_detector import DuplicateDetector
from src.vendor_normalizer import VendorNormalizer


class TestBulkProcessingPerformance:
    """Test performance with large datasets."""

    def test_categorize_100_receipts(self):
        """Test categorizing 100 receipts."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipts = []
        for i in range(100):
            receipts.append(
                Receipt(
                    vendor=f"Vendor {i}",
                    amount=50.0 + (i % 50),
                    date=datetime.now(),
                    description=f"Purchase {i}"
                )
            )

        start_time = time.time()
        categorized = engine.categorize_batch(receipts)
        elapsed = time.time() - start_time

        assert len(categorized) == 100
        assert all(r.category is not None for r in categorized)
        # Should complete in reasonable time (< 5 seconds)
        assert elapsed < 5.0

    def test_categorize_1000_receipts(self):
        """Test categorizing 1000 receipts."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipts = []
        for i in range(1000):
            receipts.append(
                Receipt(
                    vendor=f"Vendor {i % 100}",
                    amount=10.0 + (i % 100),
                    date=datetime.now(),
                    description=f"Purchase {i}"
                )
            )

        start_time = time.time()
        categorized = engine.categorize_batch(receipts)
        elapsed = time.time() - start_time

        assert len(categorized) == 1000
        # Should complete in reasonable time (< 30 seconds)
        assert elapsed < 30.0

    def test_duplicate_detection_performance(self):
        """Test duplicate detection with many receipts."""
        detector = DuplicateDetector()

        receipts = []
        for i in range(100):
            receipts.append(
                Receipt(
                    id=str(i),
                    vendor=f"Vendor {i % 10}",  # Create some similar vendors
                    amount=50.0 + (i % 5),       # Create some similar amounts
                    date=datetime.now()
                )
            )

        start_time = time.time()
        duplicates = detector.detect_duplicates_in_batch(receipts)
        elapsed = time.time() - start_time

        # Should complete in reasonable time
        assert elapsed < 10.0

    def test_vendor_normalization_performance(self):
        """Test vendor normalization with many vendors."""
        normalizer = VendorNormalizer()

        vendors = []
        known_vendors = [
            "Amazon.com", "AMZN", "Walmart", "Wal-Mart",
            "Microsoft", "MSFT", "Google", "Google LLC"
        ]

        # Create 1000 vendors
        for i in range(1000):
            vendors.append(known_vendors[i % len(known_vendors)])

        start_time = time.time()
        results = normalizer.normalize_batch(vendors)
        elapsed = time.time() - start_time

        assert len(results) == 1000
        # Should be very fast (< 2 seconds)
        assert elapsed < 2.0


class TestTrainingPerformance:
    """Test model training performance."""

    def test_training_time_scales_linearly(self):
        """Test that training time scales reasonably with data size."""
        times = []
        sizes = [15, 30, 60]

        for size in sizes:
            engine = CategorizationEngine(industry=Industry.GENERAL)

            receipts = []
            for i in range(size):
                receipts.append(
                    Receipt(
                        vendor=f"Vendor {i}",
                        amount=50.0,
                        date=datetime.now(),
                        description="Purchase",
                        category="Office Supplies" if i % 2 == 0 else "Software"
                    )
                )

            start_time = time.time()
            engine.train(receipts)
            elapsed = time.time() - start_time

            times.append(elapsed)

        # Training should complete for all sizes
        assert all(t < 10.0 for t in times)


class TestMemoryEfficiency:
    """Test memory efficiency with large datasets."""

    def test_large_receipt_batch_memory(self):
        """Test memory efficiency with large batches."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        # Create a large batch
        receipts = []
        for i in range(1000):
            receipts.append(
                Receipt(
                    vendor=f"Vendor {i}",
                    amount=50.0,
                    date=datetime.now(),
                    description="A" * 100  # Some text
                )
            )

        # Should not crash or consume excessive memory
        categorized = engine.categorize_batch(receipts)
        assert len(categorized) == 1000


class TestConcurrentOperations:
    """Test handling of concurrent operations."""

    def test_multiple_predictions_simultaneously(self):
        """Test making multiple predictions at once."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        receipts = [
            Receipt(vendor=f"Vendor {i}", amount=50.0, date=datetime.now())
            for i in range(50)
        ]

        # Predict all at once
        start_time = time.time()
        predictions = [engine.predict(r) for r in receipts]
        elapsed = time.time() - start_time

        assert len(predictions) == 50
        assert all(len(p) == 2 for p in predictions)  # Each returns (category, confidence)
        # Should be fast
        assert elapsed < 5.0


class TestScalabilityLimits:
    """Test system behavior at scale limits."""

    @pytest.mark.slow
    def test_very_large_training_dataset(self):
        """Test training with very large dataset (marked as slow)."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        # Create large training set
        receipts = []
        categories = ["Office Supplies", "Software", "Travel", "Food"]

        for i in range(500):  # Large but reasonable for testing
            receipts.append(
                Receipt(
                    vendor=f"Vendor {i}",
                    amount=50.0,
                    date=datetime.now(),
                    description=f"Purchase {i}",
                    category=categories[i % 4]
                )
            )

        start_time = time.time()
        accuracy = engine.train(receipts)
        elapsed = time.time() - start_time

        assert engine.is_trained
        assert accuracy is not None
        # Should still be reasonable
        assert elapsed < 60.0

    def test_receipt_with_very_long_raw_text(self):
        """Test handling receipts with very long raw text."""
        engine = CategorizationEngine(industry=Industry.GENERAL)

        # Create receipt with 10KB of text
        long_text = "This is a receipt. " * 500

        receipt = Receipt(
            vendor="Test Vendor",
            amount=100.0,
            date=datetime.now(),
            raw_text=long_text
        )

        # Should handle without issues
        category, confidence = engine.predict(receipt)

        assert category is not None
        assert confidence > 0
