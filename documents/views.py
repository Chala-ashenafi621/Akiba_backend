"""Views for Task 7: N+1 query demonstration and optimization comparison."""

from __future__ import annotations

import time

from django.db import connection
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.template.loader import render_to_string
from django.test.utils import CaptureQueriesContext

from .models import Document

DEFAULT_LIMIT = 100
MAX_LIMIT = 1000


def _parse_limit(request: HttpRequest) -> int:
    """Safely parse the ?limit= query parameter within [1, MAX_LIMIT]."""
    raw_limit = request.GET.get('limit', str(DEFAULT_LIMIT))
    try:
        limit = int(raw_limit)
    except (TypeError, ValueError):
        return DEFAULT_LIMIT
    return max(1, min(limit, MAX_LIMIT))


def _get_unoptimized_queryset(limit: int):
    """Return documents without select_related or prefetch_related (causes N+1)."""
    return Document.objects.all().order_by('-created_at')[:limit]


def _get_optimized_queryset(limit: int):
    """Return documents with select_related (FKs) and prefetch_related (M2M)."""
    return (
        Document.objects.select_related('author', 'category')
        .prefetch_related('tags')
        .order_by('-created_at')[:limit]
    )


def documents_unoptimized(request: HttpRequest) -> HttpResponse:
    """Part A: Render documents WITHOUT query optimization (demonstrates N+1)."""
    limit = _parse_limit(request)
    documents = _get_unoptimized_queryset(limit)
    context = {
        'page_title': 'Documents — Unoptimized (N+1 Problem)',
        'mode': 'unoptimized',
        'mode_label': 'Unoptimized (triggers N+1 queries)',
        'limit': limit,
        'documents': documents,
    }
    return render(request, 'documents/document_list.html', context)


def documents_optimized(request: HttpRequest) -> HttpResponse:
    """Part B: Render the exact same documents WITH select_related & prefetch_related."""
    limit = _parse_limit(request)
    documents = _get_optimized_queryset(limit)
    context = {
        'page_title': 'Documents — Optimized',
        'mode': 'optimized',
        'mode_label': 'Optimized (select_related + prefetch_related)',
        'limit': limit,
        'documents': documents,
    }
    return render(request, 'documents/document_list.html', context)


def _measure_render(queryset, limit: int, mode: str, mode_label: str) -> dict[str, object]:
    """Render the shared document list template inside CaptureQueriesContext."""
    with CaptureQueriesContext(connection) as captured:
        start = time.perf_counter()
        render_to_string(
            'documents/document_list.html',
            {
                'page_title': mode_label,
                'mode': mode,
                'mode_label': mode_label,
                'limit': limit,
                'documents': queryset,
            },
        )
        elapsed_ms = (time.perf_counter() - start) * 1000

    return {
        'query_count': len(captured),
        'elapsed_ms': round(elapsed_ms, 2),
        'sample_queries': [q['sql'] for q in captured[:6]],
    }


def query_comparison(request: HttpRequest) -> HttpResponse:
    """Part C: Measure and compare SQL query counts live for both implementations."""
    limit = _parse_limit(request)

    unoptimized_stats = _measure_render(
        _get_unoptimized_queryset(limit),
        limit=limit,
        mode='unoptimized',
        mode_label='Unoptimized',
    )
    optimized_stats = _measure_render(
        _get_optimized_queryset(limit),
        limit=limit,
        mode='optimized',
        mode_label='Optimized',
    )

    unopt_count = unoptimized_stats['query_count']
    opt_count = optimized_stats['query_count']
    saved_queries = unopt_count - opt_count
    reduction_pct = (saved_queries / unopt_count * 100) if unopt_count > 0 else 0.0

    context = {
        'limit': limit,
        'total_documents': Document.objects.count(),
        'unoptimized': unoptimized_stats,
        'optimized': optimized_stats,
        'saved_queries': saved_queries,
        'reduction_pct': round(reduction_pct, 1),
    }
    return render(request, 'documents/comparison.html', context)
