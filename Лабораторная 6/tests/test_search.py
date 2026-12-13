"""Проверки одиночного и составного поиска."""
# Проверяет поиск по продукту, статусу, пункту назначения, датам, объёму и нескольким критериям.
from search import (
    by_destination, by_destination_exact, by_product, by_status,
    by_date_range, by_volume_range, multi,
)


def test_search_by_product_returns_matching_ids(filled_registry):
    assert by_product(filled_registry, "АИ-92") == {1, 3}


def test_search_by_status_returns_matching_ids(filled_registry):
    assert by_status(filled_registry, "в пути") == {2}


def test_search_by_destination_substring(filled_registry):
    assert by_destination(filled_registry, "Омск") == {1, 3}
    assert by_destination(filled_registry, "   ") == set()


def test_search_by_destination_exact(filled_registry):
    assert by_destination_exact(filled_registry, "НПЗ Омск") == {1, 3}
    assert by_destination_exact(filled_registry, "Омск") == set()


def test_search_by_date_range(filled_registry):
    assert by_date_range(filled_registry, "2026-11-21", "2026-11-22") == {2, 3}


def test_search_by_volume_range(filled_registry):
    assert by_volume_range(filled_registry, 1000, 2000) == {1, 3}


def test_multi_intersects_all_selected_criteria(filled_registry):
    assert multi(filled_registry, product="АИ-92", destination="Омск",
                 volume_lo=1500) == {3}


def test_multi_without_criteria_returns_empty_set(filled_registry):
    assert multi(filled_registry) == set()
