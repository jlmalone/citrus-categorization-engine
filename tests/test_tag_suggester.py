"""Tests for tag suggestion."""

from datetime import datetime
import pytest
from src.tag_suggester import TagSuggester
from src.models import Receipt


class TestTagSuggester:
    """Test TagSuggester class."""

    def test_initialize_suggester(self):
        """Test suggester initialization."""
        suggester = TagSuggester()

        assert suggester.large_purchase_threshold == 1000.0

    def test_custom_threshold(self):
        """Test custom large purchase threshold."""
        suggester = TagSuggester(large_purchase_threshold=500.0)

        assert suggester.large_purchase_threshold == 500.0

    def test_large_purchase_tag(self):
        """Test large purchase tag suggestion."""
        suggester = TagSuggester(large_purchase_threshold=1000.0)

        receipt = Receipt(
            vendor="Dell",
            amount=1500.00,
            date=datetime.now(),
            description="Laptop"
        )

        tags = suggester.suggest_tags(receipt)

        assert "large_purchase" in tags

    def test_small_purchase_tag(self):
        """Test small purchase tag suggestion."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Coffee Shop",
            amount=5.50,
            date=datetime.now()
        )

        tags = suggester.suggest_tags(receipt)

        assert "small_purchase" in tags

    def test_recurring_tag(self):
        """Test recurring tag suggestion."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Netflix",
            amount=15.99,
            date=datetime.now(),
            description="Monthly subscription"
        )

        tags = suggester.suggest_tags(receipt)

        assert "recurring" in tags

    def test_tax_deductible_tag(self):
        """Test tax deductible tag suggestion."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Office Depot",
            amount=100.00,
            date=datetime.now(),
            description="Business expense - tax deductible"
        )

        tags = suggester.suggest_tags(receipt)

        assert "tax_deductible" in tags

    def test_capital_expense_tag(self):
        """Test capital expense tag suggestion."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Ford",
            amount=35000.00,
            date=datetime.now(),
            description="Vehicle purchase"
        )

        tags = suggester.suggest_tags(receipt)

        assert "capital_expense" in tags

    def test_marketing_expense_tag(self):
        """Test marketing expense tag suggestion."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Google Ads",
            amount=500.00,
            date=datetime.now(),
            description="Marketing campaign"
        )

        tags = suggester.suggest_tags(receipt)

        assert "marketing_expense" in tags

    def test_client_billable_tag(self):
        """Test client billable tag suggestion."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Hotel",
            amount=200.00,
            date=datetime.now(),
            description="Client meeting - billable"
        )

        tags = suggester.suggest_tags(receipt)

        assert "client_billable" in tags

    def test_urgent_tag(self):
        """Test urgent tag suggestion."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Repair Shop",
            amount=300.00,
            date=datetime.now(),
            description="Urgent repair needed"
        )

        tags = suggester.suggest_tags(receipt)

        assert "urgent" in tags

    def test_category_based_tags(self):
        """Test tags based on category."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Adobe",
            amount=52.99,
            date=datetime.now(),
            category="Software & SaaS"
        )

        tags = suggester.suggest_tags(receipt)

        assert "digital" in tags

    def test_travel_tag(self):
        """Test travel expense tag."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="United Airlines",
            amount=450.00,
            date=datetime.now(),
            category="Travel"
        )

        tags = suggester.suggest_tags(receipt)

        assert "travel_expense" in tags

    def test_office_expense_tag(self):
        """Test office expense tag."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Staples",
            amount=75.00,
            date=datetime.now(),
            category="Office Supplies"
        )

        tags = suggester.suggest_tags(receipt)

        assert "office_expense" in tags

    def test_batch_tag_suggestion(self):
        """Test batch tag suggestions."""
        suggester = TagSuggester()

        receipts = [
            Receipt(vendor="A", amount=5.0, date=datetime.now()),
            Receipt(vendor="B", amount=1500.0, date=datetime.now()),
            Receipt(vendor="C", amount=100.0, date=datetime.now(), description="subscription")
        ]

        tag_results = suggester.suggest_tags_batch(receipts)

        assert len(tag_results) == 3
        assert isinstance(tag_results[0], list)
        assert "small_purchase" in tag_results[0]
        assert "large_purchase" in tag_results[1]
        assert "recurring" in tag_results[2]

    def test_no_duplicate_tags(self):
        """Test that suggested tags don't have duplicates."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Test",
            amount=100.0,
            date=datetime.now(),
            description="tax deductible business tax expense"
        )

        tags = suggester.suggest_tags(receipt)

        # Should not have duplicate tags
        assert len(tags) == len(set(tags))

    def test_extract_keywords(self):
        """Test keyword extraction from receipt."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Amazon Web Services",
            amount=100.0,
            date=datetime.now(),
            description="Cloud hosting subscription",
            raw_text="AWS Invoice Monthly Charge"
        )

        keywords = suggester._extract_keywords(receipt)

        assert "amazon" in keywords or "aws" in keywords
        assert "cloud" in keywords or "subscription" in keywords

    def test_tags_are_sorted(self):
        """Test that tags are returned sorted."""
        suggester = TagSuggester()

        receipt = Receipt(
            vendor="Google",
            amount=1500.0,
            date=datetime.now(),
            description="urgent marketing campaign"
        )

        tags = suggester.suggest_tags(receipt)

        # Tags should be sorted alphabetically
        assert tags == sorted(tags)
