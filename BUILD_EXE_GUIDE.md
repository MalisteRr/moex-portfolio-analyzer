# 📦 Создание .exe файла для MOEX Portfolio Analyzer

## 🎯 Цель
Создать один .exe файл, который можно запускать без установленного Python.

---

## ✅ Метод 1: Автоматическая сборка (РЕКОМЕНДУЕТСЯ)

### Шаг 1: Установить PyInstaller
```bash
pip install pyinstaller
```

### Шаг 2: Запустить скрипт сборки
```bash
python build_exe.py
```

### Шаг 3: Найти готовый .exe
Файл будет здесь:
```
dist/MOEX Portfolio Analyzer.exe
```

**Готово!** Можешь запускать этот .exe файл.

---

## ✅ Метод 2: Ручная сборка через .spec файл

### Шаг 1: Установить PyInstaller
```bash
pip install pyinstaller
```

### Шаг 2: Использовать готовый .spec файл
```bash
pyinstaller MOEX_Portfolio_Analyzer.spec
```

### Шаг 3: Найти готовый .exe
```
dist/MOEX Portfolio Analyzer.exe
```

---

## ✅ Метод 3: Простая команда PyInstaller

```bash
pyinstaller --name="MOEX Portfolio Analyzer" --onefile --windowed --add-data="schema.sql;." main_gui.py
```

**Параметры:**
- `--name` - имя exe файла
- `--onefile` - один файл вместо папки
- `--windowed` - без консоли
- `--add-data` - включить schema.sql

---

## 📋 Что будет в .exe:

✅ Python интерпретатор (встроен)
✅ Все библиотеки (aiomoex, pandas, feedparser...)
✅ Все модули программы
✅ База данных schema.sql
✅ GUI интерфейс

**Размер:** ~100-150 МБ (все библиотеки внутри!)

---

## 🚀 Как использовать готовый .exe:

1. **Скопируй** `MOEX Portfolio Analyzer.exe` в любую папку
2. **Запусти** двойным кликом
3. **Готово!** Программа запустится без Python

**База данных** создастся автоматически в той же папке: `moex_portfolio.db`

---

## ⚠️ Возможные проблемы:

### Проблема 1: Антивирус блокирует
**Решение:** Добавь .exe в исключения антивируса

### Проблема 2: Долгий запуск первый раз
**Решение:** Это нормально, PyInstaller распаковывает файлы. Последующие запуски быстрее.

### Проблема 3: Ошибка "Failed to execute script"
**Решение:** 
1. Запусти через консоль для просмотра ошибок:
```bash
"MOEX Portfolio Analyzer.exe"
```
2. Проверь, что все библиотеки установлены:
```bash
pip install -r requirements.txt
```
3. Пересобери .exe

### Проблема 4: Не находит schema.sql
**Решение:** Убедись что файл `schema.sql` в той же папке при сборке.

---

## 💡 Советы:

### Уменьшить размер .exe:
```bash
pyinstaller --name="MOEX Portfolio Analyzer" --onefile --windowed --exclude-module matplotlib --add-data="schema.sql;." main_gui.py
```
(Удалит matplotlib, если графики не используются)

### Оставить консоль для отладки:
Убери параметр `--windowed`:
```bash
pyinstaller --name="MOEX Portfolio Analyzer" --onefile --add-data="schema.sql;." main_gui.py
```

### Добавить иконку:
```bash
pyinstaller --name="MOEX Portfolio Analyzer" --onefile --windowed --icon=icon.ico --add-data="schema.sql;." main_gui.py
```

---

## 📦 Распространение:

### Вариант 1: Только .exe
Дай пользователю один файл:
- `MOEX Portfolio Analyzer.exe`

База данных создастся автоматически при первом запуске.

### Вариант 2: .exe + инструкция
```
📁 MOEX_Portfolio_Analyzer/
  ├── MOEX Portfolio Analyzer.exe
  └── README.txt (краткая инструкция)
```

### Вариант 3: Архив
Упакуй в .zip:
- `MOEX Portfolio Analyzer.zip`

Пользователь распакует и запустит .exe

---

## 🎯 Итоговые команды:

### Быстрая сборка:
```bash
pip install pyinstaller
python build_exe.py
```

### Или через spec:
```bash
pip install pyinstaller
pyinstaller MOEX_Portfolio_Analyzer.spec
```

### Результат:
```
dist/MOEX Portfolio Analyzer.exe  ← Готовый файл!
```

---

## ✅ Проверка работы:

1. Перейди в папку `dist/`
2. Запусти `MOEX Portfolio Analyzer.exe`
3. Должно открыться окно программы
4. Попробуй проанализировать компанию (например, SBER)

Если всё работает - готово! 🎉

---

## 📝 Замечания:

- **Первый запуск может быть медленным** (~10-20 сек) - это нормально
- **Размер .exe большой** (~100-150 MB) - потому что внутри весь Python + библиотеки
- **Антивирус может ругаться** - это частая проблема с PyInstaller, добавь в исключения
- **База данных создается в папке с .exe** - не удаляй `moex_portfolio.db`

---

## 🆘 Нужна помощь?

Если что-то не работает:

1. Запусти через консоль чтобы увидеть ошибки
2. Проверь что все зависимости установлены
3. Пересобери .exe заново
4. Проверь логи PyInstaller в папке `build/`

Удачи! 🚀
