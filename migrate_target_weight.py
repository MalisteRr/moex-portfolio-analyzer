"""
Миграция БД: добавление target_weight в portfolio_positions
"""

import sqlite3
import sys

def migrate():
    """Обновление схемы БД"""
    try:
        conn = sqlite3.connect('moex_portfolio.db')
        cursor = conn.cursor()
        
        print("🔄 Добавляю колонку target_weight...")
        
        # Проверяем, есть ли уже колонка
        cursor.execute("PRAGMA table_info(portfolio_positions)")
        columns = [col[1] for col in cursor.fetchall()]
        
        if 'target_weight' in columns:
            print("✅ Колонка target_weight уже существует")
        else:
            # Добавляем колонку
            cursor.execute('''
                ALTER TABLE portfolio_positions 
                ADD COLUMN target_weight REAL DEFAULT NULL
            ''')
            
            conn.commit()
            print("✅ Колонка target_weight добавлена")
        
        # Устанавливаем равные доли для существующих портфелей
        cursor.execute('''
            SELECT DISTINCT portfolio_id 
            FROM portfolio_positions
        ''')
        
        portfolios = cursor.fetchall()
        
        for (portfolio_id,) in portfolios:
            # Считаем количество позиций
            cursor.execute('''
                SELECT COUNT(*) 
                FROM portfolio_positions 
                WHERE portfolio_id = ?
            ''', (portfolio_id,))
            
            count = cursor.fetchone()[0]
            
            if count > 0:
                equal_weight = round(100.0 / count, 2)
                
                # Устанавливаем равные доли
                cursor.execute('''
                    UPDATE portfolio_positions 
                    SET target_weight = ?
                    WHERE portfolio_id = ? AND target_weight IS NULL
                ''', (equal_weight, portfolio_id))
                
                print(f"  Портфель #{portfolio_id}: установлены равные доли {equal_weight}%")
        
        conn.commit()
        conn.close()
        
        print("\n✅ Миграция завершена успешно!")
        print("   Теперь доступны умные стратегии ребалансировки")
        
    except sqlite3.Error as e:
        print(f"❌ Ошибка миграции: {e}")
        sys.exit(1)

if __name__ == "__main__":
    migrate()
