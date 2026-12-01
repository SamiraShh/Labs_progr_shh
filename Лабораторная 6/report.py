"""Табличный вывод(реестр) и сводка по отгрузкам."""

from collections import defaultdict


def table(reg, ids, widths=(6, 12, 22, 10, 26, 9, 12)):
    head = ["ID", "Дата", "Продукт", "т", "Пункт назначения", "Трансп.", "Статус"]
    lines = [" | ".join(value.ljust(width) for value, width in zip(head, widths))]
    for shipment_id in ids:
        rec = reg.records[shipment_id]
        row = [str(rec[field]) for field in ("id", "date", "product", "volume", "destination", "transport", "status")]
        lines.append(" | ".join(value.ljust(width)[:width] for value, width in zip(row, widths)))
    return "\n".join(lines)


def summary(reg, ids):
    by_product = defaultdict(float)
    by_status = defaultdict(float)
    destinations = set()
    for shipment_id in ids:
        rec = reg.records[shipment_id]
        by_product[rec["product"]] += rec["volume"]
        by_status[rec["status"]] += rec["volume"]
        destinations.add(rec["destination"])
    return {
        "volume_by_product": dict(by_product),
        "volume_by_status": dict(by_status),
        "unique_destinations": len(destinations),
        "shipments": len(ids),
    }
