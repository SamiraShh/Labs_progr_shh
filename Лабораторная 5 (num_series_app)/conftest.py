"""Настройка sys.path: pytest видит пакет num_series из корня проекта."""

import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


"""ROOT получает путь к корневой папке проекта.
- __file__ — путь к самому conftest.py;
- os.path.abspath(__file__) — полный путь;
- os.path.dirname(...) — папка, в которой лежит файл.
Если корневой папки ещё нет в списке путей поиска Python,
она добавляется в начало. Это помогает тестам находить пакет num_series"""

"""conftest.py — файл общих настроек pytest. 
В нашем проекте он добавляет корень проекта в sys.path
(список папок, в которых питон ищет наши файлы, когда пишем импорт),
чтобы тесты могли импортировать пакет num_series"""