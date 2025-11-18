"""FastAPI routes for categorization engine"""

import logging
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, Query

from app.models.schemas import (
    ReceiptCreate,
    CategorizationResult,
    CorrectionRequest,
    BulkRecategorizeRequest,
    ModelMetrics,
    CategoryInfo,
    TaxJurisdictionEnum,
    TagSuggestion,
    HealthResponse
)
from app.core.categorizer import SmartCategorizer
from app.core.learning import ActiveLearner
from app.core.duplicate_detector import DuplicateDetector
from app.services.vendor_normalizer import create_default_normalizer
from app.services.tag_suggester import TagSuggester
from app.services.bulk_operations import BulkOperations
from app.data.categories import get_all_categories, get_category
from app.data.industry_templates import get_all_industries
from app.data.tax_mapping import TaxJurisdiction, map_category_to_tax
from app.core.config import settings

logger = logging.getLogger(__name__)

router = APIRouter()

# Initialize services (in production, these would be dependency-injected)
categorizer = SmartCategorizer()
learner = ActiveLearner()
duplicate_detector = DuplicateDetector(
    similarity_threshold=settings.duplicate_similarity_threshold
)
vendor_normalizer = create_default_normalizer()
tag_suggester = TagSuggester()
bulk_ops = BulkOperations()

# Try to load existing model
try:
    categorizer.load_model()
except:
    logger.info("No pre-trained model found. Will need training.")


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        version=settings.app_version,
        model_loaded=categorizer.ml_model.is_trained,
        model_type=categorizer.model_type
    )


@router.post("/categorize", response_model=CategorizationResult)
async def categorize_receipt(receipt: ReceiptCreate):
    """
    Categorize a receipt using ML and rules

    Args:
        receipt: Receipt information

    Returns:
        Categorization result with category, confidence, and tax mapping
    """
    try:
        # Normalize vendor name
        normalized_vendor = vendor_normalizer.normalize(receipt.vendor)

        # Check for duplicates
        is_duplicate, duplicate_id, similarity = duplicate_detector.check_duplicate(
            normalized_vendor,
            receipt.description,
            receipt.amount,
            receipt.date
        )

        # Determine tax jurisdiction
        tax_jurisdiction = TaxJurisdiction.IRS_SCHEDULE_C  # Default

        # Categorize
        result = categorizer.categorize(
            vendor=normalized_vendor,
            description=receipt.description,
            amount=receipt.amount,
            date=receipt.date,
            industry=receipt.industry,
            tax_jurisdiction=tax_jurisdiction
        )

        # Get tag suggestions
        tags = tag_suggester.suggest_tags(
            vendor=normalized_vendor,
            description=receipt.description,
            category_id=result['category_id'],
            amount=receipt.amount,
            date=receipt.date
        )

        # Check if we should override based on learning
        if settings.learning_enabled:
            override_category = learner.should_override_prediction(
                normalized_vendor,
                result['category_id']
            )
            if override_category:
                result['category_id'] = override_category
                category = get_category(override_category)
                result['category_name'] = category.name if category else override_category
                result['confidence'] = 0.85
                result['method'] = 'learned'
                result['tax_mapping'] = map_category_to_tax(override_category, tax_jurisdiction)

        return CategorizationResult(
            category_id=result['category_id'],
            category_name=result['category_name'],
            confidence=result['confidence'],
            tax_mapping=result.get('tax_mapping'),
            suggested_tags=[tag['tag'] for tag in tags[:3]],
            is_duplicate=is_duplicate,
            duplicate_of=duplicate_id
        )

    except Exception as e:
        logger.error(f"Error categorizing receipt: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/correct")
async def submit_correction(correction: CorrectionRequest):
    """
    Submit a correction to improve categorization

    Args:
        correction: Correction information

    Returns:
        Success message
    """
    try:
        # Record the correction in both systems
        learner.add_correction(
            vendor="",  # Would need to fetch from receipt_id
            description="",
            wrong_category="",  # Would need to fetch from receipt_id
            correct_category=correction.correct_category_id,
            receipt_id=correction.receipt_id,
            reason=correction.reason
        )

        categorizer.record_correction(
            receipt_id=correction.receipt_id,
            vendor="",  # Would need to fetch
            description="",
            predicted_category="",
            correct_category=correction.correct_category_id,
            reason=correction.reason
        )

        # Check if we should suggest retraining
        suggestions = learner.get_suggestions_for_retraining(
            min_corrections=settings.ml_retrain_threshold
        )

        return {
            "success": True,
            "message": "Correction recorded",
            "should_retrain": suggestions['should_retrain'],
            "corrections_count": suggestions['correction_count']
        }

    except Exception as e:
        logger.error(f"Error recording correction: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/train")
