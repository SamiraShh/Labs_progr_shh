"""Тесты по Листингу 7 из методички. Запуск: python test_dispatch.py.

Запуск: python test_dispatch.py
Отчёт: построчно "ok <имя>" / "FAIL <имя> — <причина>", в конце счёт.
Два замечания по окружению (не баг, а честное описание)

- прогон создаёт/меняет dicts.json в каталоге проекта: тест 4 пополняет
справочник products значением «Керосин ТС-1». Это штатная работа команды 7;
убрать значение руками — отдельное задание 5.2 № 1, в базовую схему не входит.
- порядок тестов важен: сводка (тест 10) и персистентность (тест 11) идут
ДО удаления записи (тест 7), потому что удаление меняет реестр, а сводку
надо снять по полному демо-набору (5 записей, 4 уникальных пункта).
"""


import os
from models import make_shipment, add_reference, PRODUCTS
from storage import Registry
from search import multi, by_product, by_status
from sorting import sort_ids, sort_by_keys
from report import summary

TEST_JSON = "shipments_test.json"

# Подготовка: создаём отдельный чистый реестр и заполняем его пятью демо-записями.
if os.path.exists(TEST_JSON):
    os.remove(TEST_JSON)
reg = Registry(TEST_JSON)
_demo = [
    ("2026-10-05", "АИ-92", 2400, "НПЗ Омск", "жд", "доставлено"),
    ("2026-11-02", "ДТ", 5100, "Станция Войновка", "жд", "в пути"),
    ("2026-11-18", "АИ-95", 1800, "НПЗ Омск", "авто", "погрузка"),
    ("2026-11-20", "мазут М-100", 7300, "Порт Приморск", "вода", "план"),
    ("2026-11-25", "СУГ", 900, "ГНС Челябинск", "авто", "план"),
]
for date, product, volume, dest, transport, status in _demo:
    reg.add(make_shipment(reg.next_id(), date, product, volume, dest, transport, status))

results = []  # Здесь хранятся имя теста, результат и причина возможного провала.


def raises(exc, fn):
    """Проверяет, что вызов fn() завершается ожидаемым исключением."""
    try:
        fn()
    except exc:
        return
    except Exception as other:
        raise AssertionError(
            f"ожидался {exc.__name__}, получен {type(other).__name__}: {other}"
        ) from other
    raise AssertionError(f"{exc.__name__} не возник")


def check(name, fn):
    """Запускает один тест и записывает успех или ошибку в общий список."""
    try:
        fn()
        results.append((name, True, ""))
    except Exception as exc:
        results.append((name, False, f"{type(exc).__name__}: {exc}"))


# ТЕСТ 1 (Листинг 7): проверяем multi без критериев — результатом должно быть пустое множество.
def t01_multi_empty():
    ids = multi(reg)
    assert ids == set()
    assert isinstance(ids, set)


# ТЕСТ 2: проверяем, что один заданный критерий не обнуляется пересечением с пустым критерием.
def t02_multi_one_criterion():
    ids = multi(reg, status="в пути")
    assert ids == by_status(reg, "в пути") == {2}
    # Не заданные даты не должны влиять на результат поиска.
    assert multi(reg, status="в пути", date_from=None, date_to=None) == ids


# ТЕСТ 3: by_product возвращает копию множества, а не сам внутренний индекс.
def t03_copy_not_link():
    ids = by_product(reg, "АИ-92")
    ids.add(999)
    assert 999 not in reg.by_product["АИ-92"]
    assert reg.by_product["АИ-92"] == {1}


# ТЕСТ 4 (Листинг 7): повторное добавление того же значения возвращает False, а не добавляет дубль.
def t04_add_reference_twice():
    assert add_reference("products", "Керосин ТС-1") is True
    assert "Керосин ТС-1" in PRODUCTS
    assert add_reference("products", "Керосин ТС-1") is False


# ТЕСТ 5 (Листинг 7): после пополнения справочника новая отгрузка с новым продуктом создаётся без перезапуска.
def t05_shipment_after_refill():
    rec = make_shipment(reg.next_id(), "2026-11-30", "Керосин ТС-1", 1200,
                        "НПЗ Омск", "жд", "план")
    assert rec["product"] == "Керосин ТС-1"
    raises(ValueError, lambda: make_shipment(reg.next_id(), "2026-11-30",
        "бензин Б-70", 100, "Омск", "жд", "план"))


