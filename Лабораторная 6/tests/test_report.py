"""Проверки табличного представления и сводки."""

import json
from report import table, summary, export_summary


def test_summary_calculates_totals(filled_registry):
    result = summary(filled_registry, filled_registry.all_ids())
    assert result["volume_by_product"] == {"АИ-92": 3000.0, "ДТ": 5100.0}
    assert result["volume_by_status"] == {"план": 1200.0, "в пути": 5100.0, "доставлено": 1800.0}
    assert result["unique_destinations"] == 2
    assert result["shipments"] == 3


def test_table_contains_headers_and_record_data(filled_registry):
    result = table(filled_registry, [1])
    assert "Пункт назначения" in result
    assert "НПЗ Омск" in result
    assert "АИ-92" in result


def test_export_summary_writes_json(filled_registry, tmp_path):
    path = tmp_path / "summary_test.json"
    assert export_summary(filled_registry, filled_registry.all_ids(), str(path)) is True
    saved = json.loads(path.read_text(encoding="utf-8"))
    assert saved["shipments"] == 3
    assert saved["unique_destinations"] == 2


def test_export_summary_does_not_create_file_for_empty_ids(registry, tmp_path):
    path = tmp_path / "empty_summary.json"
    assert export_summary(registry, set(), str(path)) is False
    assert not path.exists()
