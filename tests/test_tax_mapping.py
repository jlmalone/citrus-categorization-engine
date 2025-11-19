"""Tests for tax mapping functionality."""

import pytest
from src.tax_mapping import TaxMapper
from src.models import TaxJurisdiction


class TestTaxMapper:
    """Test TaxMapper class."""

    def test_irs_schedule_c_mapping(self):
        """Test IRS Schedule C tax mapping."""
        mapper = TaxMapper(TaxJurisdiction.IRS_SCHEDULE_C)

        assert mapper.get_tax_category("Office Supplies") == "Office expense"
        assert mapper.get_tax_category("Advertising") == "Advertising"
        assert mapper.get_tax_category("Travel") == "Travel"
        assert mapper.get_tax_category("Legal Fees") == "Legal and professional services"

    def test_cra_mapping(self):
        """Test CRA (Canada) tax mapping."""
        mapper = TaxMapper(TaxJurisdiction.CRA)

        assert mapper.get_tax_category("Office Supplies") == "Office expenses"
        assert mapper.get_tax_category("Advertising") == "Advertising"
        assert mapper.get_tax_category("Internet") == "Telephone and utilities"

    def test_hmrc_mapping(self):
        """Test HMRC (UK) tax mapping."""
        mapper = TaxMapper(TaxJurisdiction.HMRC)

        assert mapper.get_tax_category("Office Supplies") == "Phone, fax, stationery and other office costs"
        assert mapper.get_tax_category("Advertising") == "Advertising and business entertainment costs"
        assert mapper.get_tax_category("Rent") == "Rent, rates, power and insurance costs"

    def test_unmapped_category(self):
        """Test handling of unmapped category."""
        mapper = TaxMapper(TaxJurisdiction.IRS_SCHEDULE_C)
        result = mapper.get_tax_category("Unknown Category")

        assert result is None

    def test_get_all_tax_categories_irs(self):
        """Test getting all IRS tax categories."""
        mapper = TaxMapper(TaxJurisdiction.IRS_SCHEDULE_C)
        categories = mapper.get_all_tax_categories()

        assert isinstance(categories, dict)
        assert "advertising" in categories
        assert "office_expense" in categories
        assert categories["advertising"] == "Advertising"

    def test_get_all_tax_categories_cra(self):
        """Test getting all CRA tax categories."""
        mapper = TaxMapper(TaxJurisdiction.CRA)
        categories = mapper.get_all_tax_categories()

        assert isinstance(categories, dict)
        assert "advertising" in categories
        assert "office_expenses" in categories

    def test_get_all_tax_categories_hmrc(self):
        """Test getting all HMRC tax categories."""
        mapper = TaxMapper(TaxJurisdiction.HMRC)
        categories = mapper.get_all_tax_categories()

        assert isinstance(categories, dict)
        assert "advertising_promotion" in categories
        assert "phone_stationery" in categories

    def test_meals_category_irs(self):
        """Test meals category mapping for IRS."""
        mapper = TaxMapper(TaxJurisdiction.IRS_SCHEDULE_C)

        assert mapper.get_tax_category("Food & Dining") == "Meals"
        assert mapper.get_tax_category("Restaurants") == "Meals"

    def test_vehicle_expenses_irs(self):
        """Test vehicle expense mapping for IRS."""
        mapper = TaxMapper(TaxJurisdiction.IRS_SCHEDULE_C)

        assert mapper.get_tax_category("Fuel") == "Car and truck expenses"
        assert mapper.get_tax_category("Parking") == "Car and truck expenses"

    def test_utilities_mapping(self):
        """Test utilities mapping across jurisdictions."""
        irs_mapper = TaxMapper(TaxJurisdiction.IRS_SCHEDULE_C)
        cra_mapper = TaxMapper(TaxJurisdiction.CRA)

        assert irs_mapper.get_tax_category("Electricity") == "Utilities"
        assert cra_mapper.get_tax_category("Electricity") == "Telephone and utilities"
