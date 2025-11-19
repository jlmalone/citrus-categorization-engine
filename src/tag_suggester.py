"""Smart tag suggestions for receipts."""

from typing import List, Set
import re

from .models import Receipt


class TagSuggester:
    """Suggests relevant tags for receipts."""

    # Predefined tag categories
    TAG_PATTERNS = {
        # Tax related
        "tax_deductible": ["deductible", "business expense", "tax"],
        "non_deductible": ["personal", "non-business"],
        "capital_expense": ["equipment", "furniture", "vehicle", "machinery"],

        # Recurring
        "recurring": ["subscription", "monthly", "annual", "renewal"],
        "one_time": ["one-time", "onetime"],

        # Payment method
        "credit_card": ["visa", "mastercard", "amex", "discover"],
        "cash": ["cash"],
        "check": ["check", "cheque"],

        # Urgency
        "urgent": ["urgent", "immediate", "rush"],
        "overdue": ["overdue", "past due", "late"],

        # Size
        "large_purchase": [],  # Handled by amount
        "small_purchase": [],  # Handled by amount

        # Purpose
        "marketing_expense": ["ad", "marketing", "promotion", "campaign"],
        "operational": ["operation", "maintenance", "repair"],
        "growth": ["expansion", "new", "growth"],

        # Client related
        "client_billable": ["billable", "client", "reimbursable"],
        "internal": ["internal", "office"],
    }

    def __init__(self, large_purchase_threshold: float = 1000.0):
        """Initialize tag suggester."""
        self.large_purchase_threshold = large_purchase_threshold

    def _extract_keywords(self, receipt: Receipt) -> Set[str]:
        """Extract keywords from receipt."""
        keywords = set()

        # Extract from vendor
        if receipt.vendor:
            keywords.update(receipt.vendor.lower().split())

        # Extract from description
        if receipt.description:
            keywords.update(receipt.description.lower().split())

        # Extract from raw text
        if receipt.raw_text:
            # Remove special characters and split
            words = re.findall(r'\w+', receipt.raw_text.lower())
            keywords.update(words)

        return keywords

    def suggest_tags(self, receipt: Receipt) -> List[str]:
        """Suggest tags for a receipt."""
        tags = []
        keywords = self._extract_keywords(receipt)

        # Check pattern-based tags
        for tag, patterns in self.TAG_PATTERNS.items():
            for pattern in patterns:
                if any(pattern in keyword for keyword in keywords):
                    tags.append(tag)
                    break

        # Amount-based tags
        if receipt.amount >= self.large_purchase_threshold:
            tags.append("large_purchase")
        elif receipt.amount < 50:
            tags.append("small_purchase")

        # Category-based tags
        if receipt.category:
            if "software" in receipt.category.lower() or "saas" in receipt.category.lower():
                tags.append("digital")
            if "travel" in receipt.category.lower():
                tags.append("travel_expense")
            if "office" in receipt.category.lower():
                tags.append("office_expense")

        # Remove duplicates and sort
        return sorted(list(set(tags)))

    def suggest_tags_batch(self, receipts: List[Receipt]) -> List[List[str]]:
        """Suggest tags for a batch of receipts."""
        return [self.suggest_tags(receipt) for receipt in receipts]