async def train_model(training_data: List[dict]):
    """
    Train the ML model with provided data

    Args:
        training_data: List of training samples with vendor, description, category_id

    Returns:
        Training metrics
    """
    try:
        if len(training_data) < settings.min_samples_per_category:
            raise HTTPException(
                status_code=400,
                detail=f"Need at least {settings.min_samples_per_category} training samples"
            )

        metrics = categorizer.train_model(training_data)

        return {
            "success": True,
            "metrics": metrics,
            "message": "Model trained successfully"
        }

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"Error training model: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/metrics", response_model=ModelMetrics)
async def get_model_metrics():
    """Get current model performance metrics"""
    try:
        metrics = categorizer.get_metrics()

        return ModelMetrics(
            accuracy=0.0,  # Would need test set to calculate
            precision=0.0,
            recall=0.0,
            f1_score=0.0,
            total_predictions=0,
            corrections_count=len(categorizer.get_corrections()),
            last_trained=metrics.get('last_trained'),
            model_type=metrics.get('model_type', 'unknown')
        )

    except Exception as e:
        logger.error(f"Error getting metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/categories", response_model=List[CategoryInfo])
async def list_categories(
    parent_id: Optional[str] = Query(None, description="Filter by parent category")
):
    """List all available categories"""
    try:
        from app.data.categories import get_subcategories, get_top_level_categories

        if parent_id:
            categories = get_subcategories(parent_id)
        else:
            categories = get_all_categories()

        return [
            CategoryInfo(
                id=cat.id,
                name=cat.name,
                parent_id=cat.parent_id,
                keywords=cat.keywords,
                description=cat.description
            )
            for cat in categories
        ]

    except Exception as e:
        logger.error(f"Error listing categories: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/industries")
async def list_industries():
    """List all available industry templates"""
    return {
        "industries": get_all_industries()
    }


@router.get("/tax-categories/{category_id}")
async def get_tax_category(
    category_id: str,
    jurisdiction: TaxJurisdictionEnum = TaxJurisdictionEnum.IRS
):
    """Get tax mapping for a category"""
    try:
        tax_jurisdiction = TaxJurisdiction(jurisdiction.value)
        tax_info = map_category_to_tax(category_id, tax_jurisdiction)

        return tax_info

    except Exception as e:
        logger.error(f"Error getting tax category: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/bulk/recategorize")
async def bulk_recategorize(request: BulkRecategorizeRequest):
    """
    Bulk recategorize receipts

    Args:
        request: Bulk recategorization request

    Returns:
        Results of the operation
    """
    try:
        # This is a simplified version - in production would query from database
        receipts = []  # Would fetch from DB based on filters

        filters = {}
        if request.vendor:
            filters['vendor'] = request.vendor
        if request.old_category_id:
            filters['old_category_id'] = request.old_category_id
        if request.date_from:
            filters['date_from'] = request.date_from
        if request.date_to:
            filters['date_to'] = request.date_to

        result = bulk_ops.bulk_recategorize(
            receipts=receipts,
            new_category_id=request.new_category_id,
            filters=filters
        )

        return result

    except Exception as e:
        logger.error(f"Error in bulk recategorize: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/tags/suggest")
async def suggest_tags(
    vendor: str,
    description: str,
    category_id: str,
    amount: float,
    date: datetime
):
    """Get tag suggestions for a receipt"""
    try:
        suggestions = tag_suggester.suggest_tags(
            vendor=vendor,
            description=description,
            category_id=category_id,
            amount=amount,
            date=date
        )

        return {
            "suggestions": suggestions
        }

    except Exception as e:
        logger.error(f"Error suggesting tags: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/vendor/normalize")
async def normalize_vendor(vendor: str):
    """Normalize a vendor name"""
    try:
        normalized = vendor_normalizer.normalize(vendor)

        return {
            "original": vendor,
            "normalized": normalized
        }

    except Exception as e:
        logger.error(f"Error normalizing vendor: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stats/corrections")
async def get_correction_stats():
    """Get statistics about corrections"""
    try:
        stats = learner.get_correction_stats()
        retraining_suggestions = learner.get_suggestions_for_retraining()

        return {
            "stats": stats,
            "retraining": retraining_suggestions
        }

    except Exception as e:
        logger.error(f"Error getting correction stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))
