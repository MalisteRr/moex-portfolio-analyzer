"""
Главный скрипт - Анализатор портфелей МосБиржи
Объединяет все три модуля в одном интерфейсе
"""

import asyncio
from database import Database
from moex_client import MoexClient
from financial_analyzer import FinancialReportAnalyzer
from portfolio_builder import PortfolioBuilder
from scenario_generator import ScenarioGenerator


class PortfolioAnalyzerApp:
    """Главное приложение"""
    
    def __init__(self):
        self.db = Database()
        self.moex_client = MoexClient(self.db)
        self.financial_analyzer = FinancialReportAnalyzer(self.db, self.moex_client)
        self.portfolio_builder = PortfolioBuilder(self.db, self.moex_client)
        self.scenario_generator = ScenarioGenerator(self.db)
    
    def show_menu(self):
        """Главное меню"""
        print("\n" + "="*60)
        print("  📊 АНАЛИЗАТОР ПОРТФЕЛЕЙ МОСКОВСКОЙ БИРЖИ")
        print("="*60)
        print("\n1️⃣  Анализ компании (финансовая отчетность)")
        print("2️⃣  Создать портфель (конструктор)")
        print("3️⃣  Сценарий роста портфеля (что если)")
        print("4️⃣  Просмотреть существующие портфели")
        print("5️⃣  Сравнить профили риска")
        print("0️⃣  Выход")
        print("\n" + "="*60)
    
    async def run(self):
        """Главный цикл приложения"""
        while True:
            self.show_menu()
            choice = input("\n👉 Выберите действие: ").strip()
            
            if choice == "1":
                await self.analyze_company_menu()
            elif choice == "2":
                self.create_portfolio_menu()
            elif choice == "3":
                self.scenario_menu()
            elif choice == "4":
                self.view_portfolios_menu()
            elif choice == "5":
                self.portfolio_builder.compare_risk_profiles()
            elif choice == "0":
                print("\n👋 До свидания!")
                break
            else:
                print("❌ Неверный выбор, попробуйте снова")
            
            input("\n⏸️  Нажмите Enter для продолжения...")
    
    async def analyze_company_menu(self):
        """Меню анализа компании"""
        print("\n📊 АНАЛИЗ КОМПАНИИ")
        print("-" * 60)
        
        secid = input("Введите тикер (например, SBER, GAZP, YNDX): ").strip().upper()
        
        if not secid:
            print("❌ Тикер не может быть пустым")
            return
        
        try:
            print(f"\n🔍 Анализирую {secid}...")
            analysis = await self.financial_analyzer.analyze_company(secid)
            self.financial_analyzer.print_report(analysis)
        except Exception as e:
            print(f"❌ Ошибка при анализе: {e}")
    
    def create_portfolio_menu(self):
        """Меню создания портфеля"""
        print("\n🎯 СОЗДАНИЕ ПОРТФЕЛЯ")
        print("-" * 60)
        
        name = input("Название портфеля: ").strip()
        if not name:
            print("❌ Название не может быть пустым")
            return
        
        print("\nДоступные профили риска:")
        print("  1. Консервативный (низкий риск, стабильный доход)")
        print("  2. Умеренный (баланс риска и доходности)")
        print("  3. Агрессивный (высокий риск, максимальная доходность)")
        
        risk_choice = input("\nВыберите профиль (1-3): ").strip()
        risk_map = {"1": "консервативный", "2": "умеренный", "3": "агрессивный"}
        
        if risk_choice not in risk_map:
            print("❌ Неверный выбор")
            return
        
        risk_level = risk_map[risk_choice]
        
        try:
            years = int(input("Горизонт инвестирования (лет): ").strip())
            initial_capital = float(input("Начальный капитал (₽, или 0): ").strip())
        except ValueError:
            print("❌ Неверный формат числа")
            return
        
        # Создаем портфель
        portfolio_id = self.portfolio_builder.create_portfolio(
            name=name,
            risk_level=risk_level,
            target_years=years,
            initial_capital=initial_capital if initial_capital > 0 else None
        )
        
        print(f"\n✅ Портфель создан с ID: {portfolio_id}")
        self.portfolio_builder.print_portfolio_summary(portfolio_id)
        
        # Предложить рекомендации
        if initial_capital > 0:
            show_rec = input("\n💡 Показать рекомендации по инвестированию? (y/n): ").strip().lower()
            if show_rec == 'y':
                self.portfolio_builder.print_recommendations(portfolio_id, initial_capital)
    
    def scenario_menu(self):
        """Меню сценариев роста"""
        print("\n🔮 СЦЕНАРИЙ РОСТА ПОРТФЕЛЯ")
        print("-" * 60)
        
        try:
            initial_capital = float(input("Начальный капитал (₽): ").strip())
            years = int(input("Период инвестирования (лет): ").strip())
            annual_return = float(input("Ожидаемая доходность (% годовых): ").strip())
            monthly_contribution = float(input("Ежемесячное пополнение (₽): ").strip())
            annual_volatility = float(input("Волатильность (% годовых, 0=без случайности): ").strip())
        except ValueError:
            print("❌ Неверный формат числа")
            return
        
        print("\n⏳ Моделирую сценарии...")
        
        results = self.scenario_generator.simulate_growth(
            initial_capital=initial_capital,
            years=years,
            annual_return=annual_return,
            monthly_contribution=monthly_contribution,
            annual_volatility=annual_volatility
        )
        
        self.scenario_generator.print_scenario_report(results)
    
    def view_portfolios_menu(self):
        """Меню просмотра портфелей"""
        print("\n📂 СУЩЕСТВУЮЩИЕ ПОРТФЕЛИ")
        print("-" * 60)
        
        portfolios = self.db.list_portfolios()
        
        if not portfolios:
            print("❌ Нет созданных портфелей")
            return
        
        for p in portfolios:
            print(f"\n  #{p['id']}: {p['name']}")
            print(f"    • Риск: {p['risk_level']}")
            print(f"    • Горизонт: {p['target_years']} лет")
            print(f"    • Создан: {p['created_at']}")
        
        portfolio_id = input("\n👉 Введите ID портфеля для просмотра (или Enter для выхода): ").strip()
        
        if portfolio_id:
            try:
                pid = int(portfolio_id)
                self.portfolio_builder.print_portfolio_summary(pid)
            except ValueError:
                print("❌ Неверный ID")
    
    def close(self):
        """Закрытие соединений"""
        self.db.close()


async def main():
    """Запуск приложения"""
    app = PortfolioAnalyzerApp()
    
    try:
        await app.run()
    finally:
        app.close()


if __name__ == "__main__":
    asyncio.run(main())
