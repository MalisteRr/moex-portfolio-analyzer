"""
Модуль для работы с API Московской Биржи (ISS MOEX)
"""

import asyncio
import aiohttp
import aiomoex
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from database import Database


class MoexClient:
    """Клиент для работы с API Мосбиржи"""
    
    def __init__(self, db: Database):
        """
        Инициализация клиента
        
        Args:
            db: Экземпляр класса Database
        """
        self.db = db
        self.base_url = "https://iss.moex.com/iss"
    
    async def get_securities_list(self, query: str = None, 
                                 market: str = "shares") -> pd.DataFrame:
        """
        Получение списка ценных бумаг
        
        Args:
            query: Поисковый запрос (тикер или название)
            market: Рынок (shares - акции, bonds - облигации)
        
        Returns:
            DataFrame с информацией о бумагах
        """
        url = f"{self.base_url}/engines/stock/markets/{market}/boards/TQBR/securities.json"
        
        params = {
            "securities.columns": "SECID,SHORTNAME,LOTSIZE,PREVPRICE,CURRENCYID"
        }
        
        if query:
            params["q"] = query
        
        async with aiohttp.ClientSession() as session:
            iss = aiomoex.ISSClient(session, url, params)
            data = await iss.get()
            
            if data and "securities" in data:
                df = pd.DataFrame(data["securities"])
                
                # Сохраняем в БД
                for _, row in df.iterrows():
                    self.db.save_security(
                        secid=row['SECID'],
                        shortname=row['SHORTNAME'],
                        sec_type=market
                    )
                
                return df
            
            return pd.DataFrame()
    
    async def get_security_info(self, secid: str) -> Dict:
        """
        Получение детальной информации о ценной бумаге
        
        Args:
            secid: Тикер бумаги
        
        Returns:
            Словарь с информацией
        """
        url = f"{self.base_url}/securities/{secid}.json"
        
        async with aiohttp.ClientSession() as session:
            iss = aiomoex.ISSClient(session, url)
            data = await iss.get()
            
            if data:
                # Парсим данные
                description = {}
                if "description" in data:
                    for item in data["description"]:
                        description[item['name']] = item['value']
                
                # Сохраняем в БД
                self.db.save_security(
                    secid=secid,
                    shortname=description.get('SHORTNAME', secid),
                    name=description.get('NAME'),
                    sector=description.get('SECTORNAME')
                )
                
                return description
            
            return {}
    
    async def get_historical_data(self, secid: str, 
                                  start_date: str = None,
                                  end_date: str = None) -> pd.DataFrame:
        """
        Получение исторических котировок
        
        Args:
            secid: Тикер бумаги
            start_date: Начальная дата (YYYY-MM-DD)
            end_date: Конечная дата (YYYY-MM-DD)
        
        Returns:
            DataFrame с историческими данными
        """
        # Если даты не указаны, берем последние 365 дней
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')
        
        if not start_date:
            start = datetime.now() - timedelta(days=365)
            start_date = start.strftime('%Y-%m-%d')
        
        async with aiohttp.ClientSession() as session:
            # Используем готовую функцию из aiomoex
            data = await aiomoex.get_board_history(
                session, 
                secid,
                start=start_date,
                end=end_date
            )
            
            if data:
                df = pd.DataFrame(data)
                
                # Переименовываем колонки для единообразия
                rename_map = {
                    'TRADEDATE': 'date',
                    'OPEN': 'open',
                    'HIGH': 'high',
                    'LOW': 'low',
                    'CLOSE': 'close',
                    'VOLUME': 'volume'
                }
                
                # Переименовываем только те колонки, которые есть
                df = df.rename(columns={k: v for k, v in rename_map.items() if k in df.columns})
                
                # Добавляем отсутствующие колонки со значением None
                for col in ['date', 'open', 'high', 'low', 'close', 'volume']:
                    if col not in df.columns:
                        df[col] = None
                
                # Сохраняем в БД только нужные колонки
                save_df = df[['date', 'open', 'high', 'low', 'close', 'volume']].copy()
                self.db.save_price_history(secid, save_df)
                
                return df
            
            return pd.DataFrame()
    
    async def get_current_price(self, secid: str) -> Optional[float]:
        """
        Получение текущей цены бумаги
        
        Args:
            secid: Тикер бумаги
        
        Returns:
            Текущая цена или None
        """
        url = f"{self.base_url}/engines/stock/markets/shares/boards/TQBR/securities/{secid}.json"
        
        params = {
            "marketdata.columns": "LAST,BID,OFFER,UPDATETIME"
        }
        
        async with aiohttp.ClientSession() as session:
            iss = aiomoex.ISSClient(session, url, params)
            data = await iss.get()
            
            if data and "marketdata" in data and len(data["marketdata"]) > 0:
                return data["marketdata"][0].get("LAST")
            
            return None
    
    async def get_price_change(self, secid: str, days: int = 14) -> float:
        """
        Получение изменения цены за указанный период
        
        Args:
            secid: тикер
            days: количество дней назад (по умолчанию 14 - 2 недели)
        
        Returns:
            Изменение цены в процентах (например, -8.5 означает падение на 8.5%)
        """
        try:
            # Получаем текущую цену
            current_price = await self.get_current_price(secid)
            if not current_price:
                return None
            
            # Получаем историю
            from datetime import datetime, timedelta
            end_date = datetime.now()
            start_date = end_date - timedelta(days=days+5)  # Берем с запасом
            
            history = await self.get_price_history(
                secid, 
                start_date.strftime('%Y-%m-%d'),
                end_date.strftime('%Y-%m-%d')
            )
            
            if history.empty or 'close' not in history.columns:
                return None
            
            # Фильтруем и сортируем
            history = history.dropna(subset=['close'])
            history = history.sort_index()
            
            if len(history) < 2:
                return None
            
            # Берем цену примерно days дней назад
            target_idx = min(days, len(history) - 1)
            old_price = history['close'].iloc[-target_idx-1] if target_idx < len(history) else history['close'].iloc[0]
            
            # Рассчитываем изменение
            change_pct = ((current_price - old_price) / old_price) * 100
            
            return round(change_pct, 2)
            
        except Exception as e:
            print(f"Ошибка расчета изменения цены для {secid}: {e}")
            return None
    
    async def get_dividends(self, secid: str) -> pd.DataFrame:
        """
        Получение истории дивидендов
        
        Args:
            secid: Тикер бумаги
        
        Returns:
            DataFrame с дивидендами
        """
        url = f"{self.base_url}/securities/{secid}/dividends.json"
        
        async with aiohttp.ClientSession() as session:
            iss = aiomoex.ISSClient(session, url)
            data = await iss.get()
            
            if data and "dividends" in data:
                return pd.DataFrame(data["dividends"])
            
            return pd.DataFrame()
    
    async def get_bonds_list(self) -> pd.DataFrame:
        """Получение списка облигаций"""
        return await self.get_securities_list(market="bonds")
    
    async def search_security(self, query: str) -> List[Dict]:
        """
        Поиск ценной бумаги по названию или тикеру
        
        Args:
            query: Поисковый запрос
        
        Returns:
            Список найденных бумаг
        """
        url = f"{self.base_url}/securities.json"
        params = {
            "q": query,
            "limit": 10
        }
        
        async with aiohttp.ClientSession() as session:
            iss = aiomoex.ISSClient(session, url, params)
            data = await iss.get()
            
            if data and "securities" in data:
                return data["securities"]
            
            return []


