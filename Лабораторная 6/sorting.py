"""Сортировка множеств по id по полю записи и направлению."""

KEYS = {"id", "date", "product", "volume", "destination", "transport", "status"}


def sort_ids(reg, ids, key="date", reverse=False):
    if key not in KEYS:
        raise ValueError(f"неизвестный ключ сортировки: {key!r}")
    return sorted(ids, key=lambda shipment_id: reg.records[shipment_id][key],
                  reverse=reverse)


def sort_by_keys(reg, ids, *keys, reverse=False):
    """Сортирует по нескольким полям; при равенстве первого сравнивает второе."""
    for key in keys:
        if key not in KEYS:
            raise ValueError(f"неизвестный ключ сортировки: {key!r}")
    return sorted(ids, key=lambda shipment_id: tuple(reg.records[shipment_id][key] for key in keys),
                  reverse=reverse)
