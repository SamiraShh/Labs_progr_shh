"""Проверки операций реестра и его индексов."""
# Проверяет добавление и удаление записей, изменение индексов, редактирование, загрузку данных и удаление значений справочников.
import json
import pytest

from models import make_shipment


def test_add_updates_records_indexes_and_json(registry, tmp_path):
    record = make_shipment(1, "2026-11-20", "АИ-92", 1200, "НПЗ Омск", "жд", "план")
    registry.add(record)
    assert registry.get(1) == record
    assert registry.by_product["АИ-92"] == {1}
    saved = json.loads((tmp_path / "shipments_test.json").read_text(encoding="utf-8"))
    assert saved["1"]["product"] == "АИ-92"


def test_delete_removes_record_and_last_index_key(filled_registry):
    assert filled_registry.delete(2) is True
    assert filled_registry.get(2) is None
    assert "ДТ" not in filled_registry.by_product
    assert filled_registry.delete(999) is False


def test_edit_moves_record_between_indexes(filled_registry):
    assert filled_registry.edit(1, product="ДТ", status="в пути") is True
    assert 1 not in filled_registry.by_product["АИ-92"]
    assert 1 in filled_registry.by_product["ДТ"]
    assert 1 in filled_registry.by_status["в пути"]


def test_load_restores_records_and_indexes(filled_registry):
    loaded = type(filled_registry)(filled_registry.path)
    assert loaded.records == filled_registry.records
    assert loaded.by_product["АИ-92"] == {1, 3}


def test_next_id_returns_next_integer(filled_registry):
    assert filled_registry.next_id() == 4


def test_remove_reference_refuses_value_used_by_record(filled_registry):
    ok, reason = filled_registry.remove_reference("products", "АИ-92")
    assert ok is False
    assert "используется" in reason


def test_remove_reference_allows_unused_value(registry):
    ok, reason = registry.remove_reference("products", "Тестовый продукт")
    assert ok is True
    assert reason == ""


def test_remove_reference_rejects_unknown_dictionary(registry):
    with pytest.raises(KeyError):
        registry.remove_reference("unknown", "value")
