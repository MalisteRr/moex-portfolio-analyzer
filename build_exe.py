"""
Скрипт для создания .exe файла
"""

import PyInstaller.__main__
import os

# Путь к главному файлу
main_script = 'main_gui.py'

# Параметры сборки
PyInstaller.__main__.run([
    main_script,
    '--name=MOEX Portfolio Analyzer',  # Имя exe файла
    '--onefile',                        # Один файл вместо папки
    '--windowed',                       # Без консоли (GUI приложение)
    '--icon=NONE',                      # Можно добавить иконку позже
    '--add-data=schema.sql;.',         # Включаем schema.sql
    '--hidden-import=aiomoex',
    '--hidden-import=aiohttp',
    '--hidden-import=pandas',
    '--hidden-import=numpy',
    '--hidden-import=matplotlib',
    '--hidden-import=openpyxl',
    '--hidden-import=feedparser',
    '--hidden-import=bs4',
    '--hidden-import=requests',
    '--hidden-import=lxml',
    '--hidden-import=tkinter',
    '--hidden-import=docx',
    '--collect-all=aiomoex',
    '--collect-all=matplotlib',
    '--noconfirm',                     # Не спрашивать подтверждение
])

print("\n" + "=" * 60)
print("✅ Сборка завершена!")
print("📁 Файл находится в папке: dist/")
print("🚀 Запустите: MOEX Portfolio Analyzer.exe")
print("=" * 60)
