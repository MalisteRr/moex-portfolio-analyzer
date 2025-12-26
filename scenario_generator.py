"""
Модуль 3: Генератор сценариев "Что если"
Моделирование роста портфеля с разными параметрами
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from database import Database


class ScenarioGenerator:
    """Генератор сценариев роста портфеля"""
    
    def __init__(self, db: Database):
        self.db = db
    
    def simulate_growth(self,
                       initial_capital: float,
                       years: int,
                       annual_return: float,
                       monthly_contribution: float = 0,
                       annual_volatility: float = 0,
                       num_simulations: int = 1000) -> Dict:
        """
        Моделирование роста портфеля методом Монте-Карло
        
        Args:
            initial_capital: Начальный капитал (₽)
            years: Период инвестирования (лет)
            annual_return: Ожидаемая доходность (% годовых)
            monthly_contribution: Ежемесячное пополнение (₽)
            annual_volatility: Волатильность (% годовых), 0 = без случайности
            num_simulations: Количество симуляций для Монте-Карло
        
        Returns:
            Словарь с результатами моделирования
        """
        months = years * 12
        monthly_return = annual_return / 100 / 12
        monthly_volatility = annual_volatility / 100 / np.sqrt(12)
        
        # Детерминированный сценарий (без случайности)
        deterministic = self._calculate_deterministic_growth(
            initial_capital, months, monthly_return, monthly_contribution
        )
        
        # Стохастические сценарии (с учетом волатильности)
        simulations = []
        if annual_volatility > 0:
            for _ in range(num_simulations):
                simulation = self._run_single_simulation(
                    initial_capital, months, monthly_return, 
                    monthly_volatility, monthly_contribution
                )
                simulations.append(simulation)
        
        # Статистика по симуляциям
        results = {
            "parameters": {
                "initial_capital": initial_capital,
                "years": years,
                "annual_return": annual_return,
                "monthly_contribution": monthly_contribution,
                "annual_volatility": annual_volatility
            },
            "deterministic": deterministic,
            "simulations": simulations,
            "statistics": self._calculate_statistics(simulations) if simulations else None
        }
        
        return results
    
    def _calculate_deterministic_growth(self, 
                                       initial: float,
                                       months: int,
                                       monthly_return: float,
                                       contribution: float) -> pd.DataFrame:
        """Расчет детерминированного роста (без случайности)"""
        data = []
        capital = initial
        total_invested = initial
        
        for month in range(months + 1):
            data.append({
                "month": month,
                "capital": capital,
                "invested": total_invested,
                "profit": capital - total_invested
            })
            
            # Добавляем пополнение и доходность
            if month < months:
                capital += contribution
                capital *= (1 + monthly_return)
                total_invested += contribution
        
        return pd.DataFrame(data)
    
    def _run_single_simulation(self,
                              initial: float,
                              months: int,
                              monthly_return: float,
                              monthly_volatility: float,
                              contribution: float) -> List[float]:
        """Одна симуляция методом Монте-Карло"""
        capital = initial
        path = [capital]
        
        for _ in range(months):
            # Случайная доходность (нормальное распределение)
            random_return = np.random.normal(monthly_return, monthly_volatility)
            
            capital += contribution
            capital *= (1 + random_return)
            capital = max(0, capital)  # Не может быть отрицательным
            
            path.append(capital)
        
        return path
    
    def _calculate_statistics(self, simulations: List[List[float]]) -> Dict:
        """Расчет статистики по симуляциям"""
        if not simulations:
            return None
        
        final_values = [sim[-1] for sim in simulations]
        
        # Перцентили
        percentiles = {
            10: np.percentile(final_values, 10),
            25: np.percentile(final_values, 25),
            50: np.percentile(final_values, 50),  # Медиана
            75: np.percentile(final_values, 75),
            90: np.percentile(final_values, 90)
        }
        
        # Вероятность потери капитала
        simulations_array = np.array(simulations)
        initial_capital = simulations_array[0, 0]
        
        losses = np.sum(simulations_array[:, -1] < initial_capital)
        probability_of_loss = (losses / len(simulations)) * 100
        
        return {
            "mean": np.mean(final_values),
            "median": percentiles[50],
            "std": np.std(final_values),
            "min": np.min(final_values),
            "max": np.max(final_values),
            "percentiles": percentiles,
            "probability_of_loss": probability_of_loss
        }
    
    def compare_scenarios(self,
                         initial_capital: float,
                         years: int,
                         scenarios: List[Dict]) -> pd.DataFrame:
        """
        Сравнение нескольких сценариев
        
        Args:
            initial_capital: Начальный капитал
            years: Период
            scenarios: Список словарей с параметрами сценариев
                      [{name, annual_return, monthly_contribution, volatility}]
        
        Returns:
            DataFrame со сравнением
        """
        comparison = []
        
        for scenario in scenarios:
            results = self.simulate_growth(
                initial_capital=initial_capital,
                years=years,
                annual_return=scenario['annual_return'],
                monthly_contribution=scenario.get('monthly_contribution', 0),
                annual_volatility=scenario.get('volatility', 0)
            )
            
            det = results['deterministic']
            stats = results['statistics']
            
            row = {
                "Сценарий": scenario['name'],
                "Доходность": f"{scenario['annual_return']}%",
                "Пополнение": f"{scenario.get('monthly_contribution', 0):,.0f} ₽/мес",
                "Итоговый капитал": f"{det.iloc[-1]['capital']:,.0f} ₽",
                "Вложено": f"{det.iloc[-1]['invested']:,.0f} ₽",
                "Прибыль": f"{det.iloc[-1]['profit']:,.0f} ₽"
            }
            
            if stats:
                row["Медиана (50%)"] = f"{stats['median']:,.0f} ₽"
                row["Пессимист. (10%)"] = f"{stats['percentiles'][10]:,.0f} ₽"
                row["Оптимист. (90%)"] = f"{stats['percentiles'][90]:,.0f} ₽"
            
            comparison.append(row)
        
        return pd.DataFrame(comparison)
    
    def calculate_required_contribution(self,
                                       initial_capital: float,
                                       target_capital: float,
                                       years: int,
                                       annual_return: float) -> float:
        """
        Обратная задача: какое пополнение нужно для достижения цели?
        
        Args:
            initial_capital: Начальный капитал
            target_capital: Целевой капитал
            years: Период
            annual_return: Доходность
        
        Returns:
            Требуемое ежемесячное пополнение
        """
        months = years * 12
        monthly_return = annual_return / 100 / 12
        
        # Формула аннуитета для достижения цели
        # FV = PV * (1+r)^n + PMT * [((1+r)^n - 1) / r]
        # Решаем для PMT
        
        future_value_of_initial = initial_capital * ((1 + monthly_return) ** months)
        remaining = target_capital - future_value_of_initial
        
        if remaining <= 0:
            return 0  # Цель достигается без пополнений
        
        annuity_factor = (((1 + monthly_return) ** months) - 1) / monthly_return
        monthly_contribution = remaining / annuity_factor
        
        return round(monthly_contribution, 2)
    
    def print_scenario_report(self, results: Dict):
        """Красивый вывод отчета по сценарию"""
        params = results['parameters']
        det = results['deterministic']
        stats = results['statistics']
        
        print(f"\n{'='*60}")
        print(f"  СЦЕНАРИЙ РОСТА ПОРТФЕЛЯ")
        print(f"{'='*60}\n")
        
        print(f"📊 ПАРАМЕТРЫ:")
        print(f"  • Начальный капитал: {params['initial_capital']:,.0f} ₽")
        print(f"  • Период инвестирования: {params['years']} лет")
        print(f"  • Ожидаемая доходность: {params['annual_return']}% годовых")
        print(f"  • Ежемесячное пополнение: {params['monthly_contribution']:,.0f} ₽")
        if params['annual_volatility'] > 0:
            print(f"  • Волатильность: {params['annual_volatility']}% годовых")
        
        final = det.iloc[-1]
        
        print(f"\n💰 ДЕТЕРМИНИРОВАННЫЙ ПРОГНОЗ:")
        print(f"  • Итоговый капитал: {final['capital']:,.0f} ₽")
        print(f"  • Всего вложено: {final['invested']:,.0f} ₽")
        print(f"  • Прибыль: {final['profit']:,.0f} ₽")
        print(f"  • Доходность: {(final['profit'] / final['invested'] * 100):.1f}%")
        
        if stats:
            print(f"\n📈 СТАТИСТИКА ПО 1000 СИМУЛЯЦИЯМ:")
            print(f"  • Среднее значение: {stats['mean']:,.0f} ₽")
            print(f"  • Медиана (50%): {stats['median']:,.0f} ₽")
            print(f"  • Стандартное отклонение: {stats['std']:,.0f} ₽")
            print(f"\n  📊 Перцентили:")
            print(f"     • 10% (пессимист.): {stats['percentiles'][10]:,.0f} ₽")
            print(f"     • 25%: {stats['percentiles'][25]:,.0f} ₽")
            print(f"     • 50% (медиана): {stats['percentiles'][50]:,.0f} ₽")
            print(f"     • 75%: {stats['percentiles'][75]:,.0f} ₽")
            print(f"     • 90% (оптимист.): {stats['percentiles'][90]:,.0f} ₽")
            print(f"\n  ⚠️ Вероятность потери капитала: {stats['probability_of_loss']:.2f}%")
        
        print(f"\n💡 ДИНАМИКА ПО ГОДАМ:")
        years_data = det[det['month'] % 12 == 0]
        for _, row in years_data.iterrows():
            year = int(row['month'] / 12)
            if year > 0:
                print(f"  Год {year:2d}: {row['capital']:12,.0f} ₽ "
                      f"(вложено: {row['invested']:10,.0f} ₽, "
                      f"прибыль: {row['profit']:10,.0f} ₽)")
        
        print(f"\n{'='*60}\n")
    
    def plot_scenario(self, results: Dict, save_path: str = None):
        """
        Визуализация сценария с графиком
        
        Args:
            results: Результаты моделирования
            save_path: Путь для сохранения графика
        """
        det = results['deterministic']
        simulations = results['statistics']
        
        plt.figure(figsize=(12, 7))
        
        # Детерминированный сценарий
        plt.plot(det['month'] / 12, det['capital'] / 1000000, 
                label='Ожидаемый сценарий', linewidth=2.5, color='#2E86AB')
        
        # Вложенный капитал
        plt.plot(det['month'] / 12, det['invested'] / 1000000,
                label='Вложено', linestyle='--', linewidth=2, color='#A23B72')
        
        # Если есть статистика
        if simulations:
            years = det['month'] / 12
            plt.fill_between(
                years,
                simulations['percentiles'][10] / 1000000,
                simulations['percentiles'][90] / 1000000,
                alpha=0.2,
                label='Диапазон 10%-90%',
                color='#F18F01'
            )
        
        plt.xlabel('Годы', fontsize=12)
        plt.ylabel('Капитал (млн ₽)', fontsize=12)
        plt.title('Прогноз роста портфеля', fontsize=14, fontweight='bold')
        plt.legend(fontsize=10)
        plt.grid(True, alpha=0.3)
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"График сохранен: {save_path}")
        else:
            plt.tight_layout()
            plt.show()
        
        plt.close()


# === ПРИМЕРЫ ИСПОЛЬЗОВАНИЯ ===

def main():
    """Примеры сценариев"""
    db = Database()
    generator = ScenarioGenerator(db)
    
    # Сценарий 1: Базовый
    print("\n🎯 СЦЕНАРИЙ 1: ДОЛГОСРОЧНЫЕ ИНВЕСТИЦИИ")
    results1 = generator.simulate_growth(
        initial_capital=500000,
        years=15,
        annual_return=12.0,
        monthly_contribution=20000,
        annual_volatility=15.0
    )
    generator.print_scenario_report(results1)
    
    # Сценарий 2: Агрессивный
    print("\n🎯 СЦЕНАРИЙ 2: АГРЕССИВНАЯ СТРАТЕГИЯ")
    results2 = generator.simulate_growth(
        initial_capital=1000000,
        years=10,
        annual_return=18.0,
        monthly_contribution=50000,
        annual_volatility=25.0
    )
    generator.print_scenario_report(results2)
    
    # Сценарий 3: Консервативный
    print("\n🎯 СЦЕНАРИЙ 3: КОНСЕРВАТИВНАЯ СТРАТЕГИЯ")
    results3 = generator.simulate_growth(
        initial_capital=300000,
        years=20,
        annual_return=8.0,
        monthly_contribution=15000,
        annual_volatility=8.0
    )
    generator.print_scenario_report(results3)
    
    # Сравнение сценариев
    print("\n📊 СРАВНЕНИЕ СЦЕНАРИЕВ")
    print("="*60)
    scenarios = [
        {"name": "Консервативный", "annual_return": 8.0, "monthly_contribution": 15000, "volatility": 8.0},
        {"name": "Умеренный", "annual_return": 12.0, "monthly_contribution": 20000, "volatility": 15.0},
        {"name": "Агрессивный", "annual_return": 18.0, "monthly_contribution": 25000, "volatility": 25.0}
    ]
    
    comparison = generator.compare_scenarios(
        initial_capital=500000,
        years=15,
        scenarios=scenarios
    )
    print(comparison.to_string(index=False))
    
    # Обратная задача
    print("\n\n🎯 ОБРАТНАЯ ЗАДАЧА: ДОСТИЖЕНИЕ ЦЕЛИ")
    print("="*60)
    target = 10000000  # 10 млн
    initial = 500000
    years = 15
    annual_return = 12.0
    
    required = generator.calculate_required_contribution(initial, target, years, annual_return)
    print(f"Цель: {target:,.0f} ₽")
    print(f"Начальный капитал: {initial:,.0f} ₽")
    print(f"Период: {years} лет")
    print(f"Доходность: {annual_return}% годовых")
    print(f"\n💡 Требуемое ежемесячное пополнение: {required:,.2f} ₽")
    
    db.close()


if __name__ == "__main__":
    main()
