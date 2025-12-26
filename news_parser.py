"""
Модуль для парсинга новостей о компаниях
"""

import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import re


class NewsParser:
    """Парсер новостей из разных источников"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        # Словари для анализа тональности
        self.positive_keywords = [
            'рост', 'прибыль', 'увеличение', 'успех', 'дивиденды', 
            'рекорд', 'достижение', 'развитие', 'расширение', 'победа',
            'выручка', 'доход', 'подъем', 'восстановление', 'укрепление',
            'позитив', 'улучшение', 'повышение', 'сделка', 'контракт'
        ]
        
        self.negative_keywords = [
            'падение', 'убыток', 'снижение', 'кризис', 'санкции',
            'проблема', 'риск', 'штраф', 'судебный', 'банкротство',
            'дефолт', 'потери', 'угроза', 'провал', 'скандал',
            'отток', 'сокращение', 'увольнение', 'закрытие', 'задержка'
        ]
    
    def get_company_name(self, ticker: str) -> str:
        """Получение полного названия компании по тикеру"""
        ticker_to_name = {
            'SBER': 'Сбербанк',
            'GAZP': 'Газпром',
            'LKOH': 'ЛУКОЙЛ',
            'YNDX': 'Яндекс',
            'GMKN': 'Норильский никель',
            'NVTK': 'Новатэк',
            'ROSN': 'Роснефть',
            'VTBR': 'ВТБ',
            'PLZL': 'Полюс',
            'TATN': 'Татнефть',
            'MGNT': 'Магнит',
            'AFLT': 'Аэрофлот',
            'ALRS': 'АЛРОСА',
            'MTSS': 'МТС',
            'SNGS': 'Сургутнефтегаз',
            'RUAL': 'РУСАЛ',
            'CHMF': 'Северсталь',
            'FEES': 'ФСК ЕЭС',
            'HYDR': 'РусГидро',
            'IRAO': 'Интер РАО',
            'PHOR': 'ФосАгро',
            'POLY': 'Polymetal',
            'AFKS': 'Система',
            'TRNFP': 'Транснефть',
            'PIKK': 'ПИК',
            'FIXP': 'Fix Price',
            'OZON': 'Ozon',
            'TCSG': 'TCS Group',
            'MDMG': 'MD Medical'
        }
        
        return ticker_to_name.get(ticker.upper(), ticker)
    
    def parse_finam_news(self, company_name: str, days: int = 7) -> List[Dict]:
        """Парсинг новостей с Финам"""
        news_list = []
        
        try:
            # RSS лента Финам
            url = 'https://www.finam.ru/analysis/conews/rsspoint/'
            feed = feedparser.parse(url)
            
            cutoff_date = datetime.now() - timedelta(days=days)
            
            for entry in feed.entries[:50]:  # Берем последние 50
                # Проверяем, упоминается ли компания
                title = entry.get('title', '').lower()
                summary = entry.get('summary', '').lower()
                
                if company_name.lower() in title or company_name.lower() in summary:
                    # Парсим дату
                    pub_date = None
                    if hasattr(entry, 'published_parsed'):
                        pub_date = datetime(*entry.published_parsed[:6])
                    
                    if pub_date and pub_date >= cutoff_date:
                        news_list.append({
                            'date': pub_date,
                            'title': entry.get('title', ''),
                            'summary': entry.get('summary', ''),
                            'link': entry.get('link', ''),
                            'source': 'Финам'
                        })
        except Exception as e:
            print(f"Ошибка парсинга Финам: {e}")
        
        return news_list
    
    def parse_moex_news(self, ticker: str, days: int = 7) -> List[Dict]:
        """Парсинг новостей с МосБиржи"""
        news_list = []
        
        try:
            # Новости эмитента на МосБирже
            url = f'https://www.moex.com/ru/issue/{ticker}/news/'
            
            response = requests.get(url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Ищем новости (структура может меняться)
                news_items = soup.find_all('div', class_='news-item')[:20]
                
                cutoff_date = datetime.now() - timedelta(days=days)
                
                for item in news_items:
                    try:
                        title_elem = item.find('a', class_='news-title')
                        date_elem = item.find('span', class_='news-date')
                        
                        if title_elem and date_elem:
                            title = title_elem.get_text(strip=True)
                            link = 'https://www.moex.com' + title_elem.get('href', '')
                            
                            # Парсим дату
                            date_str = date_elem.get_text(strip=True)
                            pub_date = datetime.strptime(date_str, '%d.%m.%Y')
                            
                            if pub_date >= cutoff_date:
                                news_list.append({
                                    'date': pub_date,
                                    'title': title,
                                    'summary': '',
                                    'link': link,
                                    'source': 'МосБиржа'
                                })
                    except:
                        continue
        except Exception as e:
            print(f"Ошибка парсинга МосБиржи: {e}")
        
        return news_list
    
    def search_rbc_news(self, company_name: str, days: int = 7) -> List[Dict]:
        """Поиск новостей на RBC"""
        news_list = []
        
        try:
            # Поиск на RBC
            search_url = f'https://www.rbc.ru/search/?query={company_name}'
            
            response = requests.get(search_url, headers=self.headers, timeout=10)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Ищем результаты поиска
                items = soup.find_all('div', class_='search-item')[:10]
                
                cutoff_date = datetime.now() - timedelta(days=days)
                
                for item in items:
                    try:
                        title_elem = item.find('a', class_='search-item__link')
                        date_elem = item.find('span', class_='search-item__date')
                        
                        if title_elem:
                            title = title_elem.get_text(strip=True)
                            link = title_elem.get('href', '')
                            
                            # Пытаемся парсить дату
                            pub_date = datetime.now()
                            if date_elem:
                                date_str = date_elem.get_text(strip=True)
                                # Обрабатываем разные форматы дат
                                # Может быть "сегодня", "вчера" или дата
                            
                            if pub_date >= cutoff_date:
                                news_list.append({
                                    'date': pub_date,
                                    'title': title,
                                    'summary': '',
                                    'link': link,
                                    'source': 'RBC'
                                })
                    except:
                        continue
        except Exception as e:
            print(f"Ошибка парсинга RBC: {e}")
        
        return news_list
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Анализ тональности текста
        
        Returns:
            {
                'sentiment': 'positive' | 'negative' | 'neutral',
                'score': float,  # -1 (негативная) до 1 (позитивная)
                'positive_count': int,
                'negative_count': int
            }
        """
        text_lower = text.lower()
        
        positive_count = sum(1 for word in self.positive_keywords if word in text_lower)
        negative_count = sum(1 for word in self.negative_keywords if word in text_lower)
        
        # Вычисляем score
        total = positive_count + negative_count
        if total == 0:
            score = 0
            sentiment = 'neutral'
        else:
            score = (positive_count - negative_count) / total
            
            if score > 0.2:
                sentiment = 'positive'
            elif score < -0.2:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
        
        return {
            'sentiment': sentiment,
            'score': score,
            'positive_count': positive_count,
            'negative_count': negative_count
        }
    
    def get_all_news(self, ticker: str, days: int = 7) -> List[Dict]:
        """
        Получение новостей из всех источников
        
        Args:
            ticker: тикер компании
            days: количество дней для поиска
        
        Returns:
            Список новостей с тональностью
        """
        company_name = self.get_company_name(ticker)
        
        all_news = []
        
        # Собираем из разных источников
        print(f"Парсинг новостей для {company_name} ({ticker})...")
        
        # Финам
        finam_news = self.parse_finam_news(company_name, days)
        all_news.extend(finam_news)
        print(f"  Финам: {len(finam_news)} новостей")
        
        # МосБиржа
        moex_news = self.parse_moex_news(ticker, days)
        all_news.extend(moex_news)
        print(f"  МосБиржа: {len(moex_news)} новостей")
        
        # RBC
        rbc_news = self.search_rbc_news(company_name, days)
        all_news.extend(rbc_news)
        print(f"  RBC: {len(rbc_news)} новостей")
        
        # Сортируем по дате
        all_news.sort(key=lambda x: x['date'], reverse=True)
        
        # Добавляем анализ тональности
        for news in all_news:
            text = f"{news['title']} {news['summary']}"
            sentiment_data = self.analyze_sentiment(text)
            news['sentiment'] = sentiment_data['sentiment']
            news['sentiment_score'] = sentiment_data['score']
        
        print(f"Всего найдено: {len(all_news)} новостей\n")
        
        return all_news
    
    def get_news_summary(self, news_list: List[Dict]) -> Dict:
        """
        Получение сводки по новостям
        
        Returns:
            {
                'total': int,
                'positive': int,
                'negative': int,
                'neutral': int,
                'avg_sentiment': float
            }
        """
        if not news_list:
            return {
                'total': 0,
                'positive': 0,
                'negative': 0,
                'neutral': 0,
                'avg_sentiment': 0
            }
        
        positive = sum(1 for n in news_list if n['sentiment'] == 'positive')
        negative = sum(1 for n in news_list if n['sentiment'] == 'negative')
        neutral = sum(1 for n in news_list if n['sentiment'] == 'neutral')
        
        avg_sentiment = sum(n['sentiment_score'] for n in news_list) / len(news_list)
        
        return {
            'total': len(news_list),
            'positive': positive,
            'negative': negative,
            'neutral': neutral,
            'avg_sentiment': avg_sentiment
        }


if __name__ == "__main__":
    # Тест
    parser = NewsParser()
    news = parser.get_all_news('SBER', days=7)
    
    print(f"\nНайдено {len(news)} новостей:")
    for n in news[:5]:
        sentiment_icon = "📈" if n['sentiment'] == 'positive' else "📉" if n['sentiment'] == 'negative' else "⚪"
        print(f"{sentiment_icon} {n['date'].strftime('%d.%m.%Y')} | {n['source']}")
        print(f"   {n['title'][:80]}")
        print()
