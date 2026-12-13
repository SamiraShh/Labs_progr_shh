"""Общие фикстуры pytest."""

import pytest
import models
from models import make_shipment
from storage import Registry


@pytest.fixture
def isolated_dicts(tmp_path, monkeypatch):
    """Подменяет справочники тестовыми значениями и отдельным JSON-файлом."""
    original = {name: set(values) for name, values in models.DICTS.items()}
    test_values = {
        "products": {"АИ-92", "ДТ", "Тестовый продукт"},
        "statuses": {"план", "в пути", "доставлено"},
        "transports": {"жд", "авто"},
    }

    models.DICTS.clear()
    models.DICTS.update({name: set(values) for name, values in test_values.items()})
    monkeypatch.setattr(models, "DICT_PATH", str(tmp_path / "dicts_test.json"))

    yield

    models.DICTS.clear()
    models.DICTS.update(original)


@pytest.fixture
def registry(tmp_path, isolated_dicts):
    """Пустой реестр во временном файле."""
    return Registry(str(tmp_path / "shipments_test.json"))


@pytest.fixture
def filled_registry(registry):
    """Реестр с тремя записями для поиска, сортировки и сводки."""
    records = [
        make_shipment(1, "2026-11-20", "АИ-92", 1200, "НПЗ Омск", "жд", "план"),
        make_shipment(2, "2026-11-21", "ДТ", 5100, "Войновка", "авто", "в пути"),
        make_shipment(3, "2026-11-22", "АИ-92", 1800, "НПЗ Омск", "жд", "доставлено"),
    ]
    for record in records:
        registry.add(record)
    return registry
