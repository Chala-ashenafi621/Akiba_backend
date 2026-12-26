"""Django ORM practice queries for the Knowledge Base (kb_api) project.

Every query is wrapped in a well-documented function so it can be imported in
Django shell, tests, or scripts without executing destructive operations.

Example usage in Django shell:
    python manage.py shell
    >>> from documents import orm_practice
    >>> orm_practice.count_published_documents()
    >>> orm_practice.get_document_statistics()
"""

from __future__ import annotations

from django.db import transaction
from django.db.models import Avg, Count, F, Q, QuerySet

from documents.models import Category, Document


# ---------------------------------------------------------------------------
# Basic Queries (1 - 10)
# ---------------------------------------------------------------------------

def get_all_documents() -> QuerySet[Document]:
    """1. Retrieve all documents.

    Returns a QuerySet containing every Document ordered by Meta.ordering
    (newest created_at first).
    """
    return Document.objects.all()


def get_published_documents() -> QuerySet[Document]:
    """2. Retrieve only published documents.

    Returns a QuerySet filtered where is_published=True.
    """
    return Document.objects.filter(is_published=True)


def get_unpublished_documents() -> QuerySet[Document]:
    """3. Retrieve unpublished (draft) documents.

    Returns a QuerySet filtered where is_published=False.
    """
    return Document.objects.filter(is_published=False)


def get_documents_with_django_in_title() -> QuerySet[Document]:
    """4. Find documents containing the word 'Django' in their title.

    Uses icontains for case-insensitive substring matching.
    Returns a QuerySet of matching Document instances.
    """
    return Document.objects.filter(title__icontains='Django')


def get_latest_documents(limit: int = 10) -> QuerySet[Document]:
    """5. Retrieve the latest N documents (default: 10).

    Explicitly orders by newest created_at descending and slices the QuerySet.
    Returns a QuerySet limited to `limit` rows.
    """
    return Document.objects.order_by('-created_at')[:limit]


def get_documents_over_views(min_views: int = 100) -> QuerySet[Document]:
    """6. Find documents with more than `min_views` views (default: 100).

    Uses the __gt (greater than) field lookup.
    Returns a QuerySet of popular Document records.
    """
    return Document.objects.filter(views__gt=min_views)


def get_documents_by_category(category_name: str) -> QuerySet[Document]:
    """7. Retrieve documents belonging to a specific category name.

    Follows the ForeignKey relation to Category using category__name__iexact.
    Returns a QuerySet of Document records in that category.
    """
    return Document.objects.filter(category__name__iexact=category_name)


def get_zero_view_documents() -> QuerySet[Document]:
    """8. Find documents with zero views.

    Returns a QuerySet where views equals 0.
    """
    return Document.objects.filter(views=0)


def count_published_documents() -> int:
    """9. Count all published documents.

    Executes a SQL COUNT(*) query on the database rather than loading objects.
    Returns an integer count.
    """
    return Document.objects.filter(is_published=True).count()


def get_categories_with_more_than_documents(min_count: int = 5) -> QuerySet[Category]:
    """10. Retrieve categories containing more than `min_count` documents (default: 5).

    Annotates each Category with `document_count` via the related_name='documents'
    reverse relation, then filters with HAVING COUNT(...) > min_count.
    Returns a QuerySet of Category objects with a `.document_count` attribute.
    """
    return (
        Category.objects.annotate(document_count=Count('documents'))
        .filter(document_count__gt=min_count)
        .order_by('-document_count', 'name')
    )


# ---------------------------------------------------------------------------
# Advanced ORM Queries (11 - 14)
# ---------------------------------------------------------------------------

def search_documents_title_or_body(keyword: str) -> QuerySet[Document]:
    """11. Use Q objects to search document titles OR bodies.

    The | operator combines two Q expressions into a SQL OR clause, matching
    rows where either title or body contains `keyword` (case-insensitive).
    Returns a QuerySet of matching Document objects.
    """
    return Document.objects.filter(
        Q(title__icontains=keyword) | Q(body__icontains=keyword)
    )


def increment_document_views(document_id: int, amount: int = 1) -> int:
    """12. Use F objects to increment document views atomically in SQL.

    Generates:
        UPDATE documents_document SET views = views + <amount> WHERE id = <document_id>

    This avoids race conditions because PostgreSQL performs the addition
    directly without reading the row into Python memory first.
    Returns the number of rows updated (1 if found, 0 otherwise).
    """
    return Document.objects.filter(pk=document_id).update(views=F('views') + amount)


def get_document_statistics() -> dict[str, int | float | None]:
    """13. Use aggregate() to calculate total documents and average views.

    Returns a dictionary:
        {'total_documents': <int>, 'average_views': <float or None>}
    """
    return Document.objects.aggregate(
        total_documents=Count('id'),
        average_views=Avg('views'),
    )


def get_document_count_per_category() -> QuerySet[Category]:
    """14. Use annotate() to count documents in each category.

    Adds a `document_count` attribute to every Category row (including
    categories with 0 documents thanks to LEFT OUTER JOIN).
    Returns a QuerySet of Category objects sorted by count descending, then name.
    """
    return Category.objects.annotate(document_count=Count('documents')).order_by(
        '-document_count', 'name'
    )


# ---------------------------------------------------------------------------
# Safe Example Runner
# ---------------------------------------------------------------------------

def run_examples() -> dict[str, object]:
    """Execute and summarize all 14 ORM queries safely.

    The F() increment query runs inside a rolled-back atomic block so calling
    this helper does not mutate existing database statistics.
    """
    sample_category = Category.objects.order_by('name').first()
    category_name = sample_category.name if sample_category else 'Django Framework'
    sample_doc = Document.objects.order_by('id').first()

    with transaction.atomic():
        views_before = sample_doc.views if sample_doc else None
        updated_rows = (
            increment_document_views(sample_doc.id, amount=1) if sample_doc else 0
        )
        views_after = (
            Document.objects.filter(pk=sample_doc.id)
            .values_list('views', flat=True)
            .first()
            if sample_doc
            else None
        )
        transaction.set_rollback(True)

    return {
        '1_all_documents': get_all_documents().count(),
        '2_published_documents': get_published_documents().count(),
        '3_unpublished_documents': get_unpublished_documents().count(),
        '4_title_contains_django': get_documents_with_django_in_title().count(),
        '5_latest_10_titles': list(get_latest_documents(10).values_list('title', flat=True)),
        '6_views_gt_100': get_documents_over_views(100).count(),
        '7_category_filter_name': category_name,
        '7_category_filter_count': get_documents_by_category(category_name).count(),
        '8_zero_views': get_zero_view_documents().count(),
        '9_count_published': count_published_documents(),
        '10_categories_gt_5_docs': list(
            get_categories_with_more_than_documents(5).values_list('name', 'document_count')
        ),
        '11_q_title_or_body_postgres': search_documents_title_or_body('PostgreSQL').count(),
        '12_f_increment_demo': {
            'document_id': sample_doc.id if sample_doc else None,
            'rows_updated': updated_rows,
            'views_before': views_before,
            'views_after_rolled_back': views_after,
        },
        '13_aggregate_stats': get_document_statistics(),
        '14_annotate_per_category': list(
            get_document_count_per_category().values_list('name', 'document_count')
        ),
    }


if __name__ == '__main__':
    import os
    import django

    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    django.setup()

    for label, value in run_examples().items():
        print(f'{label}: {value}')
