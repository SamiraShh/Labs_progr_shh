"""Поля записи отгрузки и справочники, загружаемые из dicts.json.

Справочники — обычные словари-множества в памяти (DICTS), но живут в данных,
а не в коде: пополнение через add_reference() пишет на диск и сразу меняет
проверку в make_shipment, перезапуск не нужен."""

import json
import os

# Список названий полей отгрузки
FIELDS = ("id", "date", "product", "volume", "destination", "transport", "status")
DICT_PATH = "dicts.json"       # Тут будут храниться справочники
_DEFAULTS = {
    "products": ["АИ-92", "АИ-95", "АИ-100", "ДТ", "мазут М-100", "бензин-растворитель", "СУГ"],
    "statuses": ["план", "погрузка", "в пути", "доставлено", "отменено"],    # Ссылки на множества
    "transports": ["жд", "авто", "труба", "вода"],
}


def _load_dicts():
    """Загружает справочники из JSON или использует значения по умолчанию."""
    if not os.path.exists(DICT_PATH):   
        return {key: set(values) for key, values in _DEFAULTS.items()}     # Если файла нет, создает и возвр. словарь, превращая списки из знач. по умолч. в множества
    with open(DICT_PATH, encoding="utf-8") as file:
        raw = json.load(file)
    return {key: set(values) for key, values in raw.items()}


# Сохранение загруженных справочников
DICTS = _load_dicts()
# Это именно ссылки на множества внутри DICTS, а не их копии.
PRODUCTS = DICTS["products"]
STATUSES = DICTS["statuses"]
TRANSPORT = DICTS["transports"]
DATE_FMT = "%Y-%m-%d"


def add_reference(name, value):
    """Пополнение справочника: значение в множество + сохранение на диск(JSON).
    Возвращает True, если значение действительно новое."""
    if name not in DICTS:
        raise KeyError(f"нет такого справочника: {name!r}")
    if value in DICTS[name]:
        return False
    DICTS[name].add(value)
    with open(DICT_PATH, "w", encoding="utf-8") as file:
        json.dump({key: sorted(values) for key, values in DICTS.items()},
                  file, ensure_ascii=False, indent=2)
    return True


def make_shipment(shipment_id, date, product, volume, destination, transport, status):
    """Создаёт словарь отгрузки и проверяет поля по правилам лабораторной."""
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
        "date": str(date),          # ISO-строка YYYY-MM-DD
        "product": product,
        "volume": volume,
        "destination": str(destination).strip(),
        "transport": transport,
        "status": status,
    }
