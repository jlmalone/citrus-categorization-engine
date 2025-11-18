"""Vendor name normalization"""

import re
import logging
from typing import Dict, Optional
from fuzzywuzzy import fuzz

logger = logging.getLogger(__name__)


class VendorNormalizer:
    """
    Normalize vendor names to handle variations and duplicates
    """

    # Common business suffixes to remove
    BUSINESS_SUFFIXES = [
        r'\s+inc\.?$',
        r'\s+llc\.?$',
        r'\s+ltd\.?$',
        r'\s+corp\.?$',
        r'\s+co\.?$',
        r'\s+company$',
        r'\s+corporation$',
    ]

    # Common location patterns
    LOCATION_PATTERNS = [
        r'#\d+$',  # Store number
        r'\d{3,5}$',  # Store number
        r'store\s*\d+',
    ]

    # Common prefixes/suffixes from payment processors
    PAYMENT_PROCESSORS = [
        r'^sq\s+\*',  # Square
        r'^tst\s+\*',  # Toast
        r'^sp\s+\*',  # Stripe
        r'\*\s*\d{4}$',  # Last 4 digits of card
    ]

    def __init__(self):
        self.vendor_mapping: Dict[str, str] = {}
        self.normalized_cache: Dict[str, str] = {}

    def normalize(self, vendor: str) -> str:
        """
        Normalize a vendor name

        Args:
            vendor: Raw vendor name

        Returns:
            Normalized vendor name
        """
        # Check cache first
        if vendor in self.normalized_cache:
            return self.normalized_cache[vendor]

        # Check manual mappings
        if vendor.lower() in self.vendor_mapping:
            normalized = self.vendor_mapping[vendor.lower()]
            self.normalized_cache[vendor] = normalized
            return normalized

        original = vendor
        normalized = vendor.lower().strip()

        # Remove payment processor prefixes
        for pattern in self.PAYMENT_PROCESSORS:
            normalized = re.sub(pattern, '', normalized, flags=re.IGNORECASE).strip()

        # Remove business suffixes
        for pattern in self.BUSINESS_SUFFIXES:
            normalized = re.sub(pattern, '', normalized, flags=re.IGNORECASE).strip()

        # Remove location identifiers
        for pattern in self.LOCATION_PATTERNS:
            normalized = re.sub(pattern, '', normalized, flags=re.IGNORECASE).strip()

        # Remove extra whitespace
        normalized = re.sub(r'\s+', ' ', normalized).strip()

        # Remove special characters at the end
        normalized = re.sub(r'[^\w\s]+$', '', normalized).strip()

        # Capitalize properly
        if normalized:
            normalized = normalized.title()
        else:
            normalized = original  # Fallback to original if normalization resulted in empty string

        self.normalized_cache[vendor] = normalized
        return normalized

    def add_mapping(self, variations: list, canonical: str):
        """
        Add manual vendor name mappings

        Args:
            variations: List of vendor name variations
            canonical: Canonical vendor name
        """
        for variation in variations:
            self.vendor_mapping[variation.lower()] = canonical

    def find_similar_vendors(
        self,
        vendor: str,
        vendor_list: list,
        threshold: int = 80
    ) -> list:
        """
        Find similar vendor names in a list

        Args:
            vendor: Vendor name to match
            vendor_list: List of vendor names to search
            threshold: Similarity threshold (0-100)

        Returns:
            List of similar vendors with similarity scores
        """
        vendor_normalized = self.normalize(vendor)
        similar = []

        for candidate in vendor_list:
            candidate_normalized = self.normalize(candidate)

            # Calculate similarity
            similarity = fuzz.ratio(vendor_normalized, candidate_normalized)

            if similarity >= threshold:
                similar.append({
                    'vendor': candidate,
                    'normalized': candidate_normalized,
                    'similarity': similarity
                })

        # Sort by similarity descending
        similar.sort(key=lambda x: x['similarity'], reverse=True)

        return similar

    def suggest_canonical_name(self, variations: list) -> str:
        """
        Suggest a canonical name from a list of variations

        Args:
            variations: List of vendor name variations

        Returns:
            Suggested canonical name
        """
        if not variations:
            return ""

        # Normalize all variations
        normalized = [self.normalize(v) for v in variations]

        # Pick the most common one, or the shortest clean one
        from collections import Counter
        counts = Counter(normalized)

        if counts:
            # Return most common
            return counts.most_common(1)[0][0]

        return self.normalize(variations[0])

    def clear_cache(self):
        """Clear the normalization cache"""
        self.normalized_cache.clear()


# Pre-configured common vendor mappings
DEFAULT_VENDOR_MAPPINGS = {
    # Gas stations
    'shell': ['shell oil', 'shell gas', 'shell fuel'],
    'chevron': ['chevron gas', 'chevron fuel'],
    'bp': ['bp gas', 'bp fuel', 'british petroleum'],
    'exxon': ['exxon mobil', 'exxonmobil'],

    # Restaurants
    'starbucks': ['starbucks coffee', 'starbucks cafe'],
    'mcdonalds': ["mcdonald's", 'mcdonalds restaurant'],
    'subway': ['subway sandwiches'],

    # Retail
    'walmart': ['wal-mart', 'walmart stores'],
    'target': ['target stores'],
    'amazon': ['amazon.com', 'amzn mktp'],

    # Office supply
    'staples': ['staples office'],
    'office depot': ['officedepot', 'office depot/officemax'],

    # Others
    'fedex': ['federal express', 'fedex office'],
    'ups': ['ups store', 'united parcel service'],
}


def create_default_normalizer() -> VendorNormalizer:
    """Create a vendor normalizer with default mappings"""
    normalizer = VendorNormalizer()

    for canonical, variations in DEFAULT_VENDOR_MAPPINGS.items():
        normalizer.add_mapping(variations, canonical.title())

    return normalizer
