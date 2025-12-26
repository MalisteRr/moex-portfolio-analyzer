# ⚠️ ВАЖНО: Миграция БД для кастомных портфелей

## Проблема
Если видишь ошибку:
```
CHECK constraint failed: risk_level IN ('консервативный', 'умеренный', 'агрессивный')
```

## Решение

### Вариант 1: Быстрый (рекомендуется)
Запусти скрипт миграции:
```bash
python migrate_db.py
```

Он автоматически обновит БД для поддержки кастомных портфелей.

### Вариант 2: Ручной (если скрипт не работает)

1. **Удали старую БД** (если нет важных данных):
   ```bash
   rm moex_portfolio.db
   ```

2. **Запусти приложение** - БД создастся заново:
   ```bash
   python main_gui.py
   ```

### Вариант 3: Через SQLite

1. Открой БД:
   ```bash
   sqlite3 moex_portfolio.db
   ```

2. Выполни команды:
   ```sql
   CREATE TABLE portfolios_new (
       id INTEGER PRIMARY KEY AUTOINCREMENT,
       name TEXT NOT NULL,
       description TEXT,
       risk_level TEXT CHECK(risk_level IN ('консервативный', 'умеренный', 'агрессивный', 'кастомный')),
       target_years INTEGER,
       created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
       updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
   );
   
   INSERT INTO portfolios_new SELECT * FROM portfolios;
   DROP TABLE portfolios;
   ALTER TABLE portfolios_new RENAME TO portfolios;
   .quit
   ```

---

## После миграции
Запусти приложение:
```bash
python main_gui.py
```

Теперь можно создавать кастомные портфели! 🎉
