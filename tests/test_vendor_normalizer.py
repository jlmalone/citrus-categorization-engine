"""Tests for vendor normalization."""

import pytest
from src.vendor_normalizer import VendorNormalizer


class TestVendorNormalizer:
    """Test VendorNormalizer class."""

    def test_initialize_normalizer(self):
        """Test normalizer initialization."""
        normalizer = VendorNormalizer()

        assert normalizer.similarity_threshold == 0.85
        assert isinstance(normalizer.custom_mappings, dict)

    def test_amazon_normalization(self):
        """Test Amazon vendor normalization."""
        normalizer = VendorNormalizer()

        variations = [
            "Amazon.com",
            "AMZN",
            "Amazon Marketplace",
            "Amazon Web Services"
        ]

        for variation in variations:
            result = normalizer.normalize(variation)
            assert result.normalized == "amazon"
            assert result.original == variation

    def test_walmart_normalization(self):
        """Test Walmart vendor normalization."""
        normalizer = VendorNormalizer()

        result = normalizer.normalize("Wal-Mart Supercenter")
        assert result.normalized == "walmart"

        result = normalizer.normalize("WALMART.COM")
        assert result.normalized == "walmart"

    def test_clean_vendor_name(self):
        """Test vendor name cleaning."""
        normalizer = VendorNormalizer()

        # Test suffix removal
        cleaned = normalizer._clean_vendor_name("Microsoft Corporation")
        assert "corporation" not in cleaned

        cleaned = normalizer._clean_vendor_name("Apple Inc.")
        assert "inc" not in cleaned

        cleaned = normalizer._clean_vendor_name("Google LLC")
        assert "llc" not in cleaned

    def test_special_character_removal(self):
        """Test special character removal."""
        normalizer = VendorNormalizer()

        cleaned = normalizer._clean_vendor_name("AT&T Mobility")
        assert "&" not in cleaned

    def test_microsoft_normalization(self):
        """Test Microsoft vendor normalization."""
        normalizer = VendorNormalizer()

        variations = ["MSFT", "Microsoft Corp", "Microsoft Corporation"]

        for variation in variations:
            result = normalizer.normalize(variation)
            assert result.normalized == "microsoft"

    def test_google_normalization(self):
        """Test Google vendor normalization."""
        normalizer = VendorNormalizer()

        variations = ["Google LLC", "Google Inc", "Google Workspace"]

        for variation in variations:
            result = normalizer.normalize(variation)
            assert result.normalized == "google"

    def test_confidence_score(self):
        """Test confidence scoring."""
        normalizer = VendorNormalizer()

        # Exact match should have high confidence
        result = normalizer.normalize("Amazon")
        assert result.confidence >= 0.9

    def test_unknown_vendor(self):
        """Test handling of unknown vendors."""
        normalizer = VendorNormalizer()

        result = normalizer.normalize("Unknown Small Business LLC")

        # Should return cleaned name
        assert "llc" not in result.normalized.lower()
        assert result.confidence < 1.0

    def test_custom_mapping(self):
        """Test adding custom vendor mappings."""
        normalizer = VendorNormalizer()

        normalizer.add_custom_mapping("My Local Store", "local_store")
        result = normalizer.normalize("My Local Store")

        assert result.normalized == "local_store"
        assert result.confidence == 1.0

    def test_batch_normalization(self):
        """Test batch vendor normalization."""
        normalizer = VendorNormalizer()

        vendors = [
            "Amazon.com",
            "Walmart Supercenter",
            "MSFT",
            "Google Workspace"
        ]

        results = normalizer.normalize_batch(vendors)

        assert len(results) == 4
        assert all(isinstance(r.normalized, str) for r in results)
        assert all(0 <= r.confidence <= 1 for r in results)

    def test_starbucks_normalization(self):
        """Test Starbucks normalization."""
        normalizer = VendorNormalizer()

        result = normalizer.normalize("Starbucks Coffee")
        assert result.normalized == "starbucks"

    def test_ups_normalization(self):
        """Test UPS normalization."""
        normalizer = VendorNormalizer()

        result = normalizer.normalize("United Parcel Service")
        assert result.normalized == "ups"

        result = normalizer.normalize("UPS Store")
        assert result.normalized == "ups"

    def test_fedex_normalization(self):
        """Test FedEx normalization."""
        normalizer = VendorNormalizer()

        result = normalizer.normalize("Federal Express")
        assert result.normalized == "fedex"

    def test_case_insensitive(self):
        """Test case insensitive matching."""
        normalizer = VendorNormalizer()

        result1 = normalizer.normalize("AMAZON")
        result2 = normalizer.normalize("amazon")
        result3 = normalizer.normalize("Amazon")

        assert result1.normalized == result2.normalized == result3.normalized

    def test_whitespace_handling(self):
        """Test handling of extra whitespace."""
        normalizer = VendorNormalizer()

        result = normalizer.normalize("  Amazon   .com  ")
        assert result.normalized == "amazon"

    def test_similarity_threshold(self):
        """Test custom similarity threshold."""
        # Lower threshold
        normalizer = VendorNormalizer(similarity_threshold=0.7)

        result = normalizer.normalize("Amazn")  # Typo
        # With lower threshold, might match Amazon
        assert isinstance(result.normalized, str)
