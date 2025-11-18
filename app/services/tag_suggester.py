"""Smart tag suggestions for receipts"""

import logging
from typing import List, Dict, Set
import re
from datetime import datetime
from collections import Counter

from app.data.categories import get_category

logger = logging.getLogger(__name__)


class TagSuggester:
    """
    Suggest relevant tags for receipts based on various factors
    """

    # Common business-related keywords that make good tags
    BUSINESS_KEYWORDS = {
        'client', 'meeting', 'conference', 'travel', 'training',
        'equipment', 'supplies', 'marketing', 'advertising',
        'subscription', 'software', 'maintenance', 'repair',
        'consulting', 'professional', 'development', 'research'
    }

    # Tax-related tags
    TAX_TAGS = {
        'deductible', 'tax-deductible', 'business-expense',
        'capital-expense', 'operating-expense'
    }

    # Time-based tags
    QUARTER_TAGS = ['Q1', 'Q2', 'Q3', 'Q4']
    MONTH_TAGS = [
        'january', 'february', 'march', 'april', 'may', 'june',
        'july', 'august', 'september', 'october', 'november', 'december'
    ]

    def __init__(self):
        self.custom_rules: Dict[str, List[str]] = {}
        self.tag_history: Dict[str, Counter] = {}  # vendor -> tag counts

    def suggest_tags(
        self,
        vendor: str,
        description: str,
        category_id: str,
        amount: float,
        date: datetime,
        max_tags: int = 5
    ) -> List[Dict[str, any]]:
        """
        Suggest tags for a receipt

        Args:
            vendor: Vendor name
            description: Receipt description
            category_id: Assigned category
            amount: Transaction amount
            date: Transaction date
            max_tags: Maximum number of tags to suggest

        Returns:
            List of tag suggestions with confidence scores
        """
        suggestions = []

        # Add category-based tag
        category = get_category(category_id)
        if category:
            suggestions.append({
                'tag': category.name.lower().replace(' ', '-'),
                'confidence': 0.9,
                'reason': 'Based on category'
            })

        # Add time-based tags
        quarter = (date.month - 1) // 3 + 1
        suggestions.append({
            'tag': f'Q{quarter}-{date.year}',
            'confidence': 1.0,
            'reason': 'Time period'
        })

        suggestions.append({
            'tag': date.strftime('%B').lower(),
            'confidence': 1.0,
            'reason': 'Month'
        })

        # Extract keywords from description
        keyword_tags = self._extract_keyword_tags(description)
        for tag, confidence in keyword_tags:
            suggestions.append({
                'tag': tag,
                'confidence': confidence,
                'reason': 'Keyword match'
            })

        # Add amount-based tags
        if amount > 1000:
            suggestions.append({
                'tag': 'large-expense',
                'confidence': 0.7,
                'reason': 'High amount'
            })
        elif amount < 50:
            suggestions.append({
                'tag': 'small-expense',
                'confidence': 0.6,
                'reason': 'Low amount'
            })

        # Check vendor history
        vendor_tags = self._get_vendor_tags(vendor)
        for tag, confidence in vendor_tags:
            suggestions.append({
                'tag': tag,
                'confidence': confidence,
                'reason': 'Vendor history'
            })

        # Add custom rule-based tags
        custom_tags = self._apply_custom_rules(vendor, description)
        for tag in custom_tags:
            suggestions.append({
                'tag': tag,
                'confidence': 0.8,
                'reason': 'Custom rule'
            })

        # Deduplicate and sort by confidence
        seen = set()
        unique_suggestions = []
        for suggestion in suggestions:
            if suggestion['tag'] not in seen:
                seen.add(suggestion['tag'])
                unique_suggestions.append(suggestion)

        unique_suggestions.sort(key=lambda x: x['confidence'], reverse=True)

        return unique_suggestions[:max_tags]

    def _extract_keyword_tags(self, text: str) -> List[tuple]:
        """
        Extract keyword-based tags from text

        Args:
            text: Text to analyze

        Returns:
            List of (tag, confidence) tuples
        """
        text_lower = text.lower()
        tags = []

        # Check business keywords
        for keyword in self.BUSINESS_KEYWORDS:
            if keyword in text_lower:
                tags.append((keyword, 0.8))

        # Extract hashtags if present
        hashtags = re.findall(r'#(\w+)', text)
        for hashtag in hashtags:
            tags.append((hashtag.lower(), 0.9))

        return tags

    def _get_vendor_tags(self, vendor: str) -> List[tuple]:
        """
        Get commonly used tags for a vendor

        Args:
            vendor: Vendor name

        Returns:
            List of (tag, confidence) tuples
        """
        vendor_key = vendor.lower().strip()

        if vendor_key in self.tag_history:
            tag_counts = self.tag_history[vendor_key]
            total = sum(tag_counts.values())

            if total > 0:
                # Return top tags with confidence based on frequency
                return [
                    (tag, count / total)
                    for tag, count in tag_counts.most_common(3)
                    if count / total > 0.3  # At least 30% usage
                ]

        return []

    def _apply_custom_rules(self, vendor: str, description: str) -> List[str]:
        """
        Apply custom tagging rules

        Args:
            vendor: Vendor name
            description: Receipt description

        Returns:
            List of tags from custom rules
        """
        tags = []
        text = f"{vendor} {description}".lower()

        for pattern, rule_tags in self.custom_rules.items():
            if re.search(pattern, text, re.IGNORECASE):
                tags.extend(rule_tags)

        return tags

    def record_tag_usage(self, vendor: str, tags: List[str]):
        """
        Record which tags were used for a vendor

        Args:
            vendor: Vendor name
            tags: List of tags used
        """
        vendor_key = vendor.lower().strip()

        if vendor_key not in self.tag_history:
            self.tag_history[vendor_key] = Counter()

        for tag in tags:
            self.tag_history[vendor_key][tag] += 1

    def add_custom_rule(self, pattern: str, tags: List[str]):
        """
        Add a custom tagging rule

        Args:
            pattern: Regex pattern to match
            tags: Tags to apply when pattern matches
        """
        self.custom_rules[pattern] = tags

    def get_popular_tags(self, limit: int = 20) -> List[tuple]:
        """
        Get most popular tags across all vendors

        Args:
            limit: Maximum number of tags to return

        Returns:
            List of (tag, count) tuples
        """
        all_tags = Counter()

        for vendor_tags in self.tag_history.values():
            all_tags.update(vendor_tags)

        return all_tags.most_common(limit)

    def suggest_tag_consolidation(self, similarity_threshold: float = 0.8) -> List[Dict]:
        """
        Suggest similar tags that could be consolidated

        Args:
            similarity_threshold: Minimum similarity to suggest consolidation

        Returns:
            List of consolidation suggestions
        """
        from fuzzywuzzy import fuzz

        all_tags = set()
        for vendor_tags in self.tag_history.values():
            all_tags.update(vendor_tags.keys())

        suggestions = []
        processed = set()

        for tag1 in all_tags:
            if tag1 in processed:
                continue

            similar = [tag1]

            for tag2 in all_tags:
                if tag2 == tag1 or tag2 in processed:
                    continue

                similarity = fuzz.ratio(tag1, tag2) / 100.0

                if similarity >= similarity_threshold:
                    similar.append(tag2)
                    processed.add(tag2)

            if len(similar) > 1:
                suggestions.append({
                    'tags': similar,
                    'suggested_canonical': min(similar, key=len)  # Use shortest
                })
                processed.add(tag1)

        return suggestions
