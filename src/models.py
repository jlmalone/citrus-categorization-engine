"""Data models for the categorization engine."""

from datetime import datetime
from enum import Enum
from typing import Optional, List, Dict
from pydantic import BaseModel, Field


class Industry(str, Enum):
    """Supported industry templates."""
    RESTAURANT = "restaurant"
    RETAIL = "retail"
    SERVICES = "services"
    HEALTHCARE = "healthcare"
    TECHNOLOGY = "technology"
    GENERAL = "general"


class TaxJurisdiction(str, Enum):
    """Tax jurisdictions."""
    IRS_SCHEDULE_C = "irs_schedule_c"
    CRA = "cra"
    HMRC = "hmrc"


class Receipt(BaseModel):
    """Receipt model."""
    id: Optional[str] = None
    vendor: str
    amount: float
    date: datetime
    description: Optional[str] = None
    raw_text: Optional[str] = None
    category: Optional[str] = None
    confidence: Optional[float] = None
    tags: List[str] = Field(default_factory=list)
    tax_category: Optional[str] = None
    industry: Industry = Industry.GENERAL


class CategorizationRequest(BaseModel):
    """Request to categorize receipts."""
    receipts: List[Receipt]
    industry: Industry = Industry.GENERAL
    tax_jurisdiction: Optional[TaxJurisdiction] = None
    learn_from_corrections: bool = True


class CategorizationResponse(BaseModel):
    """Response with categorized receipts."""
    receipts: List[Receipt]
    model_accuracy: Optional[float] = None


class CategoryCorrection(BaseModel):
    """User correction for improving the model."""
    receipt_id: str
    old_category: str
    new_category: str
    timestamp: datetime = Field(default_factory=datetime.now)


class BulkRecategorizationRequest(BaseModel):
    """Request to recategorize multiple receipts."""
    old_category: str
    new_category: str
    receipt_ids: Optional[List[str]] = None  # If None, applies to all


class DuplicateCheck(BaseModel):
    """Duplicate detection result."""
    receipt: Receipt
    duplicates: List[Receipt]
    confidence: float


class VendorNormalization(BaseModel):
    """Vendor name normalization."""
    original: str
    normalized: str
    confidence: float