def run_async(coro):
    """Вспомогательная функция для запуска асинхронного кода"""
    return asyncio.run(coro)


# === ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ ===

async def example_usage():
    """Примеры работы с API"""
    db = Database()
    client = MoexClient(db)
    
    # 1. Поиск бумаги
    print("=== Поиск Сбербанка ===")
    results = await client.search_security("SBER")
    print(f"Найдено результатов: {len(results)}")
    
    # 2. Информация о бумаге
    print("\n=== Информация о SBER ===")
    info = await client.get_security_info("SBER")
    print(f"Название: {info.get('SHORTNAME')}")
    print(f"Полное название: {info.get('NAME')}")
    
    # 3. Исторические данные
    print("\n=== Исторические данные SBER (последний год) ===")
    history = await client.get_historical_data("SBER")
    print(history.tail())
    print(f"\nВсего записей: {len(history)}")
    
    # 4. Текущая цена
    print("\n=== Текущая цена SBER ===")
    price = await client.get_current_price("SBER")
    print(f"Цена: {price} руб.")
    
    # 5. Дивиденды
    print("\n=== Дивиденды SBER ===")
    dividends = await client.get_dividends("SBER")
    if not dividends.empty:
        print(dividends.tail())
    
    # 6. Список акций
    print("\n=== Список популярных акций ===")
    shares = await client.get_securities_list()
    print(shares.head(10))
    
    db.close()


if __name__ == "__main__":
    # Запуск примера
    asyncio.run(example_usage())
