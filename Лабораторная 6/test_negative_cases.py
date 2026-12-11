"""Дополнительная автоматизированная демонстрация трёх отрицательных кейсов.

По методичке их нужно также показать вручную (см. ИНСТРУКЦИЯ_ПО_ЗАПУСКУ.md).
Этот файл — только вспомогательная самопроверка, не часть 11 основных тестов.
Запуск: python test_negative_cases.py
"""

import os
import tempfile

from models import DICTS, make_shipment
from storage import Registry
from search import by_product, by_status
from sorting import sort_by_keys
from report import summary


def case_a_empty_index():
    """(а) Пустое множество в индексе при живом значении справочника."""
    print("\n[КЕЙС А] Пустое множество в индексе")
    with tempfile.TemporaryDirectory() as tmp:
        reg = Registry(os.path.join(tmp, "shipments.json"))
        rec = make_shipment(1, "2026-11-20", "АИ-92", 1200,
                            "НПЗ Омск", "жд", "план")
        reg.add(rec)

        assert "АИ-92" in DICTS["products"]       # справочник жив
        assert reg.by_product["АИ-92"] == {1}    # до поломки индекс верен

        # Намеренно воспроизводим ошибку: ключ есть, но множество пустое.
        reg.by_product["АИ-92"] = set()
        found = by_product(reg, "АИ-92")
        broken_summary = summary(reg, found)

        print("Справочник содержит АИ-92:", "АИ-92" in DICTS["products"])
        print("Поиск по АИ-92:", found)
        print("Объём по найденным записям:",
              sum(broken_summary["volume_by_product"].values()), "т")
        assert found == set()
        assert sum(broken_summary["volume_by_product"].values()) == 0

        # Минимальное исправление: построить индексы заново из records.
        reg._rebuild_indexes()
        fixed = by_product(reg, "АИ-92")
        print("После reg._rebuild_indexes():", fixed)
        assert fixed == {1}
        print("ИТОГ: сломан индекс; записи и справочник были правильными.")


def case_b_remove_status_outside_menu():
    """(б) Удаление статуса напрямую из DICTS в обход меню и проверки ссылок."""
    print("\n[КЕЙС Б] Удаление статуса напрямую из DICTS")
    with tempfile.TemporaryDirectory() as tmp:
        reg = Registry(os.path.join(tmp, "shipments.json"))
        rec = make_shipment(1, "2026-11-20", "АИ-92", 1200,
                            "НПЗ Омск", "жд", "отменено")
        reg.add(rec)

        status = "отменено"
        assert 1 in by_status(reg, status)

        # Намеренно обходим Registry.remove_reference и меняем только справочник.
        DICTS["statuses"].discard(status)
        try:
            print("Старая запись всё ещё находится индексом:", by_status(reg, status))
            assert by_status(reg, status) == {1}

            # Старая запись остаётся в реестре и JSON, но новая уже не проходит проверку.
            try:
                make_shipment(2, "2026-11-21", "АИ-92", 500,
                              "НПЗ Омск", "жд", status)
            except ValueError as exc:
                print("Создание новой записи отклонено:", exc)
            else:
                raise AssertionError("Ожидался ValueError для нового значения статуса")

            reloaded = Registry(reg.path)
            assert reloaded.get(1) is not None
            assert 1 in reloaded.by_status[status]
            print("Старая запись после загрузки JSON сохранена:", reloaded.get(1) is not None)
            print("ИТОГ: сломан слой справочника; индекс и старая запись остались.")
        finally:
            # Восстанавливаем глобальный справочник, чтобы не портить другие тесты.
            DICTS["statuses"].add(status)


def case_c_unknown_sort_key():
    """(в) Неизвестный ключ сортировки: ValueError должен быть до sorted()."""
    print("\n[КЕЙС В] Неизвестный ключ сортировки")
    with tempfile.TemporaryDirectory() as tmp:
        reg = Registry(os.path.join(tmp, "shipments.json"))
        reg.add(make_shipment(1, "2026-11-20", "АИ-92", 1200,
                              "НПЗ Омск", "жд", "план"))
        before = dict(reg.records)
        try:
            sort_by_keys(reg, reg.all_ids(), "product ")
        except ValueError as exc:
            print("Получена ожидаемая ошибка:", exc)
        else:
            raise AssertionError("Ожидался ValueError для ключа 'product '")
        assert reg.records == before
        print("Реестр не изменился:", reg.records == before)
        print("ИТОГ: это корректный ранний отказ; исправлять данные не нужно.")


if __name__ == "__main__":
    cases = (
        ("кейс А — пустой индекс", case_a_empty_index),
        ("кейс Б — удаление статуса в обход меню", case_b_remove_status_outside_menu),
        ("кейс В — неизвестный ключ сортировки", case_c_unknown_sort_key),
    )
    passed = 0
    for name, run_case in cases:
        try:
            run_case()
            passed += 1
            print(f"ПРОЙДЕН: {name}")
        except Exception as exc:
            print(f"НЕ ПРОЙДЕН: {name} — {type(exc).__name__}: {exc}")
    print(f"\nОтрицательные кейсы: пройдено {passed} из {len(cases)}")
    if passed != len(cases):
        raise SystemExit(1)
