"""Pydantic schemas for API requests and responses"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


class ReceiptBase(BaseModel):
    """Base receipt schema"""
    vendor: str = Field(..., description="Vendor name")
    description: str = Field(..., description="Receipt description")
    amount: float = Field(..., description="Transaction amount")
    date: datetime = Field(..., description="Transaction date")
    industry: Optional[str] = Field(None, description="Business industry for context")


class ReceiptCreate(ReceiptBase):
    """Schema for creating a new receipt"""
    pass


class CategorizationResult(BaseModel):
    """Result of categorization"""
    category_id: str = Field(..., description="Assigned category ID")
    category_name: str = Field(..., description="Category name")
    confidence: float = Field(..., description="Confidence score (0-1)")
    tax_mapping: Optional[Dict[str, str]] = Field(None, description="Tax category mapping")
    suggested_tags: List[str] = Field(default_factory=list, description="Suggested tags")
    is_duplicate: bool = Field(False, description="Whether this is a duplicate")
    duplicate_of: Optional[str] = Field(None, description="ID of original if duplicate")


class Receipt(ReceiptBase):
    """Complete receipt with categorization"""
    id: str
    category_id: str
    category_name: str
    confidence: float
    tags: List[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CorrectionRequest(BaseModel):
    """User correction for categorization"""
    receipt_id: str = Field(..., description="Receipt ID")
    correct_category_id: str = Field(..., description="Correct category ID")
    reason: Optional[str] = Field(None, description="Reason for correction")


class BulkRecategorizeRequest(BaseModel):
    """Request to recategorize multiple receipts"""
    vendor: Optional[str] = Field(None, description="Recategorize all receipts from vendor")
    old_category_id: Optional[str] = Field(None, description="Old category to change from")
    new_category_id: str = Field(..., description="New category to assign")
    date_from: Optional[datetime] = Field(None, description="Start date filter")
    date_to: Optional[datetime] = Field(None, description="End date filter")


class ModelMetrics(BaseModel):
    """ML model performance metrics"""
    accuracy: float
    precision: float
    recall: float
    f1_score: float
    total_predictions: int
    corrections_count: int
    last_trained: Optional[datetime]
    model_type: str


class CategoryInfo(BaseModel):
    """Category information"""
    id: str
    name: str
    parent_id: Optional[str]
    keywords: List[str]
    description: str


class TaxJurisdictionEnum(str, Enum):
    """Tax jurisdictions"""
    IRS = "irs_schedule_c"
    CRA = "cra"
    HMRC = "hmrc"


class TagSuggestion(BaseModel):
    """Tag suggestion"""
    tag: str
    confidence: float
    reason: str


class DuplicateCheck(BaseModel):
    """Duplicate detection result"""
    is_duplicate: bool
    similarity_score: float
    duplicate_of: Optional[str] = None
    original_receipt: Optional[Receipt] = None


class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    model_loaded: bool
    model_type: str
