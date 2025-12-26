# 📦 Установка недостающих библиотек

## Ошибка: No module named 'feedparser'

Это значит, что не установлены библиотеки для парсинга новостей.

---

## ✅ Решение:

### Вариант 1: Установить все зависимости одной командой (РЕКОМЕНДУЕТСЯ)

```bash
pip install -r requirements.txt
```

Это установит все необходимые библиотеки из файла `requirements.txt`.

---

### Вариант 2: Установить только для новостей

Если остальные библиотеки уже установлены, установи только эти:

```bash
pip install feedparser beautifulsoup4 requests lxml
```

---

### Вариант 3: По одной библиотеке

```bash
pip install feedparser
pip install beautifulsoup4
pip install requests
pip install lxml
```

---

## 📋 Полный список библиотек:

### Основные (должны быть уже установлены):
- ✅ `aiomoex` - работа с МосБиржей
- ✅ `aiohttp` - асинхронные HTTP запросы
- ✅ `pandas` - работа с данными
- ✅ `numpy` - математические операции
- ✅ `matplotlib` - графики
- ✅ `openpyxl` - Excel файлы

### Для работы с документами:
- 📄 `python-docx` - Word документы

### Для парсинга новостей (НОВОЕ):
- 📰 `feedparser` - парсинг RSS лент
- 🌐 `beautifulsoup4` - парсинг HTML
- 🔗 `requests` - HTTP запросы
- 🔧 `lxml` - парсер XML/HTML

---

## 🚀 После установки:

Запусти приложение:
```bash
python main_gui.py
```

Перейди на вкладку **"📰 Новости"** и попробуй найти новости!

---

## ⚠️ Если pip не работает:

### Windows:
```bash
python -m pip install -r requirements.txt
```

### Linux/Mac:
```bash
python3 -m pip install -r requirements.txt
```

---

## 💡 Проверка установки:

Открой Python и попробуй:
```python
import feedparser
import bs4
import requests

print("✅ Все библиотеки установлены!")
```

Если не выдает ошибок - всё в порядке!
