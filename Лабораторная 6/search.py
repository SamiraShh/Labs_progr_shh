"""Поиск: один критерий — индекс или просмотр записей(словарь-индекс), несколько — пересечение множеств."""

def _intersect(sets):
    result = None
    for current in sets:
        result = current if result is None else result & current
    return result if result is not None else set()

# Поиск по продукту
def by_product(reg, value):
    return set(reg.by_product.get(value, ()))

# По пункту назначения
def by_destination(reg, value):
    """Ищет подстроку в названии пункта назначения без учёта регистра."""
    needle = str(value).casefold()
    if not needle:
        return set()
    # Для произвольной подстроки нужен просмотр записей: точный индекс тут не подходит.
    return {shipment_id for shipment_id, rec in reg.records.items()
            if needle in rec["destination"].casefold()}

# По статусу
def by_status(reg, value):
    return set(reg.by_status.get(value, ()))

# По диапазону дат
def by_date_range(reg, date_from, date_to):
    ids = set()
    for shipment_id, rec in reg.records.items():
        if date_from <= rec["date"] <= date_to:
            ids.add(shipment_id)
    return ids

# По диапазону объемов
def by_volume_range(reg, lo, hi):
    ids = set()
    for shipment_id, rec in reg.records.items():
        if lo <= rec["volume"] <= hi:
            ids.add(shipment_id)
    return ids

# Общий поиск по нескольким критериям
def multi(reg, *, product=None, destination=None, status=None,
          date_from=None, date_to=None, volume_lo=None, volume_hi=None):
    """Составной поиск: каждый заданный критерий даёт множество ID."""
    sets = []
    if product:
        sets.append(by_product(reg, product))
    if destination:
        sets.append(by_destination(reg, destination))
    if status:
        sets.append(by_status(reg, status))
    if date_from is not None or date_to is not None:
        sets.append(by_date_range(reg, date_from or "", date_to or "9999-12-31"))
    if volume_lo is not None or volume_hi is not None:
        sets.append(by_volume_range(reg, volume_lo if volume_lo is not None else 0,
                                    volume_hi if volume_hi is not None else float("inf")))
    return _intersect(sets)
