"""Проверки сортировки и бинарного поиска."""
# Проверяет сортировку, обратный порядок, тай-брейк по ID и бинарный поиск.
import pytest
from sorting import sort_ids, sort_by_keys, binary_search


def test_sort_ids_orders_records_by_date(filled_registry):
    assert sort_ids(filled_registry, {3, 1, 2}, "date") == [1, 2, 3]


def test_sort_ids_supports_reverse_order(filled_registry):
    assert sort_ids(filled_registry, {1, 2, 3}, "date", reverse=True) == [3, 2, 1]


def test_sort_ids_rejects_unknown_key(filled_registry):
    with pytest.raises(ValueError):
        sort_ids(filled_registry, {1, 2}, "product ")


def test_sort_by_keys_uses_id_as_tie_breaker(filled_registry):
    filled_registry.records[10] = dict(filled_registry.records[1], id=10)
    assert sort_by_keys(filled_registry, {10, 1}, "date") == [1, 10]


def test_binary_search_finds_exact_value(filled_registry):
    ids = sort_ids(filled_registry, filled_registry.all_ids(), "date")
    assert binary_search(filled_registry, ids, "date", "2026-11-21") == 2


def test_binary_search_returns_none_when_value_missing(filled_registry):
    ids = sort_ids(filled_registry, filled_registry.all_ids(), "date")
    assert binary_search(filled_registry, ids, "date", "2026-12-01") is None
