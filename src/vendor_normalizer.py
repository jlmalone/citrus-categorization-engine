"""Vendor name normalization."""

import re
from typing import Dict, List
from difflib import SequenceMatcher

from .models import VendorNormalization


class VendorNormalizer:
    """Normalizes vendor names to canonical forms."""

    # Common vendor name variations
    KNOWN_VENDORS = {
        "amazon": ["amazon.com", "amzn", "amazon marketplace", "amazon web services", "aws"],
        "microsoft": ["msft", "microsoft corp", "microsoft corporation"],
        "google": ["google llc", "google inc", "google workspace", "google ads"],
        "walmart": ["wal-mart", "walmart supercenter", "walmart.com"],
        "target": ["target stores", "target.com"],
        "starbucks": ["starbucks coffee", "starbucks cafe"],
        "ups": ["united parcel service", "ups store"],
        "fedex": ["federal express", "fedex office"],
        "at&t": ["att", "at&t mobility", "at and t"],
        "verizon": ["verizon wireless"],
        "comcast": ["comcast cable", "xfinity"],
        "costco": ["costco wholesale"],
        "home depot": ["the home depot", "homedepot.com"],
        "staples": ["staples office", "staples.com"],
        "office depot": ["officedepot", "office depot officemax"],
    }

    # Build reverse lookup
    VENDOR_LOOKUP = {}
    for canonical, variations in KNOWN_VENDORS.items():
        for variation in variations:
            VENDOR_LOOKUP[variation.lower()] = canonical
        VENDOR_LOOKUP[canonical.lower()] = canonical

    def __init__(self, similarity_threshold: float = 0.85):
        """Initialize vendor normalizer."""
        self.similarity_threshold = similarity_threshold
        self.custom_mappings: Dict[str, str] = {}

    def _clean_vendor_name(self, vendor: str) -> str:
        """Clean vendor name by removing common suffixes and characters."""
        # Remove common business suffixes
        cleaned = re.sub(
            r'\b(inc|llc|corp|corporation|co|company|ltd|limited)\b',
            '',
            vendor.lower(),
            flags=re.IGNORECASE
        )

        # Remove special characters except spaces
        cleaned = re.sub(r'[^a-z0-9\s]', '', cleaned)

        # Remove extra whitespace
        cleaned = ' '.join(cleaned.split())

        return cleaned.strip()

    def _find_best_match(self, vendor: str) -> tuple[str, float]:
        """Find best matching canonical vendor name."""
        cleaned = self._clean_vendor_name(vendor)

        # Check exact match in known vendors
        if cleaned in self.VENDOR_LOOKUP:
            return self.VENDOR_LOOKUP[cleaned], 1.0

        # Check custom mappings
        if cleaned in self.custom_mappings:
            return self.custom_mappings[cleaned], 1.0

        # Check fuzzy match
        best_match = None
        best_score = 0.0

        for variation, canonical in self.VENDOR_LOOKUP.items():
            score = SequenceMatcher(None, cleaned, variation).ratio()
            if score > best_score:
                best_score = score
                best_match = canonical

        if best_score >= self.similarity_threshold and best_match:
            return best_match, best_score

        # No good match found, return cleaned name
        return cleaned, 0.5

    def normalize(self, vendor: str) -> VendorNormalization:
        """Normalize a vendor name."""
        normalized, confidence = self._find_best_match(vendor)

        return VendorNormalization(
            original=vendor,
            normalized=normalized,
            confidence=confidence
        )

    def add_custom_mapping(self, variation: str, canonical: str):
        """Add a custom vendor mapping."""
        cleaned = self._clean_vendor_name(variation)
        self.custom_mappings[cleaned] = canonical

    def normalize_batch(self, vendors: List[str]) -> List[VendorNormalization]:
        """Normalize a batch of vendor names."""
        return [self.normalize(vendor) for vendor in vendors]
