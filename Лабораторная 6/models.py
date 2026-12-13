"""Поля записи отгрузки и справочники, загружаемые из dicts.json.

Справочники — обычные словари-множества в памяти (DICTS), но живут в данных,
а не в коде: пополнение через add_reference() пишет на диск и сразу меняет
проверку в make_shipment, перезапуск не нужен.
"""
# задача файла - определить, как выглядит отгрузка, какие значения разрешены и как работать со справочниками.
import json
import os

FIELDS = ("id", "date", "product", "volume", "destination", "transport", "status")    # кортеж с полями отгрузки
DICT_PATH = os.path.join(os.path.dirname(__file__), "dicts.json")   # путь к файлу, в котором справочники хранятся
_DEFAULTS = {
    "products": ["АИ-92", "АИ-95", "АИ-100", "ДТ", "мазут М-100", "бензин-растворитель", "СУГ"],
    "statuses": ["план", "погрузка", "в пути", "доставлено", "отменено"],
    "transports": ["жд", "авто", "труба", "вода"],
}


def _load_dicts():
    """Загружает справочники из JSON или использует значения по умолчанию."""
    if not os.path.exists(DICT_PATH):
        return {k: set(v) for k, v in _DEFAULTS.items()}
    with open(DICT_PATH, encoding="utf-8") as fh:
        raw = json.load(fh)
    return {k: set(v) for k, v in raw.items()}


DICTS = _load_dicts()  # {"products": set(...), ...} — пополняемые словари
PRODUCTS = DICTS["products"]  # имена оставлены для обратной совместимости
STATUSES = DICTS["statuses"]
TRANSPORT = DICTS["transports"]
DATE_FMT = "%Y-%m-%d"


def _save_dicts():
    """Сохраняет текущие справочники в JSON."""
    with open(DICT_PATH, "w", encoding="utf-8") as fh:
        json.dump({k: sorted(v) for k, v in DICTS.items()},
                  fh, ensure_ascii=False, indent=2)


def add_reference(name, value):
    """Пополнение справочника: значение в множество + сохранение на диск.
    Возвращает True, если значение действительно новое."""
    if name not in DICTS:
        raise KeyError(f"нет такого справочника: {name!r}")
    value = str(value).strip()
    if not value:
        raise ValueError("значение справочника не должно быть пустым")
    if value in DICTS[name]:
        return False
    DICTS[name].add(value)
    _save_dicts()
    return True


def remove_reference(name, value):
    """Удаляет значение только из слоя справочников и сохраняет dicts.json.

    Проверка ссылок на это значение выполняется уровнем Registry в storage.py.
    Поэтому эта функция не изменяет records и индексы: она отвечает только за DICTS.
    Возвращает False, если значения в справочнике уже нет.
    """
    if name not in DICTS:
        raise KeyError(f"нет такого справочника: {name!r}")
    value = str(value).strip()
    if value not in DICTS[name]:
        return False
    DICTS[name].remove(value)
    _save_dicts()
    return True


def make_shipment(shipment_id, date, product, volume, destination, transport, status):
    """Создаёт запись-dict и проверяет значения по пополняемым справочникам."""   # создание новой отгрузки
    if product not in PRODUCTS:
        raise ValueError(f"нефтепродукт не из справочника: {product!r}")
    if status not in STATUSES:
        raise ValueError(f"статус не из справочника: {status!r}")
    if transport not in TRANSPORT:
        raise ValueError(f"транспорт не из справочника: {transport!r}")
    volume = float(volume)
    if not (0 < volume <= 100_000):
        raise ValueError(f"объём вне диапазона (0; 100000]: {volume}")
    return {
        "id": int(shipment_id),
        "date": str(date),  # ISO-строка YYYY-MM-DD
        "product": product,
        "volume": float(volume),
        "destination": str(destination).strip(),
        "transport": transport,
        "status": status,
    }
