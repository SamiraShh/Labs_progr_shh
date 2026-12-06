"""Реестр отгрузок: словарь записей и словари-индексы."""

import json
import os


class Registry:      # Описывает, как должен работать реестр отгрузок
    def __init__(self, path="shipments.json"):
        self.path = path
        self.records = {}          # id -> полная запись
        self.by_product = {}       # продукт -> множество id
        self.by_destination = {}   # пункт назначения -> множество id
        self.by_status = {}        # статус -> множество id
        self.load()

    # Индексы
    def _index_add(self, rec):
        """Добавляет ID записи во все соответствующие индексы."""
        for index, field in (
            (self.by_product, "product"),
            (self.by_destination, "destination"),
            (self.by_status, "status"),
        ):
            index.setdefault(rec[field], set()).add(rec["id"])

    def _index_remove(self, rec):
        """Удаляет ID из индексов и удаляет ключ, если множество опустело."""
        for index, field in (
            (self.by_product, "product"),
            (self.by_destination, "destination"),
            (self.by_status, "status"),
        ):
            ids = index.get(rec[field])
            if ids is not None:
                ids.discard(rec["id"])
                if not ids:
                    del index[rec[field]]

    def _rebuild_indexes(self):
        """Заново строит индексы по загруженным записям."""
        self.by_product.clear()
        self.by_destination.clear()
        self.by_status.clear()
        for rec in self.records.values():
            self._index_add(rec)

    # Персистентость
    def load(self):
        """Читает реестр из JSON и восстанавливает целочисленные ID и индексы."""
        if not os.path.exists(self.path):
            return
        with open(self.path, encoding="utf-8") as file:
            raw = json.load(file)
        self.records = {int(key): value for key, value in raw.items()}
        self._rebuild_indexes()

    def save(self):
        """Сохраняет реестр в JSON."""
        with open(self.path, "w", encoding="utf-8") as file:
            json.dump(self.records, file, ensure_ascii=False, indent=2)

    # Операции
    def next_id(self):
        return max(self.records, default=0) + 1

    # Добавление и удаление отгрузки
    def add(self, rec):
        self.records[rec["id"]] = rec
        self._index_add(rec)
        self.save()

    def delete(self, shipment_id):
        rec = self.records.pop(shipment_id, None)
        if rec is not None:
            self._index_remove(rec)
            self.save()
        return rec is not None

    # Редактирование отгрузки
    def edit(self, shipment_id, new_record):
        """Заменяет запись и синхронно обновляет старые и новые индексы."""
        if shipment_id not in self.records:
            return False
        if new_record["id"] != shipment_id:
            raise ValueError("ID редактируемой записи нельзя менять")
        old_record = self.records[shipment_id]
        self._index_remove(old_record)
        self.records[shipment_id] = new_record
        self._index_add(new_record)
        self.save()
        return True

    # Получение записи по id
    def get(self, shipment_id):
        return self.records.get(shipment_id)

    def all_ids(self):
        return set(self.records)

