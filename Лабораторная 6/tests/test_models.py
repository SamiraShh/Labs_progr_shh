"""Проверки создания отгрузки и работы справочников."""
# Проверяет создание отгрузки, правильность значений, ограничения объёма, пополнение и удаление справочников.
import json
import pytest

from models import DICTS, add_reference, make_shipment, remove_reference


def test_make_shipment_creates_valid_record(isolated_dicts):
    record = make_shipment(1, "2026-11-20", "АИ-92", 1200, "НПЗ Омск", "жд", "план")
    assert record == {
        "id": 1, "date": "2026-11-20", "product": "АИ-92",
        "volume": 1200.0, "destination": "НПЗ Омск",
        "transport": "жд", "status": "план",
    }


@pytest.mark.parametrize("volume", [0, -1, 100001])
def test_make_shipment_rejects_volume_outside_range(isolated_dicts, volume):
    with pytest.raises(ValueError):
        make_shipment(1, "2026-11-20", "АИ-92", volume, "НПЗ Омск", "жд", "план")


@pytest.mark.parametrize(
    "product,transport,status",
    [
        ("Неизвестный продукт", "жд", "план"),
        ("АИ-92", "самолёт", "план"),
        ("АИ-92", "жд", "неизвестный статус"),
    ],
)
def test_make_shipment_rejects_values_not_in_reference(isolated_dicts, product, transport, status):
    with pytest.raises(ValueError):
        make_shipment(1, "2026-11-20", product, 100, "НПЗ Омск", transport, status)


def test_add_reference_saves_new_value(isolated_dicts, tmp_path):
    assert add_reference("products", "Новый продукт") is True
    assert "Новый продукт" in DICTS["products"]
    saved = json.loads((tmp_path / "dicts_test.json").read_text(encoding="utf-8"))
    assert "Новый продукт" in saved["products"]


def test_add_reference_returns_false_for_duplicate(isolated_dicts):
    assert add_reference("products", "АИ-92") is False


def test_add_reference_rejects_empty_value(isolated_dicts):
    with pytest.raises(ValueError):
        add_reference("products", "   ")


def test_remove_reference_removes_existing_value(isolated_dicts, tmp_path):
    assert remove_reference("products", "Тестовый продукт") is True
    assert "Тестовый продукт" not in DICTS["products"]
    saved = json.loads((tmp_path / "dicts_test.json").read_text(encoding="utf-8"))
    assert "Тестовый продукт" not in saved["products"]
