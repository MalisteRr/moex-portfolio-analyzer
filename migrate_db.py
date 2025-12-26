"""
Миграция БД: добавление поддержки кастомного профиля риска
"""

import sqlite3
import sys

def migrate():
    """Обновление схемы БД"""
    try:
        # Подключаемся к БД
        conn = sqlite3.connect('moex_portfolio.db')
        cursor = conn.cursor()
        
        print("🔄 Начинаю миграцию БД...")
        
        # 1. Создаем временную таблицу с новой схемой
        print("1. Создаю временную таблицу...")
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS portfolios_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                description TEXT,
                risk_level TEXT CHECK(risk_level IN ('консервативный', 'умеренный', 'агрессивный', 'кастомный')),
                target_years INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # 2. Копируем данные из старой таблицы
        print("2. Копирую данные...")
        cursor.execute('''
            INSERT INTO portfolios_new (id, name, description, risk_level, target_years, created_at, updated_at)
            SELECT id, name, description, risk_level, target_years, created_at, updated_at
            FROM portfolios
        ''')
        
        # 3. Удаляем старую таблицу
        print("3. Удаляю старую таблицу...")
        cursor.execute('DROP TABLE portfolios')
        
        # 4. Переименовываем новую таблицу
        print("4. Переименовываю новую таблицу...")
        cursor.execute('ALTER TABLE portfolios_new RENAME TO portfolios')
        
        # Сохраняем изменения
        conn.commit()
        conn.close()
        
        print("✅ Миграция завершена успешно!")
        print("   Теперь можно создавать кастомные портфели")
        
    except sqlite3.Error as e:
        print(f"❌ Ошибка миграции: {e}")
        sys.exit(1)

if __name__ == "__main__":
    migrate()
