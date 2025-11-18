"""Category hierarchies and definitions"""

from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class Category:
    """Represents a single category"""
    id: str
    name: str
    parent_id: Optional[str] = None
    keywords: List[str] = None
    description: str = ""

    def __post_init__(self):
        if self.keywords is None:
            self.keywords = []


# Category Hierarchy
CATEGORY_HIERARCHY = {
    # Office & Administration
    "office": Category(
        id="office",
        name="Office & Administration",
        keywords=["office", "supplies", "stationery", "printer", "paper", "pens"]
    ),
    "office_supplies": Category(
        id="office_supplies",
        name="Office Supplies",
        parent_id="office",
        keywords=["stapler", "folders", "envelopes", "tape", "clips"]
    ),
    "office_equipment": Category(
        id="office_equipment",
        name="Office Equipment",
        parent_id="office",
        keywords=["computer", "laptop", "monitor", "keyboard", "mouse", "desk", "chair"]
    ),

    # Food & Dining
    "food": Category(
        id="food",
        name="Food & Dining",
        keywords=["restaurant", "food", "dining", "meal", "cafe", "coffee"]
    ),
    "meals": Category(
        id="meals",
        name="Business Meals",
        parent_id="food",
        keywords=["lunch", "dinner", "breakfast", "meeting"]
    ),
    "groceries": Category(
        id="groceries",
        name="Groceries",
        parent_id="food",
        keywords=["grocery", "supermarket", "market", "walmart", "costco"]
    ),

    # Transportation
    "transportation": Category(
        id="transportation",
        name="Transportation",
        keywords=["transport", "travel", "vehicle", "car", "gas", "fuel"]
    ),
    "fuel": Category(
        id="fuel",
        name="Fuel & Gas",
        parent_id="transportation",
        keywords=["gas", "fuel", "petrol", "shell", "chevron", "exxon", "bp"]
    ),
    "parking": Category(
        id="parking",
        name="Parking",
        parent_id="transportation",
        keywords=["parking", "park", "garage"]
    ),
    "public_transit": Category(
        id="public_transit",
        name="Public Transit",
        parent_id="transportation",
        keywords=["train", "bus", "subway", "metro", "uber", "lyft", "taxi"]
    ),

    # Utilities
    "utilities": Category(
        id="utilities",
        name="Utilities",
        keywords=["utility", "electric", "water", "gas", "internet", "phone"]
    ),
    "internet": Category(
        id="internet",
        name="Internet & Phone",
        parent_id="utilities",
        keywords=["internet", "broadband", "wifi", "phone", "mobile", "cell"]
    ),
    "electricity": Category(
        id="electricity",
        name="Electricity",
        parent_id="utilities",
        keywords=["electric", "power", "electricity"]
    ),

    # Professional Services
    "professional": Category(
        id="professional",
        name="Professional Services",
        keywords=["consulting", "legal", "accounting", "professional", "service"]
    ),
    "legal": Category(
        id="legal",
        name="Legal Fees",
        parent_id="professional",
        keywords=["legal", "lawyer", "attorney", "law"]
    ),
    "accounting": Category(
        id="accounting",
        name="Accounting & Bookkeeping",
        parent_id="professional",
        keywords=["accounting", "bookkeeping", "cpa", "accountant", "tax preparation"]
    ),

    # Marketing & Advertising
    "marketing": Category(
        id="marketing",
        name="Marketing & Advertising",
        keywords=["marketing", "advertising", "promotion", "ads", "campaign"]
    ),
    "digital_marketing": Category(
        id="digital_marketing",
        name="Digital Marketing",
        parent_id="marketing",
        keywords=["google ads", "facebook ads", "social media", "seo", "sem"]
    ),

    # Insurance
    "insurance": Category(
        id="insurance",
        name="Insurance",
        keywords=["insurance", "policy", "premium", "coverage"]
    ),

    # Rent & Property
    "property": Category(
        id="property",
        name="Rent & Property",
        keywords=["rent", "lease", "property", "building", "space"]
    ),

    # Software & Subscriptions
    "software": Category(
        id="software",
        name="Software & Subscriptions",
        keywords=["software", "subscription", "saas", "cloud", "license"]
    ),

    # Entertainment & Client Relations
    "entertainment": Category(
        id="entertainment",
        name="Entertainment & Client Relations",
        keywords=["entertainment", "client", "event", "conference", "tickets"]
    ),

    # Education & Training
    "education": Category(
        id="education",
        name="Education & Training",
        keywords=["education", "training", "course", "seminar", "workshop", "certification"]
    ),

    # Uncategorized
    "uncategorized": Category(
        id="uncategorized",
        name="Uncategorized",
        keywords=[]
    ),
}


def get_category(category_id: str) -> Optional[Category]:
    """Get a category by ID"""
    return CATEGORY_HIERARCHY.get(category_id)


def get_parent_category(category_id: str) -> Optional[Category]:
    """Get the parent category of a given category"""
    category = get_category(category_id)
    if category and category.parent_id:
        return get_category(category.parent_id)
    return None


def get_all_categories() -> List[Category]:
    """Get all categories"""
    return list(CATEGORY_HIERARCHY.values())


def get_top_level_categories() -> List[Category]:
    """Get only top-level categories (no parent)"""
    return [cat for cat in CATEGORY_HIERARCHY.values() if cat.parent_id is None]


def get_subcategories(parent_id: str) -> List[Category]:
    """Get all subcategories of a parent category"""
    return [cat for cat in CATEGORY_HIERARCHY.values() if cat.parent_id == parent_id]