# ТЕСТ 6 (Листинг 7): проверяем границы объёма — 0 и 100001 запрещены, 100000 разрешён.
def t06_volume_bounds():
    raises(ValueError, lambda: make_shipment(reg.next_id(), "2026-11-30", "АИ-92", 0,
        "Омск", "жд", "план"))
    raises(ValueError, lambda: make_shipment(reg.next_id(), "2026-11-30", "АИ-92",
        100001, "Омск", "жд", "план"))
    rec = make_shipment(reg.next_id(), "2026-11-30", "АИ-92", 100000,
                        "Омск", "жд", "план")
    assert rec["volume"] == 100000


# ТЕСТ 7 (Листинг 7): после удаления последней записи её ID и пустой ключ исчезают из индексов.
def t07_delete_removes_index_key():
    assert reg.by_destination["Порт Приморск"] == {4}
    assert reg.delete(4) is True
    assert "Порт Приморск" not in reg.by_destination
    assert 4 not in reg.by_status["план"]
    assert reg.get(4) is None
    assert reg.delete(999) is False


# ТЕСТ 8 (Листинг 7): при равном первом ключе сортировка использует второй ключ.
def t08_sort_two_keys_ties():
    # У записей 3 и 5 одинаковый транспорт «авто», поэтому порядок задаёт дата.
    assert sort_by_keys(reg, {3, 5}, "transport", "date") == [3, 5]
    assert sort_by_keys(reg, set(), "status", "date") == []
    assert sort_ids(reg, set()) == []


# ТЕСТ 9 (Листинг 7): неверный ключ, включая пробел в конце, должен дать ValueError до сортировки.
def t09_bad_key_before_sort():
    snapshot = dict(reg.records)
    raises(ValueError, lambda: sort_by_keys(reg, reg.all_ids(), "product "))
    raises(ValueError, lambda: sort_ids(reg, reg.all_ids(), "date "))
    assert reg.records == snapshot


# ТЕСТ 10 (Листинг 7): сводка должна давать одинаковую общую сумму по продуктам и статусам.
def t10_summary_equal_groups():
    ids = reg.all_ids()
    result = summary(reg, ids)
    assert result["shipments"] == len(ids) == 5
    assert abs(sum(result["volume_by_product"].values()) -
               sum(result["volume_by_status"].values())) < 1e-9
    assert result["unique_destinations"] == 4


# ТЕСТ 11 (Листинг 7): после сохранения повторная загрузка восстанавливает записи и индексы.
def t11_save_load_roundtrip():
    reg.save()
    reg2 = Registry(TEST_JSON)
    assert reg2.records == reg.records
    assert reg2.by_product == reg.by_product
    assert reg2.by_status == reg.by_status


# Порядок соответствует методичке: сначала проверяем сводку и загрузку на всех 5 записях,
# затем удаляем запись и проверяем сортировку/ошибку ключа.
tests = [
    ("01 multi без критериев", t01_multi_empty),
    ("02 один критерий и пустые дополнительные критерии", t02_multi_one_criterion),
    ("03 копия множества индекса", t03_copy_not_link),
    ("04 повторный add_reference", t04_add_reference_twice),
    ("05 make_shipment после пополнения справочника", t05_shipment_after_refill),
    ("06 границы объёма", t06_volume_bounds),
    ("07 удаление последнего ID из индекса", t07_delete_removes_index_key),
    ("08 сортировка по двум ключам", t08_sort_two_keys_ties),
    ("09 неправильный ключ до сортировки", t09_bad_key_before_sort),
    ("10 равенство сумм сводки", t10_summary_equal_groups),
    ("11 сохранение и повторная загрузка", t11_save_load_roundtrip),
]

for name, fn in tests:
    check(name, fn)

passed = sum(1 for _, ok, _ in results if ok)
for name, ok, detail in results:
    print(f"{'ok   ' if ok else 'FAIL '} {name}" + (f" — {detail}" if detail else ""))
print(f"\n{passed} из {len(results)} пройдено")
if passed != len(results):
    raise SystemExit(1)
