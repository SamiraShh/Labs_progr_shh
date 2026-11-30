"""Чтение числовых рядов из простых текстовых файлов (.txt, .csv, .tsv, .dat).
Поддерживаемые форматы:
 .txt — по одному числу на строку (пустые строки и #-комментарии пропускаются)
 .csv — числа через запятую / точку с запятой / пробел / табуляцию
 (первая строка, начинающаяся с "value" или "x", считается заголовком)
"""

from __future__ import annotations
from pathlib import Path       # Работа с путями
import re                      # регулярные выражения, здесь они нужны для разделения строк на отдельные значения.
from typing import List, Union # List, Union — подсказки типов

PathLike = Union[str, Path]     # Функция может принять путь как строку или как объект Path(способ представлять пути к файлам и папкам)

_SEPARATORS = re.compile(r"[,;\s]+")      # Шаблон, который умеет находить разделители между числами в тексте 
                         # r - воспринимать \ буквально                 

def load_series_txt(path: PathLike) -> List[float]:
    """Читает числа из .txt — по одному на строку."""
    file_path = Path(path)
    if not file_path.exists():   # есть ли файл или папка по указанному пути на диске
        raise ValueError(f"Файл не найден: {file_path}")

    result: List[float] = []
    try:
        with file_path.open("r", encoding="utf-8") as f:
            for lineno, raw in enumerate(f, start=1):
                line = raw.strip()
                if not line or line.startswith("#"):
                    continue
                try:
                    result.append(float(line))
                except ValueError as err:
                    raise ValueError(
                        f"{file_path}:{lineno}: '{line}' не является числом"
                    ) from err
    except OSError as err:
        raise ValueError(f"Не удалось прочитать файл {file_path}: {err}") from err

    if not result:
        raise ValueError(f"Файл {file_path} не содержит чисел")
    return result


def load_series_csv(path: PathLike) -> List[float]:
    """Читает числа из .csv через разделитель, возможно, с заголовком."""
    file_path = Path(path)
    if not file_path.exists():
        raise ValueError(f"Файл не найден: {file_path}")

    result: List[float] = []
    try:
        with file_path.open("r", encoding="utf-8") as f:
            for lineno, raw in enumerate(f, start=1):        # lineno - номер строки, raw - исходная строка, нумерация с 1
                line = raw.strip()                           # убирает лишние пробелы, переносы и табы
                if not line or line.startswith("#"):
                    continue                                 # код 58-74 не выполн.
                tokens = [t for t in _SEPARATORS.split(line) if t]   # генератор перебирает каждый t, оставляет непустые
                if not tokens:
                    continue
                # Пропускаем заголовок: первая строка, где первое поле не число
                try:
                    # Добавляем очистку от запятых
                    values = [float(t.replace(',', '.')) for t in tokens]   # заменяет десятичную запятую на точку, если она встретилась внутри числового значения.
                    result.extend(values)  # Добавляет в список сразу все числа из val
                except ValueError:
                    # Если это самая первая строка с данными, и мы не распознали текст,
                    # или если мы вообще еще не нашли чисел - пропускаем заголовок
                    if not result:
                        continue
                    raise ValueError(
                        f"{file_path}:{lineno}: строка '{line}' содержит "
                        f"нечисловые значения"
                    )
    except OSError as err:
        raise ValueError(f"Не удалось прочитать файл {file_path}: {err}") from err

    if not result:
        raise ValueError(f"Файл {file_path} не содержит чисел")
    return result


# Выбирает загрузчик по расширению файла
def load_series_auto(path: PathLike) -> List[float]:
    """Автоматически выбирает парсер по расширению файла."""
    from .io_json import load_series_json

    suffix = Path(path).suffix.lower()    # создает путь, получает расширение, к ниж. регистру
    if suffix == ".json":
        return load_series_json(path)
    if suffix in {".txt", ".dat"}:
        return load_series_txt(path)
    if suffix in {".csv", ".tsv"}:         # CSV и TSV сначала пробуются как таблицы. Если чтение вызывает ValueError, программа пробует прочитать файл как TXT.
        try:
            return load_series_csv(path)
        except ValueError:
            return load_series_txt(path)
    try:
        return load_series_csv(path)
    except ValueError:
        return load_series_txt(path)


    """Модуль io_file.py отвечает за чтение числовых рядов из текстовых файлов.
    load_series_txt читает числа построчно, пропускает пустые строки и комментарии.
    load_series_csv разделяет строки по запятым, точкам с запятой и пробелам,
    преобразует значения в числа и обрабатывает заголовок.
    load_series_auto выбирает нужную функцию по расширению файла."""