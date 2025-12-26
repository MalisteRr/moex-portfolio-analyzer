"""
Модуль 1: Упроститель финансовой отчетности
Анализирует финансовые показатели компаний с Мосбиржи
"""

import asyncio
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional
from moex_client import MoexClient
from database import Database


class FinancialReportAnalyzer:
    """Анализатор финансовых отчетов компаний"""
    
    def __init__(self, db: Database, moex_client: MoexClient):
        self.db = db
        self.moex_client = moex_client
    
    async def analyze_company(self, secid: str) -> Dict:
        """
        Комплексный анализ компании для инвестора
        
        Args:
            secid: Тикер компании (например, SBER, GAZP)
        
        Returns:
            Словарь с ключевыми выводами
        """
        print(f"\n{'='*60}")
        print(f"  АНАЛИЗ КОМПАНИИ: {secid}")
        print(f"{'='*60}\n")
        
        # 1. Базовая информация
        info = await self.moex_client.get_security_info(secid)
        
        analysis = {
            "secid": secid,
            "shortname": info.get("SHORTNAME", secid),
            "name": info.get("NAME"),
            "sector": info.get("SECTORNAME"),
            "analysis_date": datetime.now().strftime("%Y-%m-%d")
        }
        
        # 2. Цена и исторические данные
        current_price = await self.moex_client.get_current_price(secid)
        history = await self.moex_client.get_historical_data(
            secid,
            start_date=(datetime.now() - timedelta(days=730)).strftime('%Y-%m-%d')
        )
        
        if not history.empty:
            analysis["current_price"] = current_price
            
            # Безопасное получение максимумов/минимумов
            if 'high' in history.columns and history['high'].notna().any():
                analysis["price_52w_high"] = history['high'].max()
            
            if 'low' in history.columns and history['low'].notna().any():
                analysis["price_52w_low"] = history['low'].min()
            
            analysis["price_change_1y"] = self._calculate_price_change(history, 365)
            analysis["price_change_6m"] = self._calculate_price_change(history, 180)
            analysis["volatility"] = self._calculate_volatility(history)
        
        # 3. Дивиденды
        dividends = await self.moex_client.get_dividends(secid)
        if not dividends.empty:
            div_analysis = self._calculate_dividend_yield(dividends, current_price)
            if div_analysis:
                analysis["dividend_yield"] = div_analysis['yield']
                analysis["dividend_regularity"] = div_analysis['regularity']
                analysis["dividend_history"] = div_analysis['history']
                analysis["total_dividend_payments"] = div_analysis['total_payments']
                analysis["avg_dividend_payment"] = div_analysis['avg_payment']
                analysis["dividend_years_analyzed"] = div_analysis['years_analyzed']
        
        # 4. Финансовые показатели (из БД или расчетные)
        # Примечание: ISS MOEX не предоставляет детальную отчетность напрямую
        # Для реальных финансовых показателей нужно парсить отчеты или использовать другие API
        
        analysis["key_insights"] = self._generate_insights(analysis)
        
        return analysis
    
    def _calculate_price_change(self, history: pd.DataFrame, days: int) -> float:
        """Расчет изменения цены за период"""
        if len(history) < days or 'close' not in history.columns:
            return None
        
        recent_data = history.tail(days)
        if len(recent_data) < 2:
            return None
        
        # Отфильтровываем NaN
        close_values = recent_data['close'].dropna()
        if len(close_values) < 2:
            return None
        
        start_price = close_values.iloc[0]
        end_price = close_values.iloc[-1]
        
        if start_price and end_price and start_price > 0:
            return round(((end_price - start_price) / start_price) * 100, 2)
        
        return None
    
    def _calculate_volatility(self, history: pd.DataFrame) -> float:
        """Расчет волатильности (стандартное отклонение доходности)"""
        if len(history) < 2 or 'close' not in history.columns:
            return None
        
        history = history.copy()
        
        # Удаляем NaN из close
        history = history[history['close'].notna()]
        
        if len(history) < 2:
            return None
        
        history['returns'] = history['close'].pct_change()
        volatility = history['returns'].std() * np.sqrt(252) * 100  # Годовая волатильность
        
        if pd.isna(volatility):
            return None
        
        return round(volatility, 2)
    
    def _calculate_dividend_yield(self, dividends: pd.DataFrame, 
                                  current_price: float) -> Dict:
        """
        Расчет дивидендной доходности с глубоким анализом
        
        Returns:
            Словарь с yield, историей и анализом регулярности
        """
        if dividends.empty or not current_price:
            return None
        
        result = {
            'yield': None,
            'history': [],
            'regularity': None,
            'years_analyzed': 0,
            'total_payments': 0,
            'avg_payment': 0
        }
        
        # Фильтруем только завершенные выплаты (где есть дата закрытия реестра)
        if 'registryclosedate' in dividends.columns:
            dividends = dividends[dividends['registryclosedate'].notna()].copy()
        
        if dividends.empty:
            return None
        
        # Сортируем по дате
        dividends = dividends.sort_values('registryclosedate', ascending=False)
        
        # Берем последние 3 года
        from datetime import datetime, timedelta
        three_years_ago = datetime.now() - timedelta(days=3*365)
        
        if 'registryclosedate' in dividends.columns:
            try:
                dividends['date_parsed'] = pd.to_datetime(dividends['registryclosedate'])
                recent_divs = dividends[dividends['date_parsed'] >= three_years_ago]
            except:
                recent_divs = dividends.head(12)  # Последние 12 выплат
        else:
            recent_divs = dividends.head(12)
        
        if recent_divs.empty:
            return None
        
        # История выплат
        result['total_payments'] = len(recent_divs)
        
        if 'value' in recent_divs.columns:
            payments = recent_divs['value'].dropna()
            if not payments.empty:
                result['avg_payment'] = round(payments.mean(), 2)
                
                # Последние 5 выплат для истории
                for _, row in recent_divs.head(5).iterrows():
                    payment_info = {
                        'date': row.get('registryclosedate', 'N/A'),
                        'value': row.get('value', 0),
                        'currency': row.get('currencyid', 'RUB')
                    }
                    result['history'].append(payment_info)
        
        # Расчет годовой доходности (последние 4 выплаты)
        last_year_divs = recent_divs.head(4)
        if not last_year_divs.empty and 'value' in last_year_divs.columns:
            total_div = last_year_divs['value'].sum()
            
            if total_div > 0 and current_price > 0:
                # Проверка на адекватность: если доходность > 100%, возможно дивиденды в копейках
                raw_yield = (total_div / current_price) * 100
                
                # Если доходность явно неадекватная (>100%), пробуем поделить на 100
                if raw_yield > 100:
                    # Вероятно дивиденды в копейках, переводим в рубли
                    total_div_rubles = total_div / 100
                    corrected_yield = (total_div_rubles / current_price) * 100
                    
                    # Если после корректировки доходность адекватная (0.1-50%), используем её
                    if 0.1 <= corrected_yield <= 50:
                        result['yield'] = round(corrected_yield, 2)
                        # Корректируем также среднюю выплату
                        if result['avg_payment'] > 0:
                            result['avg_payment'] = round(result['avg_payment'] / 100, 2)
                        # Корректируем историю
                        for payment in result['history']:
                            if payment['value'] > 0:
                                payment['value'] = round(payment['value'] / 100, 2)
                    else:
                        # Даже после корректировки странно - оставляем как есть с пометкой
                        result['yield'] = round(raw_yield, 2)
                        result['yield_warning'] = '⚠️ Проверьте данные'
                else:
                    # Доходность адекватная, оставляем как есть
                    result['yield'] = round(raw_yield, 2)
        
        # Анализ регулярности выплат
        result['years_analyzed'] = min(3, len(recent_divs) / 2)  # Примерно 2 выплаты в год
        
        if result['total_payments'] >= 8:
            result['regularity'] = 'Регулярные (4+ выплат в год)'
        elif result['total_payments'] >= 4:
            result['regularity'] = 'Умеренные (2+ выплат в год)'
        elif result['total_payments'] >= 2:
            result['regularity'] = 'Редкие (1 выплата в год)'
        elif result['total_payments'] == 1:
            result['regularity'] = '⚠️ Единственная выплата за 3 года'
        else:
            result['regularity'] = 'Нет выплат'
        
        return result
    
    def _generate_insights(self, analysis: Dict) -> List[str]:
        """Генерация ключевых выводов для инвестора"""
        insights = []
        
        # Анализ динамики цены
        if analysis.get("price_change_1y"):
            change = analysis["price_change_1y"]
            if change > 20:
                insights.append(f"📈 Сильный рост за год: +{change}%")
            elif change < -20:
                insights.append(f"📉 Значительное падение за год: {change}%")
            else:
                insights.append(f"➡️ Умеренная динамика за год: {change:+.2f}%")
        
        # Анализ волатильности
        if analysis.get("volatility"):
            vol = analysis["volatility"]
            if vol < 20:
                insights.append(f"✅ Низкая волатильность: {vol}% (стабильная бумага)")
            elif vol > 40:
                insights.append(f"⚠️ Высокая волатильность: {vol}% (рискованная бумага)")
            else:
                insights.append(f"📊 Средняя волатильность: {vol}%")
        
        # Анализ дивидендов
        if analysis.get("dividend_yield"):
            div_yield = analysis["dividend_yield"]
            if div_yield > 7:
                insights.append(f"💰 Высокая дивидендная доходность: {div_yield}%")
            elif div_yield > 4:
                insights.append(f"💵 Средняя дивидендная доходность: {div_yield}%")
            else:
                insights.append(f"💸 Низкая дивидендная доходность: {div_yield}%")
        
        # Анализ текущей цены относительно годовых экстремумов
        if all(k in analysis for k in ["current_price", "price_52w_high", "price_52w_low"]):
            price = analysis["current_price"]
            high = analysis["price_52w_high"]
            low = analysis["price_52w_low"]
            
            if price and high and low and high > low:
                position = (price - low) / (high - low) * 100
                
                if position < 20:
                    insights.append(f"🔽 Цена близка к годовому минимуму (на {position:.1f}% от диапазона)")
                elif position > 80:
                    insights.append(f"🔼 Цена близка к годовому максимуму (на {position:.1f}% от диапазона)")
                else:
                    insights.append(f"📍 Цена в середине годового диапазона ({position:.1f}%)")
        
        return insights
    
    def print_report(self, analysis: Dict):
        """Красивый вывод отчета в консоль"""
        print(f"\n📊 КОМПАНИЯ: {analysis['name'] or analysis['shortname']}")
        print(f"🎯 Тикер: {analysis['secid']}")
        if analysis.get('sector'):
            print(f"🏭 Сектор: {analysis['sector']}")
        
        print(f"\n💵 ТЕКУЩАЯ ЦЕНА И ДИНАМИКА:")
        if analysis.get('current_price'):
            print(f"  • Текущая цена: {analysis['current_price']} ₽")
        
        if analysis.get('price_52w_high') and analysis.get('price_52w_low'):
            print(f"  • Годовой максимум: {analysis['price_52w_high']} ₽")
            print(f"  • Годовой минимум: {analysis['price_52w_low']} ₽")
        
        if analysis.get('price_change_1y') is not None:
            change = analysis['price_change_1y']
            symbol = "📈" if change > 0 else "📉"
            print(f"  • Изменение за год: {symbol} {change:+.2f}%")
        
        if analysis.get('price_change_6m') is not None:
            change = analysis['price_change_6m']
            symbol = "📈" if change > 0 else "📉"
            print(f"  • Изменение за 6 месяцев: {symbol} {change:+.2f}%")
        
        print(f"\n📊 РИСК И ВОЛАТИЛЬНОСТЬ:")
        if analysis.get('volatility'):
            print(f"  • Волатильность (годовая): {analysis['volatility']}%")
        
        print(f"\n💰 ДИВИДЕНДЫ:")
        if analysis.get('dividend_yield'):
            print(f"  • Дивидендная доходность: {analysis['dividend_yield']}%")
            if analysis.get('yield_warning'):
                print(f"    {analysis['yield_warning']}")
        
        if analysis.get('dividend_regularity'):
            print(f"  • Регулярность: {analysis['dividend_regularity']}")
        
        if analysis.get('total_dividend_payments'):
            print(f"  • Всего выплат за {analysis.get('dividend_years_analyzed', 3)} года: {analysis['total_dividend_payments']}")
        
        if analysis.get('avg_dividend_payment'):
            print(f"  • Средняя выплата: {analysis['avg_dividend_payment']} ₽")
        
        if analysis.get('dividend_history'):
            print(f"  • История выплат (последние 5):")
            for div in analysis['dividend_history']:
                print(f"    - {div.get('date', 'N/A')}: {div.get('value', 0)} {div.get('currency', 'RUB')}")
        
        print(f"\n🔍 КЛЮЧЕВЫЕ ВЫВОДЫ:")
        for insight in analysis.get('key_insights', []):
            print(f"  {insight}")
        
        print(f"\n{'='*60}\n")


# === ПРИМЕР ИСПОЛЬЗОВАНИЯ ===

async def main():
    """Пример анализа компаний"""
    db = Database()
    moex_client = MoexClient(db)
    analyzer = FinancialReportAnalyzer(db, moex_client)
    
    # Список популярных акций для анализа
    tickers = ["SBER", "GAZP", "LKOH", "YNDX"]
    
    for ticker in tickers:
        try:
            analysis = await analyzer.analyze_company(ticker)
            analyzer.print_report(analysis)
            
            # Небольшая задержка между запросами
            await asyncio.sleep(1)
            
        except Exception as e:
            print(f"Ошибка при анализе {ticker}: {e}")
    
    db.close()


if __name__ == "__main__":
    asyncio.run(main())
