"""Tax category mappings for different jurisdictions"""

from typing import Dict, List, Optional
from dataclasses import dataclass
from enum import Enum


class TaxJurisdiction(str, Enum):
    """Supported tax jurisdictions"""
    IRS_SCHEDULE_C = "irs_schedule_c"  # USA
    CRA = "cra"  # Canada
    HMRC = "hmrc"  # UK


@dataclass
class TaxCategory:
    """Tax category information"""
    code: str
    name: str
    description: str
    line_number: Optional[str] = None


# IRS Schedule C Mappings (USA)
IRS_SCHEDULE_C_MAPPING = {
    "office_supplies": TaxCategory(
        code="18",
        name="Office Expense",
        description="Office supplies and expenses",
        line_number="18"
    ),
    "office_equipment": TaxCategory(
        code="13",
        name="Depreciation",
        description="Equipment and machinery depreciation",
        line_number="13"
    ),
    "meals": TaxCategory(
        code="24b",
        name="Meals",
        description="Business meals (50% deductible)",
        line_number="24b"
    ),
    "fuel": TaxCategory(
        code="9",
        name="Car and Truck Expenses",
        description="Vehicle expenses including fuel",
        line_number="9"
    ),
    "parking": TaxCategory(
        code="9",
        name="Car and Truck Expenses",
        description="Parking fees and tolls",
        line_number="9"
    ),
    "public_transit": TaxCategory(
        code="24a",
        name="Travel",
        description="Travel expenses",
        line_number="24a"
    ),
    "internet": TaxCategory(
        code="25",
        name="Utilities",
        description="Phone and internet services",
        line_number="25"
    ),
    "electricity": TaxCategory(
        code="25",
        name="Utilities",
        description="Utilities",
        line_number="25"
    ),
    "legal": TaxCategory(
        code="17",
        name="Legal and Professional Services",
        description="Legal fees",
        line_number="17"
    ),
    "accounting": TaxCategory(
        code="17",
        name="Legal and Professional Services",
        description="Accounting and bookkeeping",
        line_number="17"
    ),
    "marketing": TaxCategory(
        code="8",
        name="Advertising",
        description="Advertising and marketing",
        line_number="8"
    ),
    "digital_marketing": TaxCategory(
        code="8",
        name="Advertising",
        description="Digital advertising",
        line_number="8"
    ),
    "insurance": TaxCategory(
        code="15",
        name="Insurance",
        description="Business insurance premiums",
        line_number="15"
    ),
    "property": TaxCategory(
        code="20b",
        name="Rent - Business Property",
        description="Rent or lease of business property",
        line_number="20b"
    ),
    "software": TaxCategory(
        code="27a",
        name="Other Expenses",
        description="Software and subscriptions",
        line_number="27a"
    ),
    "education": TaxCategory(
        code="27a",
        name="Other Expenses",
        description="Education and training",
        line_number="27a"
    ),
}

# CRA Mappings (Canada)
CRA_MAPPING = {
    "office_supplies": TaxCategory(
        code="8810",
        name="Office Expenses",
        description="Office supplies and stationery"
    ),
    "office_equipment": TaxCategory(
        code="8520",
        name="Capital Cost Allowance",
        description="Equipment depreciation"
    ),
    "meals": TaxCategory(
        code="8523",
        name="Meals and Entertainment",
        description="Business meals (50% deductible)"
    ),
    "fuel": TaxCategory(
        code="9281",
        name="Motor Vehicle Expenses",
        description="Fuel and vehicle expenses"
    ),
    "parking": TaxCategory(
        code="9281",
        name="Motor Vehicle Expenses",
        description="Parking"
    ),
    "public_transit": TaxCategory(
        code="9200",
        name="Travel",
        description="Travel expenses"
    ),
    "internet": TaxCategory(
        code="8960",
        name="Telephone and Utilities",
        description="Phone and internet"
    ),
    "electricity": TaxCategory(
        code="8960",
        name="Telephone and Utilities",
        description="Utilities"
    ),
    "legal": TaxCategory(
        code="8862",
        name="Legal and Accounting",
        description="Legal fees"
    ),
    "accounting": TaxCategory(
        code="8862",
        name="Legal and Accounting",
        description="Accounting fees"
    ),
    "marketing": TaxCategory(
        code="8520",
        name="Advertising",
        description="Advertising and promotion"
    ),
    "digital_marketing": TaxCategory(
        code="8520",
        name="Advertising",
        description="Digital advertising"
    ),
    "insurance": TaxCategory(
        code="9804",
        name="Insurance",
        description="Business insurance"
    ),
    "property": TaxCategory(
        code="8910",
        name="Rent",
        description="Property rent"
    ),
    "software": TaxCategory(
        code="8810",
        name="Office Expenses",
        description="Software subscriptions"
    ),
    "education": TaxCategory(
        code="9270",
        name="Training",
        description="Professional development"
    ),
}

