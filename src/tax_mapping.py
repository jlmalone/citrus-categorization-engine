"""Tax category mapping for different jurisdictions."""

from typing import Dict, Optional
from .models import TaxJurisdiction


class TaxMapper:
    """Maps business categories to tax categories for different jurisdictions."""

    # IRS Schedule C categories
    IRS_SCHEDULE_C_CATEGORIES = {
        "advertising": "Advertising",
        "car_and_truck": "Car and truck expenses",
        "commissions": "Commissions and fees",
        "contract_labor": "Contract labor",
        "depletion": "Depletion",
        "depreciation": "Depreciation",
        "employee_benefits": "Employee benefit programs",
        "insurance": "Insurance (other than health)",
        "interest_mortgage": "Interest: Mortgage",
        "interest_other": "Interest: Other",
        "legal_professional": "Legal and professional services",
        "office_expense": "Office expense",
        "pension_profit_sharing": "Pension and profit-sharing plans",
        "rent_vehicles": "Rent or lease: Vehicles, machinery, equipment",
        "rent_property": "Rent or lease: Other business property",
        "repairs_maintenance": "Repairs and maintenance",
        "supplies": "Supplies",
        "taxes_licenses": "Taxes and licenses",
        "travel": "Travel",
        "meals": "Meals",
        "utilities": "Utilities",
        "wages": "Wages",
        "other": "Other expenses"
    }

    # CRA (Canada Revenue Agency) categories
    CRA_CATEGORIES = {
        "advertising": "Advertising",
        "meals_entertainment": "Meals and entertainment",
        "bad_debts": "Bad debts",
        "insurance": "Insurance",
        "interest_bank_charges": "Interest and bank charges",
        "business_tax": "Business tax, fees, licenses",
        "office_expenses": "Office expenses",
        "supplies": "Supplies",
        "legal_accounting": "Legal, accounting and other professional fees",
        "management_admin": "Management and administration fees",
        "rent": "Rent",
        "maintenance_repairs": "Maintenance and repairs",
        "salaries_wages": "Salaries, wages and benefits",
        "property_taxes": "Property taxes",
        "travel": "Travel",
        "telephone_utilities": "Telephone and utilities",
        "fuel_costs": "Fuel costs",
        "delivery_freight": "Delivery, freight and express",
        "motor_vehicle": "Motor vehicle expenses",
        "other": "Other expenses"
    }

    # HMRC (UK) categories
    HMRC_CATEGORIES = {
        "cost_of_goods": "Cost of goods bought for resale",
        "construction_industry": "Construction industry costs",
        "wages_salaries": "Wages, salaries and other staff costs",
        "car_van_travel": "Car, van and travel expenses",
        "rent_rates_power": "Rent, rates, power and insurance costs",
        "phone_stationery": "Phone, fax, stationery and other office costs",
        "advertising_promotion": "Advertising and business entertainment costs",
        "interest_finance": "Interest on bank and other loans",
        "bank_charges": "Bank, credit card and other financial charges",
        "irrecoverable_debts": "Irrecoverable debts written off",
        "accountancy_legal": "Accountancy, legal and other professional fees",
        "depreciation": "Depreciation and loss/profit on sale of assets",
        "other": "Other business expenses"
    }

    # Mapping from general categories to tax categories
    CATEGORY_MAPPINGS = {
        TaxJurisdiction.IRS_SCHEDULE_C: {
            "Food & Dining": "meals",
            "Restaurants": "meals",
            "Groceries": "supplies",
            "Office Supplies": "office_expense",
            "Software": "office_expense",
            "Internet": "utilities",
            "Phone": "utilities",
            "Electricity": "utilities",
            "Gas": "utilities",
            "Water": "utilities",
            "Rent": "rent_property",
            "Vehicle Lease": "rent_vehicles",
            "Equipment Rental": "rent_vehicles",
            "Advertising": "advertising",
            "Marketing": "advertising",
            "Legal Fees": "legal_professional",
            "Accounting": "legal_professional",
            "Consulting": "legal_professional",
            "Insurance": "insurance",
            "Travel": "travel",
            "Hotels": "travel",
            "Airfare": "travel",
            "Fuel": "car_and_truck",
            "Parking": "car_and_truck",
            "Repairs": "repairs_maintenance",
            "Maintenance": "repairs_maintenance",
            "Shipping": "other",
            "Banking Fees": "other",
        },
        TaxJurisdiction.CRA: {
            "Food & Dining": "meals_entertainment",
            "Restaurants": "meals_entertainment",
            "Groceries": "supplies",
            "Office Supplies": "office_expenses",
            "Software": "office_expenses",
            "Internet": "telephone_utilities",
            "Phone": "telephone_utilities",
            "Electricity": "telephone_utilities",
            "Gas": "telephone_utilities",
            "Water": "telephone_utilities",
            "Rent": "rent",
            "Advertising": "advertising",
            "Marketing": "advertising",
            "Legal Fees": "legal_accounting",
            "Accounting": "legal_accounting",
            "Consulting": "legal_accounting",
            "Insurance": "insurance",
            "Travel": "travel",
            "Hotels": "travel",
            "Airfare": "travel",
            "Fuel": "fuel_costs",
            "Vehicle": "motor_vehicle",
            "Repairs": "maintenance_repairs",
            "Maintenance": "maintenance_repairs",
            "Shipping": "delivery_freight",
            "Banking Fees": "interest_bank_charges",
        },
        TaxJurisdiction.HMRC: {
            "Food & Dining": "advertising_promotion",
            "Restaurants": "advertising_promotion",
            "Groceries": "cost_of_goods",
            "Office Supplies": "phone_stationery",
            "Software": "phone_stationery",
            "Internet": "phone_stationery",
            "Phone": "phone_stationery",
            "Electricity": "rent_rates_power",
            "Gas": "rent_rates_power",
            "Water": "rent_rates_power",
            "Rent": "rent_rates_power",
            "Insurance": "rent_rates_power",
            "Advertising": "advertising_promotion",
            "Marketing": "advertising_promotion",
            "Legal Fees": "accountancy_legal",
            "Accounting": "accountancy_legal",
            "Consulting": "accountancy_legal",
            "Travel": "car_van_travel",
            "Hotels": "car_van_travel",
            "Airfare": "car_van_travel",
            "Fuel": "car_van_travel",
            "Vehicle": "car_van_travel",
            "Repairs": "other",
            "Maintenance": "other",
            "Shipping": "other",
            "Banking Fees": "bank_charges",
        }
    }

    def __init__(self, jurisdiction: TaxJurisdiction = TaxJurisdiction.IRS_SCHEDULE_C):
        """Initialize tax mapper with jurisdiction."""
        self.jurisdiction = jurisdiction

    def get_tax_category(self, business_category: str) -> Optional[str]:
        """Map business category to tax category."""
        mappings = self.CATEGORY_MAPPINGS.get(self.jurisdiction, {})
        tax_code = mappings.get(business_category)

        if not tax_code:
            return None

        # Get the full tax category name
        if self.jurisdiction == TaxJurisdiction.IRS_SCHEDULE_C:
            return self.IRS_SCHEDULE_C_CATEGORIES.get(tax_code, tax_code)
        elif self.jurisdiction == TaxJurisdiction.CRA:
            return self.CRA_CATEGORIES.get(tax_code, tax_code)
        elif self.jurisdiction == TaxJurisdiction.HMRC:
            return self.HMRC_CATEGORIES.get(tax_code, tax_code)

        return None

    def get_all_tax_categories(self) -> Dict[str, str]:
        """Get all available tax categories for the jurisdiction."""
        if self.jurisdiction == TaxJurisdiction.IRS_SCHEDULE_C:
            return self.IRS_SCHEDULE_C_CATEGORIES.copy()
        elif self.jurisdiction == TaxJurisdiction.CRA:
            return self.CRA_CATEGORIES.copy()
        elif self.jurisdiction == TaxJurisdiction.HMRC:
            return self.HMRC_CATEGORIES.copy()
        return {}
