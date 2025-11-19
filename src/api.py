"""FastAPI application for the categorization engine."""

from fastapi import FastAPI, HTTPException
from typing import List, Optional
import uuid

from .models import (
    Receipt,
    CategorizationRequest,
    CategorizationResponse,
    CategoryCorrection,
    BulkRecategorizationRequest,
    DuplicateCheck,
    VendorNormalization,
    Industry,
    TaxJurisdiction
)
from .categorizer import CategorizationEngine
from .tax_mapping import TaxMapper
from .duplicate_detector import DuplicateDetector
from .vendor_normalizer import VendorNormalizer
from .tag_suggester import TagSuggester

app = FastAPI(
    title="Citrus Categorization Engine",
    description="ML-powered receipt categorization system",
    version="0.1.0"
)

# Storage (in production, use a database)
receipts_db: dict[str, Receipt] = {}
engines: dict[Industry, CategorizationEngine] = {}


def get_engine(industry: Industry) -> CategorizationEngine:
    """Get or create categorization engine for industry."""
    if industry not in engines:
        engines[industry] = CategorizationEngine(industry=industry)
    return engines[industry]


@app.get("/")
def read_root():
    """Health check endpoint."""
    return {
        "service": "Citrus Categorization Engine",
        "status": "operational",
        "version": "0.1.0"
    }


@app.post("/categorize", response_model=CategorizationResponse)
def categorize_receipts(request: CategorizationRequest):
    """Categorize receipts using ML."""
    engine = get_engine(request.industry)

    # Assign IDs if not present
    for receipt in request.receipts:
        if not receipt.id:
            receipt.id = str(uuid.uuid4())

    # Categorize
    categorized = engine.categorize_batch(request.receipts)

    # Apply tax mapping if requested
    if request.tax_jurisdiction:
        tax_mapper = TaxMapper(request.tax_jurisdiction)
        for receipt in categorized:
            if receipt.category:
                receipt.tax_category = tax_mapper.get_tax_category(receipt.category)

    # Store in database
    for receipt in categorized:
        receipts_db[receipt.id] = receipt

    return CategorizationResponse(
        receipts=categorized,
        model_accuracy=engine.accuracy
    )


@app.post("/correct")
def correct_category(correction: CategoryCorrection):
    """Submit a category correction to improve the model."""
    if correction.receipt_id not in receipts_db:
        raise HTTPException(status_code=404, detail="Receipt not found")

    receipt = receipts_db[correction.receipt_id]

    # Update receipt category
    old_category = receipt.category
    receipt.category = correction.new_category

    # Learn from correction
    engine = get_engine(receipt.industry)
    engine.learn_from_correction(correction)

    return {
        "status": "success",
        "receipt_id": correction.receipt_id,
        "old_category": old_category,
        "new_category": correction.new_category,
        "message": "Correction recorded and model will improve"
    }


@app.post("/bulk-recategorize")
def bulk_recategorize(request: BulkRecategorizationRequest):
    """Recategorize multiple receipts at once."""
    updated_count = 0

    for receipt_id, receipt in receipts_db.items():
        # If specific IDs provided, only update those
        if request.receipt_ids and receipt_id not in request.receipt_ids:
            continue

        # Update category
        if receipt.category == request.old_category:
            receipt.category = request.new_category
            updated_count += 1

    return {
        "status": "success",
        "updated_count": updated_count,
        "old_category": request.old_category,
        "new_category": request.new_category
    }


@app.post("/detect-duplicates", response_model=List[DuplicateCheck])
def detect_duplicates(receipts: List[Receipt]):
    """Detect duplicate receipts."""
    detector = DuplicateDetector()
    duplicates = detector.detect_duplicates_in_batch(receipts)
    return duplicates


@app.post("/normalize-vendors", response_model=List[VendorNormalization])
def normalize_vendors(vendors: List[str]):
    """Normalize vendor names."""
    normalizer = VendorNormalizer()
    return normalizer.normalize_batch(vendors)


@app.post("/suggest-tags")
def suggest_tags(receipts: List[Receipt]):
    """Suggest tags for receipts."""
    suggester = TagSuggester()
    tags = suggester.suggest_tags_batch(receipts)

    return {
        "receipts": [
            {"receipt_id": r.id, "suggested_tags": t}
            for r, t in zip(receipts, tags)
        ]
    }


@app.get("/categories/{industry}")
def get_categories(industry: Industry):
    """Get available categories for an industry."""
    engine = get_engine(industry)
    return {"industry": industry, "categories": engine.categories}


@app.get("/tax-categories/{jurisdiction}")
def get_tax_categories(jurisdiction: TaxJurisdiction):
    """Get tax categories for a jurisdiction."""
    mapper = TaxMapper(jurisdiction)
    return {
        "jurisdiction": jurisdiction,
        "categories": mapper.get_all_tax_categories()
    }


@app.post("/train")
def train_model(receipts: List[Receipt], industry: Industry = Industry.GENERAL):
    """Train the ML model with labeled receipts."""
    if len(receipts) < 10:
        raise HTTPException(
            status_code=400,
            detail="Need at least 10 labeled receipts to train"
        )

    engine = get_engine(industry)

    try:
        accuracy = engine.train(receipts)
        return {
            "status": "success",
            "industry": industry,
            "accuracy": accuracy,
            "message": f"Model trained with {len(receipts)} receipts"
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.get("/model-info/{industry}")
def get_model_info(industry: Industry):
    """Get information about the model."""
    engine = get_engine(industry)
    return {
        "industry": industry,
        "is_trained": engine.is_trained,
        "accuracy": engine.accuracy,
        "model_type": engine.model_type,
        "correction_count": len(engine.correction_history)
    }
