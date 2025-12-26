"""
Модуль для работы с базой данных SQLite
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple
import pandas as pd


class Database:
    def __init__(self, db_path: str = "moex_portfolio.db"):
        """
        Инициализация подключения к БД
        
        Args:
            db_path: Путь к файлу базы данных
        """
        self.db_path = db_path
        self.conn = None
        self.initialize_db()
    
    def initialize_db(self):
        """Создание таблиц из schema.sql"""
        self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        
        # Выполняем SQL схему
        with open('schema.sql', 'r', encoding='utf-8') as f:
            self.conn.executescript(f.read())
        self.conn.commit()
    
    def close(self):
        """Закрытие соединения"""
        if self.conn:
            self.conn.close()
    
    # === ОПЕРАЦИИ С ЦЕННЫМИ БУМАГАМИ ===
    
    def save_security(self, secid: str, shortname: str, name: str = None, 
                     sec_type: str = None, sector: str = None):
        """Сохранение информации о ценной бумаге"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO securities (secid, shortname, name, type, sector, last_updated)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (secid, shortname, name, sec_type, sector, datetime.now()))
        self.conn.commit()
    
    def get_security(self, secid: str) -> Optional[Dict]:
        """Получение информации о ценной бумаге"""
        cursor = self.conn.cursor()
        row = cursor.execute(
            'SELECT * FROM securities WHERE secid = ?', (secid,)
        ).fetchone()
        return dict(row) if row else None
    
    # === ОПЕРАЦИИ С ИСТОРИЧЕСКИМИ ДАННЫМИ ===
    
    def save_price_history(self, secid: str, df: pd.DataFrame):
        """
        Сохранение исторических котировок
        
        Args:
            secid: Тикер
            df: DataFrame с колонками: date, open, high, low, close, volume
        """
        cursor = self.conn.cursor()
        
        for _, row in df.iterrows():
            cursor.execute('''
                INSERT OR REPLACE INTO price_history (secid, date, open, high, low, close, volume)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                secid, 
                row['date'], 
                row.get('open'), 
                row.get('high'), 
                row.get('low'), 
                row['close'],
                row.get('volume')
            ))
        
        self.conn.commit()
    
    def get_price_history(self, secid: str, start_date: str = None, 
                         end_date: str = None) -> pd.DataFrame:
        """
        Получение исторических котировок
        
        Args:
            secid: Тикер
            start_date: Начальная дата (YYYY-MM-DD)
            end_date: Конечная дата (YYYY-MM-DD)
        
        Returns:
            DataFrame с историческими данными
        """
        query = 'SELECT * FROM price_history WHERE secid = ?'
        params = [secid]
        
        if start_date:
            query += ' AND date >= ?'
            params.append(start_date)
        
        if end_date:
            query += ' AND date <= ?'
            params.append(end_date)
        
        query += ' ORDER BY date'
        
        return pd.read_sql_query(query, self.conn, params=params)
    
    # === ОПЕРАЦИИ С ФИНАНСОВЫМИ ОТЧЕТАМИ ===
    
    def save_financial_report(self, secid: str, report_type: str, period: str,
                              revenue: float = None, net_income: float = None,
                              total_debt: float = None, cash_flow: float = None,
                              equity: float = None, report_date: str = None):
        """Сохранение финансового отчета"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO financial_reports 
            (secid, report_type, period, revenue, net_income, total_debt, 
             cash_flow, equity, report_date, cached_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (secid, report_type, period, revenue, net_income, total_debt,
              cash_flow, equity, report_date, datetime.now()))
        self.conn.commit()
    
    def get_financial_report(self, secid: str, report_type: str = None,
                            period: str = None) -> List[Dict]:
        """Получение финансовых отчетов"""
        query = 'SELECT * FROM financial_reports WHERE secid = ?'
        params = [secid]
        
        if report_type:
            query += ' AND report_type = ?'
            params.append(report_type)
        
        if period:
            query += ' AND period = ?'
            params.append(period)
        
        query += ' ORDER BY report_date DESC'
        
        cursor = self.conn.cursor()
        rows = cursor.execute(query, params).fetchall()
        return [dict(row) for row in rows]
    
    # === ОПЕРАЦИИ С ПОРТФЕЛЯМИ ===
    
    def create_portfolio(self, name: str, description: str = None,
                        risk_level: str = None, target_years: int = None) -> int:
        """Создание нового портфеля"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO portfolios (name, description, risk_level, target_years)
            VALUES (?, ?, ?, ?)
        ''', (name, description, risk_level, target_years))
        self.conn.commit()
        return cursor.lastrowid
    
    def get_portfolio(self, portfolio_id: int) -> Optional[Dict]:
        """Получение информации о портфеле"""
        cursor = self.conn.cursor()
        row = cursor.execute(
            'SELECT * FROM portfolios WHERE id = ?', (portfolio_id,)
        ).fetchone()
        return dict(row) if row else None
    
    def list_portfolios(self) -> List[Dict]:
        """Список всех портфелей"""
        cursor = self.conn.cursor()
        rows = cursor.execute('SELECT * FROM portfolios ORDER BY created_at DESC').fetchall()
        return [dict(row) for row in rows]
    
    def add_portfolio_position(self, portfolio_id: int, secid: str, 
                              shares: int, avg_price: float,
                              purchase_date: str = None):
        """Добавление позиции в портфель"""
        cursor = self.conn.cursor()
        
        # Сначала добавляем тикер в securities, если его там нет
        cursor.execute('SELECT secid FROM securities WHERE secid = ?', (secid,))
        if not cursor.fetchone():
            # Добавляем с минимальной информацией
            cursor.execute('''
                INSERT OR IGNORE INTO securities (secid, shortname)
                VALUES (?, ?)
            ''', (secid, secid))
        
        # Теперь добавляем позицию
        cursor.execute('''
            INSERT INTO portfolio_positions (portfolio_id, secid, shares, avg_price, purchase_date)
            VALUES (?, ?, ?, ?, ?)
        ''', (portfolio_id, secid, shares, avg_price, purchase_date or datetime.now().date()))
        self.conn.commit()
    
    def get_portfolio_positions(self, portfolio_id: int) -> pd.DataFrame:
        """Получение всех позиций портфеля"""
        query = '''
            SELECT 
                pp.*,
                s.shortname,
                s.type,
                s.sector
            FROM portfolio_positions pp
            LEFT JOIN securities s ON pp.secid = s.secid
            WHERE pp.portfolio_id = ?
            ORDER BY pp.id DESC
        '''
        return pd.read_sql_query(query, self.conn, params=[portfolio_id])
    
    def add_contribution(self, portfolio_id: int, amount: float, 
                        contribution_date: str = None):
        """Добавление пополнения портфеля"""
        cursor = self.conn.cursor()
        cursor.execute('''
            INSERT INTO portfolio_contributions (portfolio_id, amount, contribution_date)
            VALUES (?, ?, ?)
        ''', (portfolio_id, amount, contribution_date or datetime.now().date()))
        self.conn.commit()
    
    def get_contributions(self, portfolio_id: int) -> pd.DataFrame:
        """Получение истории пополнений"""
        query = '''
            SELECT * FROM portfolio_contributions 
            WHERE portfolio_id = ?
            ORDER BY contribution_date
        '''
        return pd.read_sql_query(query, self.conn, params=[portfolio_id])
    
    # === ОПЕРАЦИИ С РАСПРЕДЕЛЕНИЕМ АКТИВОВ ===
    
    def set_portfolio_allocation(self, portfolio_id: int, 
                                allocations: Dict[str, float]):
        """
        Установка целевого распределения по классам активов
        
        Args:
            portfolio_id: ID портфеля
            allocations: Словарь {название_класса: процент}
        """
        cursor = self.conn.cursor()
        
        # Удаляем старое распределение
        cursor.execute('DELETE FROM portfolio_allocation WHERE portfolio_id = ?', 
                      (portfolio_id,))
        
        # Добавляем новое
        for asset_class_name, percentage in allocations.items():
            asset_class_id = cursor.execute(
                'SELECT id FROM asset_classes WHERE name = ?', 
                (asset_class_name,)
            ).fetchone()[0]
            
            cursor.execute('''
                INSERT INTO portfolio_allocation (portfolio_id, asset_class_id, target_percentage)
                VALUES (?, ?, ?)
            ''', (portfolio_id, asset_class_id, percentage))
        
        self.conn.commit()
    
    def get_portfolio_allocation(self, portfolio_id: int) -> pd.DataFrame:
        """Получение целевого распределения портфеля"""
        query = '''
            SELECT 
                ac.name as asset_class,
                pa.target_percentage
            FROM portfolio_allocation pa
            JOIN asset_classes ac ON pa.asset_class_id = ac.id
            WHERE pa.portfolio_id = ?
        '''
        return pd.read_sql_query(query, self.conn, params=[portfolio_id])
    
    def get_asset_classes(self) -> List[Dict]:
        """Получение списка классов активов"""
        cursor = self.conn.cursor()
        rows = cursor.execute('SELECT * FROM asset_classes').fetchall()
        return [dict(row) for row in rows]


if __name__ == "__main__":
    # Тестирование
    db = Database()
    
    # Пример создания портфеля
    portfolio_id = db.create_portfolio(
        name="Тестовый портфель",
        description="Долгосрочные инвестиции",
        risk_level="умеренный",
        target_years=15
    )
    
    print(f"Создан портфель с ID: {portfolio_id}")
    print(f"Классы активов: {db.get_asset_classes()}")
    
    db.close()
