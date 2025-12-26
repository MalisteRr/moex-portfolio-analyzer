-- База данных для хранения портфелей и исторических данных

-- Таблица компаний (ценных бумаг)
CREATE TABLE IF NOT EXISTS securities (
    secid TEXT PRIMARY KEY,          -- Тикер (например, SBER, GAZP)
    shortname TEXT NOT NULL,         -- Короткое название
    name TEXT,                       -- Полное название
    type TEXT,                       -- Тип (акция, облигация, ETF)
    sector TEXT,                     -- Сектор экономики
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица исторических котировок
CREATE TABLE IF NOT EXISTS price_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    secid TEXT NOT NULL,
    date DATE NOT NULL,
    open REAL,
    high REAL,
    low REAL,
    close REAL,
    volume BIGINT,
    FOREIGN KEY (secid) REFERENCES securities(secid),
    UNIQUE(secid, date)
);

-- Индекс для быстрого поиска по дате
CREATE INDEX IF NOT EXISTS idx_price_history_date ON price_history(secid, date);

-- Таблица финансовых отчетов (кэш)
CREATE TABLE IF NOT EXISTS financial_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    secid TEXT NOT NULL,
    report_type TEXT NOT NULL,      -- 10-K, годовой, квартальный
    period TEXT NOT NULL,            -- 2024Q4, 2024
    revenue REAL,
    net_income REAL,
    total_debt REAL,
    cash_flow REAL,
    equity REAL,
    report_date DATE,
    cached_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (secid) REFERENCES securities(secid),
    UNIQUE(secid, report_type, period)
);

-- Таблица пользовательских портфелей
CREATE TABLE IF NOT EXISTS portfolios (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT,
    risk_level TEXT CHECK(risk_level IN ('консервативный', 'умеренный', 'агрессивный', 'кастомный')),
    target_years INTEGER,           -- Горизонт инвестирования
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Таблица позиций в портфеле
CREATE TABLE IF NOT EXISTS portfolio_positions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portfolio_id INTEGER NOT NULL,
    secid TEXT NOT NULL,
    shares INTEGER NOT NULL,         -- Количество акций/лотов
    avg_price REAL NOT NULL,         -- Средняя цена покупки
    purchase_date DATE,
    target_weight REAL DEFAULT NULL, -- Целевая доля в портфеле (%, например 33.33)
    FOREIGN KEY (portfolio_id) REFERENCES portfolios(id) ON DELETE CASCADE,
    FOREIGN KEY (secid) REFERENCES securities(secid)
);

-- Таблица пополнений портфеля
CREATE TABLE IF NOT EXISTS portfolio_contributions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portfolio_id INTEGER NOT NULL,
    amount REAL NOT NULL,            -- Сумма пополнения в рублях
    contribution_date DATE NOT NULL,
    FOREIGN KEY (portfolio_id) REFERENCES portfolios(id) ON DELETE CASCADE
);

-- Таблица классов активов
CREATE TABLE IF NOT EXISTS asset_classes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,       -- Акции, Облигации, REIT, Золото
    description TEXT
);

-- Таблица распределения портфеля по классам активов
CREATE TABLE IF NOT EXISTS portfolio_allocation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    portfolio_id INTEGER NOT NULL,
    asset_class_id INTEGER NOT NULL,
    target_percentage REAL NOT NULL CHECK(target_percentage >= 0 AND target_percentage <= 100),
    FOREIGN KEY (portfolio_id) REFERENCES portfolios(id) ON DELETE CASCADE,
    FOREIGN KEY (asset_class_id) REFERENCES asset_classes(id)
);

-- Вставка базовых классов активов
INSERT OR IGNORE INTO asset_classes (name, description) VALUES
    ('Российские акции', 'Акции компаний на Мосбирже'),
    ('ОФЗ', 'Облигации федерального займа'),
    ('Корпоративные облигации', 'Облигации российских компаний'),
    ('ETF', 'Биржевые инвестиционные фонды'),
    ('Золото', 'Золото и драгметаллы');
