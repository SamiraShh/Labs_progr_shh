"""Табличный вывод(реестр) и сводка по отгрузкам."""

from collections import defaultdict
import csv
import json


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


def export_summary(reg, ids, json_path="summary.json", csv_path="summary.csv"):
    """Экспортирует сводку в JSON и CSV."""
    result = summary(reg, ids)
    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)

    rows = []
    for group, values in (("product", result["volume_by_product"]),
                          ("status", result["volume_by_status"])):
        rows.extend((group, name, volume) for name, volume in sorted(values.items()))
    rows.extend([
        ("total", "unique_destinations", result["unique_destinations"]),
        ("total", "shipments", result["shipments"]),
    ])
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["group", "name", "value"])
        writer.writerows(rows)
    return result
