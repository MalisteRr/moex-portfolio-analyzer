"""
Модуль 2: Конструктор портфеля
Создает диверсифицированный портфель с заданным уровнем риска
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
from database import Database
from moex_client import MoexClient


class PortfolioBuilder:
    """Конструктор инвестиционного портфеля"""
    
    # Предустановленные распределения по профилям риска
    RISK_PROFILES = {
        "консервативный": {
            "description": "Минимальный риск, стабильный доход",
            "expected_return": 8.0,  # % годовых
            "volatility": 10.0,       # %
            "allocation": {
                "ОФЗ": 50,
                "Корпоративные облигации": 30,
                "Российские акции": 15,
                "Золото": 5
            },
            "rebalance_frequency": "полугодие"
        },
        "умеренный": {
            "description": "Баланс риска и доходности",
            "expected_return": 12.0,
            "volatility": 18.0,
            "allocation": {
                "Российские акции": 40,
                "Корпоративные облигации": 30,
                "ОФЗ": 20,
                "ETF": 7,
                "Золото": 3
            },
            "rebalance_frequency": "квартал"
        },
        "агрессивный": {
            "description": "Высокий риск, максимальная доходность",
            "expected_return": 18.0,
            "volatility": 30.0,
            "allocation": {
                "Российские акции": 70,
                "ETF": 15,
                "Корпоративные облигации": 10,
                "Золото": 5
            },
            "rebalance_frequency": "месяц"
        }
    }
    
    # Рекомендации по конкретным бумагам (топ по секторам)
    RECOMMENDED_SECURITIES = {
        "Российские акции": {
            "Финансы": ["SBER", "VTBR", "TCSG"],
            "Энергетика": ["GAZP", "LKOH", "ROSN"],
            "Металлы": ["GMKN", "NLMK", "MAGN"],
            "Потребительский сектор": ["MGNT", "FIVE", "FIXP"],
            "Технологии": ["YNDX", "VKCO", "OZON"]
        },
        "ОФЗ": ["SU26238RMFS4", "SU26240RMFS9"],  # Примеры ОФЗ
        "Корпоративные облигации": ["RU000A105EE5", "RU000A1068X3"],
        "ETF": ["SBMX", "TMOS", "SBSP"],  # ETF на индексы
        "Золото": ["GLDRUB_TOM"]  # Золото в рублях
    }
    
    def __init__(self, db: Database, moex_client: MoexClient):
        self.db = db
        self.moex_client = moex_client
    
    def create_portfolio(self, 
                        name: str,
                        risk_level: str,
                        target_years: int,
                        initial_capital: float = None,
                        custom_allocation: Dict[str, float] = None) -> int:
        """
        Создание нового портфеля
        
        Args:
            name: Название портфеля
            risk_level: Уровень риска (консервативный/умеренный/агрессивный)
            target_years: Инвестиционный горизонт (лет)
            initial_capital: Начальный капитал (опционально)
            custom_allocation: Кастомное распределение активов (опционально)
        
        Returns:
            ID созданного портфеля
        """
        if risk_level not in self.RISK_PROFILES:
            raise ValueError(f"Неверный уровень риска. Доступны: {list(self.RISK_PROFILES.keys())}")
        
        profile = self.RISK_PROFILES[risk_level]
        
        # Создаем портфель в БД
        portfolio_id = self.db.create_portfolio(
            name=name,
            description=profile["description"],
            risk_level=risk_level,
            target_years=target_years
        )
        
        # Устанавливаем распределение активов
        allocation = custom_allocation or profile["allocation"]
        self.db.set_portfolio_allocation(portfolio_id, allocation)
        
        # Если указан начальный капитал, добавляем как первое пополнение
        if initial_capital:
            self.db.add_contribution(portfolio_id, initial_capital)
        
        return portfolio_id
    
    def get_portfolio_summary(self, portfolio_id: int) -> Dict:
        """
        Получение сводки по портфелю
        
        Args:
            portfolio_id: ID портфеля
        
        Returns:
            Словарь с детальной информацией
        """
        portfolio = self.db.get_portfolio(portfolio_id)
        if not portfolio:
            raise ValueError(f"Портфель с ID {portfolio_id} не найден")
        
        allocation = self.db.get_portfolio_allocation(portfolio_id)
        positions = self.db.get_portfolio_positions(portfolio_id)
        contributions = self.db.get_contributions(portfolio_id)
        
        profile = self.RISK_PROFILES.get(portfolio['risk_level'], {})
        
        summary = {
            "portfolio": portfolio,
            "risk_profile": profile,
            "target_allocation": allocation.to_dict('records'),
            "positions": positions.to_dict('records') if not positions.empty else [],
            "total_contributions": contributions['amount'].sum() if not contributions.empty else 0,
            "contributions_history": contributions.to_dict('records') if not contributions.empty else []
        }
        
        return summary
    
    def generate_recommendations(self, 
                                portfolio_id: int,
                                total_amount: float) -> pd.DataFrame:
        """
        Генерация рекомендаций по покупке бумаг
        
        Args:
            portfolio_id: ID портфеля
            total_amount: Сумма для инвестирования (руб)
        
        Returns:
            DataFrame с рекомендациями
        """
        allocation = self.db.get_portfolio_allocation(portfolio_id)
        
        recommendations = []
        
        for _, row in allocation.iterrows():
            asset_class = row['asset_class']
            target_pct = row['target_percentage']
            amount = total_amount * (target_pct / 100)
            
            rec = {
                "asset_class": asset_class,
                "target_percentage": target_pct,
                "amount_to_invest": round(amount, 2),
                "recommended_securities": []
            }
            
            # Получаем рекомендованные бумаги для данного класса
            if asset_class in self.RECOMMENDED_SECURITIES:
                securities = self.RECOMMENDED_SECURITIES[asset_class]
                
                if isinstance(securities, dict):
                    # Для акций распределяем по секторам
                    for sector, tickers in securities.items():
                        rec["recommended_securities"].extend(tickers[:2])  # Топ-2 из каждого сектора
                else:
                    rec["recommended_securities"] = securities
            
            recommendations.append(rec)
        
        return pd.DataFrame(recommendations)
    
    def print_portfolio_summary(self, portfolio_id: int):
        """Красивый вывод информации о портфеле"""
        summary = self.get_portfolio_summary(portfolio_id)
        
        portfolio = summary['portfolio']
        profile = summary['risk_profile']
        
        print(f"\n{'='*60}")
        print(f"  ПОРТФЕЛЬ: {portfolio['name']}")
        print(f"{'='*60}\n")
        
        print(f"📋 ПАРАМЕТРЫ:")
        print(f"  • Описание: {portfolio['description']}")
        print(f"  • Уровень риска: {portfolio['risk_level'].upper()}")
        print(f"  • Горизонт инвестирования: {portfolio['target_years']} лет")
        print(f"  • Создан: {portfolio['created_at']}")
        
        if profile:
            print(f"\n📊 ПРОФИЛЬ РИСКА:")
            print(f"  • Ожидаемая доходность: {profile['expected_return']}% годовых")
            print(f"  • Волатильность: {profile['volatility']}%")
            print(f"  • Ребалансировка: каждый {profile['rebalance_frequency']}")
        
        print(f"\n🎯 ЦЕЛЕВОЕ РАСПРЕДЕЛЕНИЕ АКТИВОВ:")
        for alloc in summary['target_allocation']:
            print(f"  • {alloc['asset_class']}: {alloc['target_percentage']}%")
        
        total = summary['total_contributions']
        if total > 0:
            print(f"\n💰 ФИНАНСЫ:")
            print(f"  • Всего внесено: {total:,.2f} ₽")
            print(f"  • Количество пополнений: {len(summary['contributions_history'])}")
        
        if summary['positions']:
            print(f"\n📈 ТЕКУЩИЕ ПОЗИЦИИ:")
            for pos in summary['positions']:
                print(f"  • {pos['shortname']} ({pos['secid']}): {pos['shares']} шт. по {pos['avg_price']} ₽")
        
        print(f"\n{'='*60}\n")
    
    def print_recommendations(self, portfolio_id: int, amount: float):
        """Вывод рекомендаций по покупке"""
        recommendations = self.generate_recommendations(portfolio_id, amount)
        
        print(f"\n💡 РЕКОМЕНДАЦИИ ПО ИНВЕСТИРОВАНИЮ {amount:,.0f} ₽")
        print(f"{'='*60}\n")
        
        for _, rec in recommendations.iterrows():
            print(f"🎯 {rec['asset_class']} ({rec['target_percentage']}%)")
            print(f"   Сумма: {rec['amount_to_invest']:,.2f} ₽")
            
            if rec['recommended_securities']:
                print(f"   Рекомендуемые бумаги:")
                for sec in rec['recommended_securities']:
                    print(f"     • {sec}")
            
            print()
        
        print(f"{'='*60}\n")
    
    def compare_risk_profiles(self):
        """Сравнение профилей риска"""
        print(f"\n{'='*60}")
        print(f"  СРАВНЕНИЕ ПРОФИЛЕЙ РИСКА")
        print(f"{'='*60}\n")
        
        comparison_data = []
        
        for risk_level, profile in self.RISK_PROFILES.items():
            comparison_data.append({
                "Профиль": risk_level.upper(),
                "Описание": profile["description"],
                "Доходность": f"{profile['expected_return']}%",
                "Риск": f"{profile['volatility']}%",
                "Акции": f"{profile['allocation'].get('Российские акции', 0)}%",
                "Облигации": f"{profile['allocation'].get('ОФЗ', 0) + profile['allocation'].get('Корпоративные облигации', 0)}%"
            })
        
        df = pd.DataFrame(comparison_data)
        print(df.to_string(index=False))
        print(f"\n{'='*60}\n")


# === ПРИМЕР ИСПОЛЬЗОВАНИЯ ===

def main():
    """Пример создания портфелей"""
    db = Database()
    moex_client = MoexClient(db)
    builder = PortfolioBuilder(db, moex_client)
    
    # 1. Сравнение профилей
    builder.compare_risk_profiles()
    
    # 2. Создание консервативного портфеля
    print("Создаем консервативный портфель...")
    portfolio_id = builder.create_portfolio(
        name="Пенсионные накопления",
        risk_level="консервативный",
        target_years=20,
        initial_capital=500000
    )
    
    builder.print_portfolio_summary(portfolio_id)
    
    # 3. Рекомендации по инвестированию
    builder.print_recommendations(portfolio_id, 100000)
    
    # 4. Создание агрессивного портфеля
    print("Создаем агрессивный портфель...")
    aggressive_id = builder.create_portfolio(
        name="Рост капитала",
        risk_level="агрессивный",
        target_years=10,
        initial_capital=1000000
    )
    
    builder.print_portfolio_summary(aggressive_id)
    builder.print_recommendations(aggressive_id, 200000)
    
    # 5. Список всех портфелей
    print("\n📂 ВСЕ ПОРТФЕЛИ:")
    portfolios = db.list_portfolios()
    for p in portfolios:
        print(f"  • #{p['id']}: {p['name']} ({p['risk_level']})")
    
    db.close()


if __name__ == "__main__":
    main()
