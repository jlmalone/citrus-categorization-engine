"""Industry-specific categorization templates"""

from typing import Dict, List
from dataclasses import dataclass


@dataclass
class IndustryTemplate:
    """Industry-specific categorization rules"""
    name: str
    description: str
    common_categories: List[str]  # Most used categories in this industry
    vendor_patterns: Dict[str, str]  # Vendor name patterns -> category mapping
    keyword_rules: Dict[str, str]  # Keyword -> category mapping


# Industry Templates
INDUSTRY_TEMPLATES = {
    "restaurant": IndustryTemplate(
        name="Restaurant & Food Service",
        description="Template for restaurants, cafes, and food service businesses",
        common_categories=[
            "groceries",
            "food",
            "office_supplies",
            "utilities",
            "marketing",
            "professional"
        ],
        vendor_patterns={
            r"sysco|us foods|food service": "groceries",
            r"restaurant depot|webstaurant": "office_equipment",
            r"square|toast|clover": "software",
            r"grubhub|uber eats|doordash": "marketing",
        },
        keyword_rules={
            "ingredients": "groceries",
            "produce": "groceries",
            "meat": "groceries",
            "beverages": "groceries",
            "packaging": "office_supplies",
            "napkins": "office_supplies",
            "takeout": "office_supplies",
        }
    ),

    "retail": IndustryTemplate(
        name="Retail Store",
        description="Template for retail businesses",
        common_categories=[
            "office",
            "marketing",
            "utilities",
            "property",
            "software",
            "professional"
        ],
        vendor_patterns={
            r"shopify|square|lightspeed": "software",
            r"fedex|ups|usps": "transportation",
            r"facebook|google|instagram": "digital_marketing",
        },
        keyword_rules={
            "inventory": "office",
            "packaging": "office_supplies",
            "shipping": "transportation",
            "pos": "software",
            "point of sale": "software",
        }
    ),

    "consulting": IndustryTemplate(
        name="Consulting & Professional Services",
        description="Template for consulting and professional service businesses",
        common_categories=[
            "office",
            "software",
            "meals",
            "transportation",
            "education",
            "professional"
        ],
        vendor_patterns={
            r"zoom|microsoft|google workspace": "software",
            r"linkedin|indeed": "marketing",
            r"aws|azure|gcp|heroku": "software",
        },
        keyword_rules={
            "conference": "education",
            "training": "education",
            "certification": "education",
            "client dinner": "meals",
            "client meeting": "meals",
        }
    ),

    "ecommerce": IndustryTemplate(
        name="E-commerce",
        description="Template for online businesses",
        common_categories=[
            "software",
            "digital_marketing",
            "office",
            "professional",
            "transportation"
        ],
        vendor_patterns={
            r"shopify|woocommerce|bigcommerce": "software",
            r"stripe|paypal|square": "software",
            r"mailchimp|klaviyo|sendgrid": "marketing",
            r"amazon|ebay|etsy": "marketing",
        },
        keyword_rules={
            "hosting": "software",
            "domain": "software",
            "ssl": "software",
            "email marketing": "digital_marketing",
            "advertising": "digital_marketing",
        }
    ),

    "construction": IndustryTemplate(
        name="Construction & Contracting",
        description="Template for construction and contracting businesses",
        common_categories=[
            "office_equipment",
            "fuel",
            "insurance",
            "professional",
            "utilities"
        ],
        vendor_patterns={
            r"home depot|lowes|menards": "office_equipment",
            r"grainger|fastenal": "office_equipment",
        },
        keyword_rules={
            "tools": "office_equipment",
            "materials": "office_equipment",
            "equipment rental": "office_equipment",
            "permits": "professional",
            "liability": "insurance",
        }
    ),

    "healthcare": IndustryTemplate(
        name="Healthcare Services",
        description="Template for healthcare and medical practices",
        common_categories=[
            "office",
            "software",
            "insurance",
            "professional",
            "education"
        ],
        vendor_patterns={
            r"medical supplies|medline": "office_supplies",
            r"epic|cerner|athena": "software",
        },
        keyword_rules={
            "medical supplies": "office_supplies",
            "ppe": "office_supplies",
            "malpractice": "insurance",
            "continuing education": "education",
            "cme": "education",
        }
    ),

    "real_estate": IndustryTemplate(
        name="Real Estate",
        description="Template for real estate businesses",
        common_categories=[
            "marketing",
            "property",
            "transportation",
            "professional",
            "software"
        ],
        vendor_patterns={
            r"zillow|realtor|mls": "software",
            r"signage|yard signs": "marketing",
        },
        keyword_rules={
            "listing": "marketing",
            "photography": "marketing",
            "staging": "marketing",
            "title": "professional",
            "escrow": "professional",
        }
    ),
}


def get_industry_template(industry: str) -> IndustryTemplate:
    """Get industry template by name"""
    return INDUSTRY_TEMPLATES.get(industry.lower())


def get_all_industries() -> List[str]:
    """Get list of all available industries"""
    return list(INDUSTRY_TEMPLATES.keys())


def get_category_for_industry(industry: str, vendor: str, description: str) -> str:
    """Get suggested category based on industry template"""
    template = get_industry_template(industry)
    if not template:
        return "uncategorized"

    # Check vendor patterns
    vendor_lower = vendor.lower()
    for pattern, category in template.vendor_patterns.items():
        if pattern.lower() in vendor_lower:
            return category

    # Check keyword rules
    description_lower = description.lower()
    for keyword, category in template.keyword_rules.items():
        if keyword.lower() in description_lower:
            return category

    # Return most common category for this industry
    if template.common_categories:
        return template.common_categories[0]

    return "uncategorized"
