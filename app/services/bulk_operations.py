"""Bulk operations for recategorization"""

import logging
from typing import List, Dict, Optional, Callable
from datetime import datetime

logger = logging.getLogger(__name__)


class BulkOperations:
    """
    Handle bulk recategorization and operations on multiple receipts
    """

    def __init__(self):
        self.operation_history: List[Dict] = []

    def bulk_recategorize(
        self,
        receipts: List[Dict],
        new_category_id: str,
        filters: Optional[Dict] = None,
        dry_run: bool = False
    ) -> Dict:
        """
        Recategorize multiple receipts

        Args:
            receipts: List of receipt dictionaries
            new_category_id: New category to assign
            filters: Optional filters (vendor, old_category_id, date_range, etc.)
            dry_run: If True, don't actually update, just report what would happen

        Returns:
            Dictionary with operation results
        """
        # Apply filters
        filtered_receipts = self._apply_filters(receipts, filters)

        if not filtered_receipts:
            return {
                'success': True,
                'matched_count': 0,
                'updated_count': 0,
                'receipts': [],
                'dry_run': dry_run
            }

        updated_receipts = []

        for receipt in filtered_receipts:
            old_category = receipt.get('category_id')

            if not dry_run:
                receipt['category_id'] = new_category_id
                receipt['updated_at'] = datetime.now()

            updated_receipts.append({
                'id': receipt.get('id'),
                'vendor': receipt.get('vendor'),
                'old_category': old_category,
                'new_category': new_category_id
            })

        # Record operation
        if not dry_run:
            self.operation_history.append({
                'type': 'bulk_recategorize',
                'timestamp': datetime.now(),
                'filters': filters,
                'new_category': new_category_id,
                'count': len(updated_receipts)
            })

        result = {
            'success': True,
            'matched_count': len(filtered_receipts),
            'updated_count': len(updated_receipts) if not dry_run else 0,
            'receipts': updated_receipts,
            'dry_run': dry_run
        }

        logger.info(
            f"Bulk recategorize {'(DRY RUN)' if dry_run else ''}: "
            f"{len(updated_receipts)} receipts -> {new_category_id}"
        )

        return result

    def bulk_apply_tags(
        self,
        receipts: List[Dict],
        tags: List[str],
        filters: Optional[Dict] = None,
        mode: str = 'add'  # 'add', 'replace', 'remove'
    ) -> Dict:
        """
        Apply tags to multiple receipts

        Args:
            receipts: List of receipt dictionaries
            tags: Tags to apply
            filters: Optional filters
            mode: 'add' (append tags), 'replace' (replace all tags), 'remove' (remove tags)

        Returns:
            Operation results
        """
        filtered_receipts = self._apply_filters(receipts, filters)
        updated_count = 0

        for receipt in filtered_receipts:
            if 'tags' not in receipt:
                receipt['tags'] = []

            if mode == 'add':
                # Add tags that don't already exist
                for tag in tags:
                    if tag not in receipt['tags']:
                        receipt['tags'].append(tag)
                        updated_count += 1
            elif mode == 'replace':
                receipt['tags'] = tags.copy()
                updated_count += 1
            elif mode == 'remove':
                original_len = len(receipt['tags'])
                receipt['tags'] = [t for t in receipt['tags'] if t not in tags]
                if len(receipt['tags']) < original_len:
                    updated_count += 1

        self.operation_history.append({
            'type': 'bulk_apply_tags',
            'timestamp': datetime.now(),
            'filters': filters,
            'tags': tags,
            'mode': mode,
            'count': updated_count
        })

        return {
            'success': True,
            'matched_count': len(filtered_receipts),
            'updated_count': updated_count,
            'tags': tags,
            'mode': mode
        }

    def bulk_update_vendor(
        self,
        receipts: List[Dict],
        old_vendor: str,
        new_vendor: str
    ) -> Dict:
        """
        Update vendor name for multiple receipts

        Args:
            receipts: List of receipt dictionaries
            old_vendor: Old vendor name to match
            new_vendor: New vendor name to set

        Returns:
            Operation results
        """
        updated_receipts = []

        for receipt in receipts:
            if receipt.get('vendor', '').lower().strip() == old_vendor.lower().strip():
                receipt['vendor'] = new_vendor
                receipt['updated_at'] = datetime.now()
                updated_receipts.append(receipt['id'])

        self.operation_history.append({
            'type': 'bulk_update_vendor',
            'timestamp': datetime.now(),
            'old_vendor': old_vendor,
            'new_vendor': new_vendor,
            'count': len(updated_receipts)
        })

        logger.info(f"Bulk vendor update: {len(updated_receipts)} receipts {old_vendor} -> {new_vendor}")

        return {
            'success': True,
            'updated_count': len(updated_receipts),
            'receipt_ids': updated_receipts
        }

    def _apply_filters(
        self,
        receipts: List[Dict],
        filters: Optional[Dict]
    ) -> List[Dict]:
        """
        Apply filters to receipt list

        Args:
            receipts: List of receipts
            filters: Filter criteria

        Returns:
            Filtered receipt list
        """
        if not filters:
            return receipts

        filtered = receipts

        # Filter by vendor
        if 'vendor' in filters:
            vendor_filter = filters['vendor'].lower().strip()
            filtered = [
                r for r in filtered
                if vendor_filter in r.get('vendor', '').lower()
            ]

        # Filter by category
        if 'old_category_id' in filters:
            filtered = [
                r for r in filtered
                if r.get('category_id') == filters['old_category_id']
            ]

        if 'category_id' in filters:
            filtered = [
                r for r in filtered
                if r.get('category_id') == filters['category_id']
            ]

        # Filter by date range
        if 'date_from' in filters:
            date_from = filters['date_from']
            filtered = [
                r for r in filtered
                if r.get('date') and r['date'] >= date_from
            ]

        if 'date_to' in filters:
            date_to = filters['date_to']
            filtered = [
                r for r in filtered
                if r.get('date') and r['date'] <= date_to
            ]

        # Filter by amount range
        if 'amount_min' in filters:
            filtered = [
                r for r in filtered
                if r.get('amount', 0) >= filters['amount_min']
            ]

        if 'amount_max' in filters:
            filtered = [
                r for r in filtered
                if r.get('amount', 0) <= filters['amount_max']
            ]

        # Filter by tags
        if 'has_tag' in filters:
            tag = filters['has_tag']
            filtered = [
                r for r in filtered
                if tag in r.get('tags', [])
            ]

        return filtered

    def get_operation_history(self, limit: int = 50) -> List[Dict]:
        """
        Get recent bulk operations

        Args:
            limit: Maximum number of operations to return

        Returns:
            List of operation records
        """
        return self.operation_history[-limit:]

    def get_statistics(self, receipts: List[Dict]) -> Dict:
        """
        Get statistics about receipts

        Args:
            receipts: List of receipts

        Returns:
            Statistics dictionary
        """
        from collections import Counter

        if not receipts:
            return {
                'total_count': 0,
                'total_amount': 0,
                'by_category': {},
                'by_vendor': {},
                'by_month': {}
            }

        total_amount = sum(r.get('amount', 0) for r in receipts)

        category_counts = Counter(r.get('category_id') for r in receipts)
        vendor_counts = Counter(r.get('vendor') for r in receipts)

        # Group by month
        month_counts = Counter()
        for receipt in receipts:
            if 'date' in receipt and receipt['date']:
                month_key = receipt['date'].strftime('%Y-%m')
                month_counts[month_key] += 1

        return {
            'total_count': len(receipts),
            'total_amount': total_amount,
            'average_amount': total_amount / len(receipts) if receipts else 0,
            'by_category': dict(category_counts),
            'by_vendor': dict(vendor_counts.most_common(10)),
            'by_month': dict(month_counts)
        }