# HMRC Mappings (UK)
HMRC_MAPPING = {
    "office_supplies": TaxCategory(
        code="office_costs",
        name="Office Costs",
        description="Stationery and office supplies"
    ),
    "office_equipment": TaxCategory(
        code="capital_allowances",
        name="Capital Allowances",
        description="Equipment and machinery"
    ),
    "meals": TaxCategory(
        code="travel_subsistence",
        name="Travel and Subsistence",
        description="Business meals"
    ),
    "fuel": TaxCategory(
        code="motor_expenses",
        name="Motor Expenses",
        description="Vehicle fuel"
    ),
    "parking": TaxCategory(
        code="motor_expenses",
        name="Motor Expenses",
        description="Parking fees"
    ),
    "public_transit": TaxCategory(
        code="travel_subsistence",
        name="Travel and Subsistence",
        description="Public transport"
    ),
    "internet": TaxCategory(
        code="phone_internet",
        name="Phone and Internet",
        description="Communication costs"
    ),
    "electricity": TaxCategory(
        code="utilities",
        name="Utilities",
        description="Electricity and utilities"
    ),
    "legal": TaxCategory(
        code="professional_fees",
        name="Professional Fees",
        description="Legal fees"
    ),
    "accounting": TaxCategory(
        code="professional_fees",
        name="Professional Fees",
        description="Accountancy fees"
    ),
    "marketing": TaxCategory(
        code="advertising",
        name="Advertising and Marketing",
        description="Marketing costs"
    ),
    "digital_marketing": TaxCategory(
        code="advertising",
        name="Advertising and Marketing",
        description="Online advertising"
    ),
    "insurance": TaxCategory(
        code="insurance",
        name="Insurance",
        description="Business insurance"
    ),
    "property": TaxCategory(
        code="premises_costs",
        name="Premises Costs",
        description="Rent and rates"
    ),
    "software": TaxCategory(
        code="software_subscriptions",
        name="Software and Subscriptions",
        description="Software costs"
    ),
    "education": TaxCategory(
        code="training",
        name="Training and Development",
        description="Professional training"
    ),
}


TAX_MAPPINGS = {
    TaxJurisdiction.IRS_SCHEDULE_C: IRS_SCHEDULE_C_MAPPING,
    TaxJurisdiction.CRA: CRA_MAPPING,
    TaxJurisdiction.HMRC: HMRC_MAPPING,
}


def get_tax_category(
    category_id: str,
    jurisdiction: TaxJurisdiction = TaxJurisdiction.IRS_SCHEDULE_C
) -> Optional[TaxCategory]:
    """Get tax category for a given category and jurisdiction"""
    mapping = TAX_MAPPINGS.get(jurisdiction, {})
    return mapping.get(category_id)


def get_all_tax_categories(jurisdiction: TaxJurisdiction) -> Dict[str, TaxCategory]:
    """Get all tax categories for a jurisdiction"""
    return TAX_MAPPINGS.get(jurisdiction, {})


def map_category_to_tax(
    category_id: str,
    jurisdiction: TaxJurisdiction = TaxJurisdiction.IRS_SCHEDULE_C
) -> Dict[str, str]:
    """Map a category to its tax information"""
    tax_cat = get_tax_category(category_id, jurisdiction)
    if tax_cat:
        return {
            "code": tax_cat.code,
            "name": tax_cat.name,
            "description": tax_cat.description,
            "line_number": tax_cat.line_number,
            "jurisdiction": jurisdiction.value
        }
    return {
        "code": "other",
        "name": "Other Expenses",
        "description": "Uncategorized expense",
        "jurisdiction": jurisdiction.value
    }
