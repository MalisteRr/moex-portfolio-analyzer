"""
GUI приложение для анализа портфелей МосБиржи
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import asyncio
import threading
from datetime import datetime
from database import Database
from moex_client import MoexClient
from financial_analyzer import FinancialReportAnalyzer
from portfolio_builder import PortfolioBuilder
from scenario_generator import ScenarioGenerator


class PortfolioAnalyzerGUI:
    """GUI приложение"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("📊 Анализатор портфелей МосБиржи")
        self.root.geometry("1100x850")
        
        # Инициализация компонентов БЕЗ создания подключения к БД
        # БД будет создана в рабочих потоках
        self.db = None
        self.moex_client = None
        self.financial_analyzer = None
        self.portfolio_builder = None
        self.scenario_generator = None
        
        # Настройка стиля
        self.setup_styles()
        
        # Создание интерфейса
        self.create_widgets()
    
    def setup_styles(self):
        """Настройка стилей"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Стиль для кнопок
        style.configure('TButton', font=('Arial', 10), padding=10)
        style.configure('Big.TButton', font=('Arial', 12, 'bold'), padding=15)
        
        # Стиль для лейблов
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        style.configure('Subtitle.TLabel', font=('Arial', 12))
    
    def get_components(self):
        """Получение или создание компонентов для текущего потока"""
        # Создаем новое подключение для текущего потока
        db = Database()
        moex_client = MoexClient(db)
        financial_analyzer = FinancialReportAnalyzer(db, moex_client)
        portfolio_builder = PortfolioBuilder(db, moex_client)
        scenario_generator = ScenarioGenerator(db)
        
        return db, moex_client, financial_analyzer, portfolio_builder, scenario_generator
    
    def create_widgets(self):
        """Создание виджетов"""
        
        # Заголовок
        header_frame = ttk.Frame(self.root, padding="10")
        header_frame.pack(fill=tk.X)
        
        title_label = ttk.Label(
            header_frame,
            text="📊 Анализатор портфелей Московской Биржи",
            style='Title.TLabel'
        )
        title_label.pack()
        
        # Создаем PanedWindow для разделения вкладок и результатов
        self.paned = ttk.PanedWindow(self.root, orient=tk.VERTICAL)
        self.paned.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Верхний контейнер - вкладки (меньше места)
        self.top_frame = ttk.Frame(self.paned)
        self.paned.add(self.top_frame, weight=1)
        
        # Основной контейнер с вкладками
        self.notebook = ttk.Notebook(self.top_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Вкладка 1: Анализ компании
        self.create_analysis_tab()
        
        # Вкладка 2: Конструктор портфеля
        self.create_portfolio_tab()
        
        # Вкладка 2.5: Мой портфель (ручное управление)
        self.create_my_portfolio_management_tab()
        
        # Вкладка 2.75: Пополнение и ребалансировка
        self.create_rebalance_tab()
        
        # Вкладка 3: Сценарии роста
        self.create_scenario_tab()
        
        # Вкладка 4: Мои портфели
        self.create_my_portfolios_tab()
        
        # Вкладка 5: Новости и аналитика
        self.create_news_tab()
        
        # Область вывода результатов
        self.create_output_area()
    
    def create_analysis_tab(self):
        """Вкладка анализа компании"""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="📊 Анализ компании")
        
        # Заголовок
        ttk.Label(
            tab,
            text="Анализ финансовых показателей компании",
            style='Subtitle.TLabel'
        ).pack(pady=10)
        
        # Поле ввода тикера
        input_frame = ttk.Frame(tab)
        input_frame.pack(pady=20)
        
        ttk.Label(input_frame, text="Тикер:", font=('Arial', 11)).pack(side=tk.LEFT, padx=5)
        
        self.ticker_entry = ttk.Entry(input_frame, font=('Arial', 11), width=15)
        self.ticker_entry.pack(side=tk.LEFT, padx=5)
        self.ticker_entry.insert(0, "SBER")
        
        # Кнопка анализа
        analyze_btn = ttk.Button(
            input_frame,
            text="🔍 Анализировать",
            command=self.analyze_company,
            style='Big.TButton'
        )
        analyze_btn.pack(side=tk.LEFT, padx=10)
        
        # Популярные тикеры
        ttk.Label(tab, text="Популярные:", font=('Arial', 10)).pack(pady=5)
        
        popular_frame = ttk.Frame(tab)
        popular_frame.pack(pady=5)
        
        popular_tickers = ["SBER", "GAZP", "LKOH", "YNDX", "GMKN", "VTBR", "MGNT", "NVTK"]
        
        for ticker in popular_tickers:
            btn = ttk.Button(
                popular_frame,
                text=ticker,
                command=lambda t=ticker: self.quick_analyze(t),
                width=8
            )
            btn.pack(side=tk.LEFT, padx=3)
    
    def create_portfolio_tab(self):
        """Вкладка конструктора портфеля"""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="🎯 Конструктор портфеля")
        
        # Заголовок
        ttk.Label(
            tab,
            text="Создание диверсифицированного портфеля",
            style='Subtitle.TLabel'
        ).pack(pady=10)
        
        # Форма
        form_frame = ttk.Frame(tab)
        form_frame.pack(pady=20, fill=tk.BOTH, expand=True)
        
        # Название портфеля
        row = 0
        ttk.Label(form_frame, text="Название портфеля:", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.portfolio_name_entry = ttk.Entry(form_frame, font=('Arial', 10), width=30)
        self.portfolio_name_entry.grid(row=row, column=1, pady=5, padx=10)
        self.portfolio_name_entry.insert(0, "Мой портфель")
        
        # Профиль риска
        row += 1
        ttk.Label(form_frame, text="Профиль риска:", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.risk_level_var = tk.StringVar(value="умеренный")
        risk_combo = ttk.Combobox(
            form_frame,
            textvariable=self.risk_level_var,
            values=["консервативный", "умеренный", "агрессивный", "кастомный"],
            state="readonly",
            font=('Arial', 10),
            width=28
        )
        risk_combo.grid(row=row, column=1, pady=5, padx=10)
        
        # Описание профиля
        row += 1
        self.risk_description = tk.StringVar(value="Баланс риска и доходности (12% годовых)")
        ttk.Label(
            form_frame,
            textvariable=self.risk_description,
            font=('Arial', 9),
            foreground='gray'
        ).grid(row=row, column=1, sticky=tk.W, padx=10)
        
        risk_combo.bind('<<ComboboxSelected>>', self.update_risk_description)
        
        # Кастомные параметры (появляются при выборе "кастомный")
        self.custom_frame = ttk.Frame(form_frame)
        
        # Ожидаемая доходность
        ttk.Label(self.custom_frame, text="Ожидаемая доходность (%):", font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.custom_return_spinbox = ttk.Spinbox(self.custom_frame, from_=0, to=50, increment=0.5, font=('Arial', 10), width=26)
        self.custom_return_spinbox.set(10.0)
        self.custom_return_spinbox.grid(row=0, column=1, pady=5, padx=10)
        
        # Волатильность
        ttk.Label(self.custom_frame, text="Волатильность (%):", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.custom_volatility_spinbox = ttk.Spinbox(self.custom_frame, from_=0, to=100, increment=1, font=('Arial', 10), width=26)
        self.custom_volatility_spinbox.set(15.0)
        self.custom_volatility_spinbox.grid(row=1, column=1, pady=5, padx=10)
        
        # Описание портфеля
        ttk.Label(self.custom_frame, text="Описание:", font=('Arial', 10)).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.custom_description_entry = ttk.Entry(self.custom_frame, font=('Arial', 10), width=28)
        self.custom_description_entry.grid(row=2, column=1, pady=5, padx=10)
        self.custom_description_entry.insert(0, "Кастомный портфель")
        
        # Изначально скрыты
        # self.custom_frame будет показан/скрыт через grid/grid_remove
        
        # Горизонт инвестирования
        row += 2
        ttk.Label(form_frame, text="Горизонт (лет):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.years_spinbox = ttk.Spinbox(form_frame, from_=1, to=50, font=('Arial', 10), width=28)
        self.years_spinbox.set(15)
        self.years_spinbox.grid(row=row, column=1, pady=5, padx=10)
        
        # Начальный капитал
        row += 1
        ttk.Label(form_frame, text="Начальный капитал (₽):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.initial_capital_entry = ttk.Entry(form_frame, font=('Arial', 10), width=30)
        self.initial_capital_entry.grid(row=row, column=1, pady=5, padx=10)
        self.initial_capital_entry.insert(0, "500000")
        
        # Строка для вставки custom_frame (между описанием и горизонтом)
        self.custom_frame_row = 4  # После описания профиля
        
        # Кнопка создания
        row += 1
        create_btn = ttk.Button(
            form_frame,
            text="🎯 Создать портфель",
            command=self.create_portfolio,
            style='Big.TButton'
        )
        create_btn.grid(row=row, column=0, columnspan=2, pady=20)
        
        # Кнопка сравнения профилей
        compare_btn = ttk.Button(
            form_frame,
            text="📊 Сравнить профили риска",
            command=self.compare_risk_profiles
        )
        compare_btn.grid(row=row+1, column=0, columnspan=2, pady=5)
        
        # Сохраняем form_frame для использования в update_risk_description
        self.portfolio_form_frame = form_frame
    
    def create_my_portfolio_management_tab(self):
        """Вкладка управления своим портфелем"""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="💼 Управление портфелем")
        
        # Заголовок
        ttk.Label(
            tab,
            text="Добавьте свои позиции и анализируйте портфель",
            style='Subtitle.TLabel'
        ).pack(pady=10)
        
        # Разделение на две части
        top_frame = ttk.Frame(tab)
        top_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Левая часть - добавление позиции
        left_frame = ttk.LabelFrame(top_frame, text="Добавить позицию", padding="15")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Выбор портфеля
        row = 0
        ttk.Label(left_frame, text="Портфель:", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        
        self.manage_portfolio_var = tk.StringVar()
        self.manage_portfolio_combo = ttk.Combobox(
            left_frame,
            textvariable=self.manage_portfolio_var,
            state="readonly",
            font=('Arial', 10),
            width=25
        )
        self.manage_portfolio_combo.grid(row=row, column=1, pady=5, padx=10)
        
        refresh_portfolios_btn = ttk.Button(
            left_frame,
            text="🔄",
            command=self.load_portfolios_for_management,
            width=3
        )
        refresh_portfolios_btn.grid(row=row, column=2, pady=5)
        
        # Тикер
        row += 1
        ttk.Label(left_frame, text="Тикер:", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.position_ticker_entry = ttk.Entry(left_frame, font=('Arial', 10), width=27)
        self.position_ticker_entry.grid(row=row, column=1, columnspan=2, pady=5, padx=10)
        
        # Количество
        row += 1
        ttk.Label(left_frame, text="Количество (шт):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.position_quantity_entry = ttk.Entry(left_frame, font=('Arial', 10), width=27)
        self.position_quantity_entry.grid(row=row, column=1, columnspan=2, pady=5, padx=10)
        
        # Средняя цена покупки
        row += 1
        ttk.Label(left_frame, text="Цена покупки (₽):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.position_price_entry = ttk.Entry(left_frame, font=('Arial', 10), width=27)
        self.position_price_entry.grid(row=row, column=1, columnspan=2, pady=5, padx=10)
        
        # Дата покупки (опционально)
        row += 1
        ttk.Label(left_frame, text="Дата покупки:", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.position_date_entry = ttk.Entry(left_frame, font=('Arial', 10), width=27)
        self.position_date_entry.grid(row=row, column=1, columnspan=2, pady=5, padx=10)
        self.position_date_entry.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        # Кнопка добавления
        row += 1
        add_position_btn = ttk.Button(
            left_frame,
            text="➕ Добавить позицию",
            command=self.add_position_to_portfolio,
            style='Big.TButton'
        )
        add_position_btn.grid(row=row, column=0, columnspan=3, pady=15)
        
        # Правая часть - список позиций
        right_frame = ttk.LabelFrame(top_frame, text="Текущие позиции", padding="15")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)
        
        # Список позиций
        self.positions_listbox = tk.Listbox(
            right_frame,
            font=('Consolas', 9),
            height=12
        )
        self.positions_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Кнопки управления
        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(pady=10)
        
        ttk.Button(
            btn_frame,
            text="🔄 Обновить",
            command=self.refresh_positions
        ).pack(side=tk.LEFT, padx=3)
        
        ttk.Button(
            btn_frame,
            text="🗑️ Удалить",
            command=self.delete_position
        ).pack(side=tk.LEFT, padx=3)
        
        # Кнопки анализа внизу
        analysis_frame = ttk.Frame(tab)
        analysis_frame.pack(pady=20)
        
        ttk.Button(
            analysis_frame,
            text="📊 Анализировать портфель",
            command=self.analyze_my_portfolio,
            style='Big.TButton'
        ).pack(side=tk.LEFT, padx=10)
        
        ttk.Button(
            analysis_frame,
            text="💰 Текущая стоимость",
            command=self.calculate_portfolio_value,
            style='Big.TButton'
        ).pack(side=tk.LEFT, padx=10)
        
        ttk.Button(
            analysis_frame,
            text="📈 Детальная аналитика",
            command=self.detailed_portfolio_analytics,
            style='Big.TButton'
        ).pack(side=tk.LEFT, padx=10)
        
        # Загружаем список портфелей
        self.load_portfolios_for_management()
    
    def create_rebalance_tab(self):
        """Вкладка пополнения и ребалансировки"""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="💰 Пополнение")
        
        # Заголовок
        ttk.Label(
            tab,
            text="Расчет распределения ежемесячного пополнения",
            style='Subtitle.TLabel'
        ).pack(pady=10)
        
        # Верхняя часть - выбор портфеля и суммы
        top_frame = ttk.Frame(tab)
        top_frame.pack(fill=tk.X, pady=10)
        
        # Портфель
        ttk.Label(top_frame, text="Портфель:", font=('Arial', 10)).grid(row=0, column=0, sticky=tk.W, padx=5, pady=5)
        self.rebalance_portfolio_var = tk.StringVar()
        self.rebalance_portfolio_combo = ttk.Combobox(
            top_frame,
            textvariable=self.rebalance_portfolio_var,
            state="readonly",
            font=('Arial', 10),
            width=30
        )
        self.rebalance_portfolio_combo.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Button(
            top_frame,
            text="🔄",
            command=self.load_portfolios_for_rebalance,
            width=3
        ).grid(row=0, column=2, padx=5)
        
        # Сумма пополнения
        ttk.Label(top_frame, text="Сумма пополнения (₽):", font=('Arial', 10)).grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        self.rebalance_amount_entry = ttk.Entry(top_frame, font=('Arial', 10), width=32)
        self.rebalance_amount_entry.grid(row=1, column=1, padx=5, pady=5)
        self.rebalance_amount_entry.insert(0, "20000")
        
        # Стратегия распределения
        ttk.Label(top_frame, text="Стратегия:", font=('Arial', 10)).grid(row=2, column=0, sticky=tk.W, padx=5, pady=5)
        self.rebalance_strategy_var = tk.StringVar(value="равномерно")
        strategy_combo = ttk.Combobox(
            top_frame,
            textvariable=self.rebalance_strategy_var,
            values=["равномерно", "по текущим долям", "ребалансировка к целевым", "ребалансировка + просадки", "кастомное"],
            state="readonly",
            font=('Arial', 10),
            width=30
        )
        strategy_combo.grid(row=2, column=1, padx=5, pady=5)
        
        # Средняя часть - выбор инструментов
        middle_frame = ttk.LabelFrame(tab, text="Выбор инструментов", padding="10")
        middle_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Список инструментов с чекбоксами
        list_frame = ttk.Frame(middle_frame)
        list_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        ttk.Label(list_frame, text="Позиции в портфеле:", font=('Arial', 10)).pack(pady=5)
        
        self.rebalance_instruments_listbox = tk.Listbox(
            list_frame,
            font=('Consolas', 10),
            height=8,
            selectmode=tk.MULTIPLE
        )
        self.rebalance_instruments_listbox.pack(fill=tk.BOTH, expand=True)
        
        # Кнопки управления
        btn_frame = ttk.Frame(list_frame)
        btn_frame.pack(pady=5)
        
        ttk.Button(
            btn_frame,
            text="Выбрать все",
            command=self.select_all_instruments
        ).pack(side=tk.LEFT, padx=3)
        
        ttk.Button(
            btn_frame,
            text="Снять все",
            command=self.deselect_all_instruments
        ).pack(side=tk.LEFT, padx=3)
        
        # Правая часть - распределение
        right_frame = ttk.LabelFrame(middle_frame, text="Распределение", padding="10")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10)
        
        # Таблица распределения
        self.rebalance_distribution_text = scrolledtext.ScrolledText(
            right_frame,
            font=('Consolas', 9),
            height=8,
            width=40
        )
        self.rebalance_distribution_text.pack(fill=tk.BOTH, expand=True)
        
        # Нижняя часть - кнопки действий
        bottom_frame = ttk.Frame(tab)
        bottom_frame.pack(pady=10)
        
        ttk.Button(
            bottom_frame,
            text="🧮 Рассчитать распределение",
            command=self.calculate_rebalance,
            style='Big.TButton'
        ).pack(side=tk.LEFT, padx=10)
        
        ttk.Button(
            bottom_frame,
            text="✏️ Редактировать вручную",
            command=self.edit_distribution_manually,
            style='Big.TButton'
        ).pack(side=tk.LEFT, padx=10)
        
        # Загружаем портфели
        self.load_portfolios_for_rebalance()
    
    def create_scenario_tab(self):
        """Вкладка сценариев роста"""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="🔮 Сценарии роста")
        
        # Заголовок
        ttk.Label(
            tab,
            text='Моделирование роста портфеля "Что если"',
            style='Subtitle.TLabel'
        ).pack(pady=10)
        
        # Форма
        form_frame = ttk.Frame(tab)
        form_frame.pack(pady=20, fill=tk.BOTH, expand=True)
        
        # Начальный капитал
        row = 0
        ttk.Label(form_frame, text="Начальный капитал (₽):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.scenario_initial_entry = ttk.Entry(form_frame, font=('Arial', 10), width=20)
        self.scenario_initial_entry.grid(row=row, column=1, pady=5, padx=10)
        self.scenario_initial_entry.insert(0, "500000")
        
        # Период
        row += 1
        ttk.Label(form_frame, text="Период (лет):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.scenario_years_spinbox = ttk.Spinbox(form_frame, from_=1, to=50, font=('Arial', 10), width=18)
        self.scenario_years_spinbox.set(15)
        self.scenario_years_spinbox.grid(row=row, column=1, pady=5, padx=10)
        
        # Доходность
        row += 1
        ttk.Label(form_frame, text="Доходность (% годовых):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.annual_return_spinbox = ttk.Spinbox(form_frame, from_=0, to=50, increment=0.5, font=('Arial', 10), width=18)
        self.annual_return_spinbox.set(12.0)
        self.annual_return_spinbox.grid(row=row, column=1, pady=5, padx=10)
        
        # Ежемесячное пополнение
        row += 1
        ttk.Label(form_frame, text="Пополнение (₽/мес):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.monthly_contrib_entry = ttk.Entry(form_frame, font=('Arial', 10), width=20)
        self.monthly_contrib_entry.grid(row=row, column=1, pady=5, padx=10)
        self.monthly_contrib_entry.insert(0, "20000")
        
        # Волатильность
        row += 1
        ttk.Label(form_frame, text="Волатильность (% годовых):", font=('Arial', 10)).grid(row=row, column=0, sticky=tk.W, pady=5)
        self.volatility_spinbox = ttk.Spinbox(form_frame, from_=0, to=50, increment=1, font=('Arial', 10), width=18)
        self.volatility_spinbox.set(15)
        self.volatility_spinbox.grid(row=row, column=1, pady=5, padx=10)
        
        ttk.Label(
            form_frame,
            text="(0 = без случайности)",
            font=('Arial', 9),
            foreground='gray'
        ).grid(row=row+1, column=1, sticky=tk.W, padx=10)
        
        # Кнопка моделирования
        row += 2
        simulate_btn = ttk.Button(
            form_frame,
            text="🔮 Смоделировать",
            command=self.simulate_scenario,
            style='Big.TButton'
        )
        simulate_btn.grid(row=row, column=0, columnspan=2, pady=20)
        
        # Пресеты
        row += 1
        ttk.Label(form_frame, text="Быстрые сценарии:", font=('Arial', 10)).grid(row=row, column=0, columnspan=2, pady=10)
        
        presets_frame = ttk.Frame(form_frame)
        presets_frame.grid(row=row+1, column=0, columnspan=2)
        
        presets = [
            ("Консервативный", 500000, 15, 8.0, 15000, 8),
            ("Умеренный", 500000, 15, 12.0, 20000, 15),
            ("Агрессивный", 1000000, 10, 18.0, 50000, 25)
        ]
        
        for name, initial, years, return_rate, monthly, vol in presets:
            btn = ttk.Button(
                presets_frame,
                text=name,
                command=lambda i=initial, y=years, r=return_rate, m=monthly, v=vol: 
                    self.load_preset(i, y, r, m, v)
            )
            btn.pack(side=tk.LEFT, padx=5)
    
    def create_my_portfolios_tab(self):
        """Вкладка с моими портфелями"""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="📂 Мои портфели")
        
        # Заголовок
        ttk.Label(
            tab,
            text="Список созданных портфелей",
            style='Subtitle.TLabel'
        ).pack(pady=10)
        
        # Кнопки управления
        btn_frame = ttk.Frame(tab)
        btn_frame.pack(pady=10)
        
        refresh_btn = ttk.Button(
            btn_frame,
            text="🔄 Обновить список",
            command=self.refresh_portfolios
        )
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        view_btn = ttk.Button(
            btn_frame,
            text="👁️ Просмотреть выбранный",
            command=self.view_selected_portfolio
        )
        view_btn.pack(side=tk.LEFT, padx=5)
        
        # Список портфелей
        list_frame = ttk.Frame(tab)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Listbox
        self.portfolios_listbox = tk.Listbox(
            list_frame,
            font=('Arial', 10),
            yscrollcommand=scrollbar.set,
            height=15
        )
        self.portfolios_listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.portfolios_listbox.yview)
        
        # Загружаем портфели при открытии
        self.refresh_portfolios()
    
    def create_output_area(self):
        """Область вывода результатов"""
        # Нижний контейнер - результаты (БОЛЬШЕ места)
        output_frame = ttk.LabelFrame(self.paned, text="📋 Результаты", padding="10")
        self.paned.add(output_frame, weight=3)  # Вес 3 = в 3 раза больше чем вкладки
        
        # Текстовая область с прокруткой
        self.output_text = scrolledtext.ScrolledText(
            output_frame,
            wrap=tk.WORD,
            font=('Consolas', 10),
            height=25
        )
        self.output_text.pack(fill=tk.BOTH, expand=True)
        
        # Кнопка очистки
        clear_btn = ttk.Button(
            output_frame,
            text="🗑️ Очистить",
            command=self.clear_output
        )
        clear_btn.pack(pady=5)
    
    def create_news_tab(self):
        """Вкладка новостей и аналитики"""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="📰 Новости")
        
        # Заголовок
        ttk.Label(
            tab,
            text="Новости и аналитика по компаниям",
            style='Subtitle.TLabel'
        ).pack(pady=10)
        
        # Верхняя панель - выбор тикера
        top_frame = ttk.Frame(tab)
        top_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(top_frame, text="Тикер:", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        self.news_ticker_entry = ttk.Entry(top_frame, font=('Arial', 10), width=15)
        self.news_ticker_entry.pack(side=tk.LEFT, padx=5)
        self.news_ticker_entry.bind('<Return>', lambda e: self.search_news())  # Enter для поиска
        
        ttk.Label(top_frame, text="Период (дней):", font=('Arial', 10)).pack(side=tk.LEFT, padx=5)
        self.news_days_spinbox = ttk.Spinbox(top_frame, from_=1, to=30, font=('Arial', 10), width=10)
        self.news_days_spinbox.set(7)
        self.news_days_spinbox.pack(side=tk.LEFT, padx=5)
        self.news_days_spinbox.bind('<Return>', lambda e: self.search_news())  # Enter для поиска
        
        ttk.Button(
            top_frame,
            text="🔍 Найти новости",
            command=self.search_news,
            style='Big.TButton'
        ).pack(side=tk.LEFT, padx=10)
        
        # Статистика новостей
        stats_frame = ttk.LabelFrame(tab, text="📊 Статистика", padding="10")
        stats_frame.pack(fill=tk.X, pady=10)
        
        self.news_stats_label = ttk.Label(
            stats_frame,
            text="Введите тикер и нажмите 'Найти новости'",
            font=('Arial', 10),
            justify=tk.LEFT
        )
        self.news_stats_label.pack(fill=tk.X, pady=5)
        
        # Список новостей
        news_frame = ttk.LabelFrame(tab, text="📰 Новости", padding="10")
        news_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.news_text = scrolledtext.ScrolledText(
            news_frame,
            font=('Arial', 9),
            wrap=tk.WORD
        )
        self.news_text.pack(fill=tk.BOTH, expand=True)
        
        # Кнопки AI-анализа (опционально)
        ai_frame = ttk.LabelFrame(tab, text="🤖 AI-Анализ (опционально)", padding="10")
        ai_frame.pack(fill=tk.X, pady=10)
        
        self.ai_enabled_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            ai_frame,
            text="Включить AI-анализ (требует API ключ Anthropic)",
            variable=self.ai_enabled_var
        ).pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            ai_frame,
            text="🤖 Анализировать новости",
            command=self.ai_analyze_news
        ).pack(side=tk.LEFT, padx=10)
    
    # === ОБРАБОТЧИКИ СОБЫТИЙ ===
    
    def update_risk_description(self, event=None):
        """Обновление описания профиля риска"""
        descriptions = {
            "консервативный": "Минимальный риск, стабильный доход (8% годовых)",
            "умеренный": "Баланс риска и доходности (12% годовых)",
            "агрессивный": "Высокий риск, максимальная доходность (18% годовых)",
            "кастомный": "Свои параметры доходности и риска"
        }
        
        risk_level = self.risk_level_var.get()
        self.risk_description.set(descriptions.get(risk_level, ""))
        
        # Показываем/скрываем кастомные поля
        if risk_level == "кастомный":
            self.custom_frame.grid(row=self.custom_frame_row, column=0, columnspan=2, pady=10, sticky=tk.W)
        else:
            self.custom_frame.grid_remove()
    
    def quick_analyze(self, ticker):
        """Быстрый анализ по клику на тикер"""
        self.ticker_entry.delete(0, tk.END)
        self.ticker_entry.insert(0, ticker)
        self.analyze_company()
    
    def load_preset(self, initial, years, return_rate, monthly, vol):
        """Загрузка пресета для сценария"""
        self.scenario_initial_entry.delete(0, tk.END)
        self.scenario_initial_entry.insert(0, str(initial))
        
        self.scenario_years_spinbox.delete(0, tk.END)
        self.scenario_years_spinbox.insert(0, str(years))
        
        self.annual_return_spinbox.delete(0, tk.END)
        self.annual_return_spinbox.insert(0, str(return_rate))
        
        self.monthly_contrib_entry.delete(0, tk.END)
        self.monthly_contrib_entry.insert(0, str(monthly))
        
        self.volatility_spinbox.delete(0, tk.END)
        self.volatility_spinbox.insert(0, str(vol))
    
    def refresh_portfolios(self):
        """Обновление списка портфелей"""
        self.portfolios_listbox.delete(0, tk.END)
        
        try:
            # Создаем БД в главном потоке
            db = Database()
            portfolios = db.list_portfolios()
            db.close()
            
            if not portfolios:
                self.portfolios_listbox.insert(tk.END, "Нет созданных портфелей")
                return
            
            for p in portfolios:
                text = f"#{p['id']}: {p['name']} ({p['risk_level']}, {p['target_years']} лет)"
                self.portfolios_listbox.insert(tk.END, text)
        except Exception as e:
            self.portfolios_listbox.insert(tk.END, f"Ошибка: {e}")
    
    def view_selected_portfolio(self):
        """Просмотр выбранного портфеля"""
        selection = self.portfolios_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите портфель из списка")
            return
        
        text = self.portfolios_listbox.get(selection[0])
        
        # Извлекаем ID портфеля
        try:
            portfolio_id = int(text.split('#')[1].split(':')[0])
            self.view_portfolio(portfolio_id)
        except:
            messagebox.showerror("Ошибка", "Не удалось определить ID портфеля")
    
    def load_portfolios_for_management(self):
        """Загрузка списка портфелей для управления"""
        try:
            db = Database()
            portfolios = db.list_portfolios()
            db.close()
            
            if portfolios:
                portfolio_names = [f"#{p['id']}: {p['name']}" for p in portfolios]
                self.manage_portfolio_combo['values'] = portfolio_names
                
                if portfolio_names:
                    self.manage_portfolio_combo.current(0)
                    self.refresh_positions()
            else:
                self.manage_portfolio_combo['values'] = ["Создайте портфель сначала"]
                messagebox.showinfo("Информация", "Сначала создайте портфель во вкладке 'Конструктор портфеля'")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить портфели: {e}")
    
    def get_selected_portfolio_id(self):
        """Получение ID выбранного портфеля"""
        selected = self.manage_portfolio_var.get()
        if not selected or "Создайте" in selected:
            return None
        
        try:
            # Извлекаем ID из строки "#1: Название"
            portfolio_id = int(selected.split('#')[1].split(':')[0])
            return portfolio_id
        except:
            return None
    
    def add_position_to_portfolio(self):
        """Добавление позиции в портфель"""
        portfolio_id = self.get_selected_portfolio_id()
        
        if not portfolio_id:
            messagebox.showwarning("Предупреждение", "Выберите портфель")
            return
        
        ticker = self.position_ticker_entry.get().strip().upper()
        
        try:
            quantity = int(self.position_quantity_entry.get().strip())
            avg_price = float(self.position_price_entry.get().strip())
            purchase_date = self.position_date_entry.get().strip()
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат числа")
            return
        
        if not ticker:
            messagebox.showwarning("Предупреждение", "Введите тикер")
            return
        
        if quantity <= 0 or avg_price <= 0:
            messagebox.showwarning("Предупреждение", "Количество и цена должны быть больше 0")
            return
        
        try:
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            # Проверяем существование бумаги (опционально)
            # Сохраняем позицию
            db.add_portfolio_position(
                portfolio_id=portfolio_id,
                secid=ticker,
                shares=quantity,
                avg_price=avg_price,
                purchase_date=purchase_date
            )
            
            db.close()
            
            # Очищаем поля
            self.position_ticker_entry.delete(0, tk.END)
            self.position_quantity_entry.delete(0, tk.END)
            self.position_price_entry.delete(0, tk.END)
            
            # Обновляем список
            self.refresh_positions()
            
            messagebox.showinfo("Успех", f"Позиция {ticker} добавлена!")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось добавить позицию: {e}")
    
    def refresh_positions(self):
        """Обновление списка позиций"""
        portfolio_id = self.get_selected_portfolio_id()
        
        if not portfolio_id:
            return
        
        try:
            db = Database()
            positions = db.get_portfolio_positions(portfolio_id)
            db.close()
            
            self.positions_listbox.delete(0, tk.END)
            
            if positions.empty:
                self.positions_listbox.insert(tk.END, "Нет позиций")
                return
            
            for _, pos in positions.iterrows():
                text = f"{pos['secid']:8s} | {pos['shares']:5d} шт | {pos['avg_price']:8.2f} ₽"
                self.positions_listbox.insert(tk.END, text)
                
        except Exception as e:
            self.positions_listbox.delete(0, tk.END)
            self.positions_listbox.insert(tk.END, f"Ошибка: {e}")
    
    def delete_position(self):
        """Удаление выбранной позиции"""
        selection = self.positions_listbox.curselection()
        if not selection:
            messagebox.showwarning("Предупреждение", "Выберите позицию")
            return
        
        if not messagebox.askyesno("Подтверждение", "Удалить выбранную позицию?"):
            return
        
        portfolio_id = self.get_selected_portfolio_id()
        if not portfolio_id:
            return
        
        try:
            # Получаем тикер из выбранной строки
            text = self.positions_listbox.get(selection[0])
            ticker = text.split('|')[0].strip()
            
            # Удаляем из БД
            db = Database()
            cursor = db.conn.cursor()
            cursor.execute('''
                DELETE FROM portfolio_positions 
                WHERE portfolio_id = ? AND secid = ?
                LIMIT 1
            ''', (portfolio_id, ticker))
            db.conn.commit()
            db.close()
            
            self.refresh_positions()
            messagebox.showinfo("Успех", f"Позиция {ticker} удалена")
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось удалить позицию: {e}")
    
    def analyze_my_portfolio(self):
        """Анализ моего портфеля"""
        portfolio_id = self.get_selected_portfolio_id()
        
        if not portfolio_id:
            messagebox.showwarning("Предупреждение", "Выберите портфель")
            return
        
        self.clear_output()
        self.append_output("📊 АНАЛИЗ ПОРТФЕЛЯ\n")
        self.append_output("=" * 60 + "\n\n")
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=self.run_portfolio_analysis, args=(portfolio_id,))
        thread.start()
    
    def run_portfolio_analysis(self, portfolio_id):
        """Запуск анализа портфеля в отдельном потоке"""
        try:
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            # Получаем позиции
            positions = db.get_portfolio_positions(portfolio_id)
            
            if positions.empty:
                self.append_output("❌ Нет позиций в портфеле\n")
                db.close()
                return
            
            self.append_output(f"Найдено позиций: {len(positions)}\n\n")
            
            # Анализируем каждую позицию
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            for _, pos in positions.iterrows():
                self.append_output(f"🔍 Анализирую {pos['secid']}...\n")
                
                try:
                    analysis = loop.run_until_complete(
                        financial_analyzer.analyze_company(pos['secid'])
                    )
                    
                    # Краткий вывод
                    self.append_output(f"\n📊 {pos['secid']} - {analysis.get('shortname', '')}\n")
                    
                    if analysis.get('current_price'):
                        current_price = analysis['current_price']
                        purchase_price = pos['avg_price']
                        profit_pct = ((current_price - purchase_price) / purchase_price) * 100
                        
                        self.append_output(f"  • Куплено по: {purchase_price:.2f} ₽\n")
                        self.append_output(f"  • Текущая цена: {current_price:.2f} ₽\n")
                        
                        symbol = "📈" if profit_pct > 0 else "📉"
                        self.append_output(f"  • Изменение: {symbol} {profit_pct:+.2f}%\n")
                    
                    if analysis.get('price_change_1y'):
                        self.append_output(f"  • Динамика за год: {analysis['price_change_1y']:+.2f}%\n")
                    
                    if analysis.get('volatility'):
                        self.append_output(f"  • Волатильность: {analysis['volatility']}%\n")
                    
                    if analysis.get('dividend_yield'):
                        self.append_output(f"  • Дивдоходность: {analysis['dividend_yield']}%\n")
                    
                    self.append_output("\n")
                    
                except Exception as e:
                    self.append_output(f"  ❌ Ошибка: {e}\n\n")
            
            loop.close()
            db.close()
            
            self.append_output("=" * 60 + "\n")
            self.append_output("✅ Анализ завершен\n")
            
        except Exception as e:
            self.append_output(f"❌ Ошибка анализа: {e}\n")
    
    def calculate_portfolio_value(self):
        """Расчет текущей стоимости портфеля"""
        portfolio_id = self.get_selected_portfolio_id()
        
        if not portfolio_id:
            messagebox.showwarning("Предупреждение", "Выберите портфель")
            return
        
        self.clear_output()
        self.append_output("💰 ТЕКУЩАЯ СТОИМОСТЬ ПОРТФЕЛЯ\n")
        self.append_output("=" * 60 + "\n\n")
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=self.run_portfolio_valuation, args=(portfolio_id,))
        thread.start()
    
    def run_portfolio_valuation(self, portfolio_id):
        """Расчет стоимости в отдельном потоке"""
        try:
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            positions = db.get_portfolio_positions(portfolio_id)
            
            if positions.empty:
                self.append_output("❌ Нет позиций в портфеле\n")
                db.close()
                return
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            total_invested = 0
            total_current = 0
            
            for _, pos in positions.iterrows():
                invested = pos['shares'] * pos['avg_price']
                total_invested += invested
                
                try:
                    current_price = loop.run_until_complete(
                        moex_client.get_current_price(pos['secid'])
                    )
                    
                    if current_price:
                        current_value = pos['shares'] * current_price
                        total_current += current_value
                        profit = current_value - invested
                        profit_pct = (profit / invested) * 100
                        
                        symbol = "📈" if profit > 0 else "📉"
                        
                        self.append_output(f"{pos['secid']:8s} | {pos['shares']:5d} шт\n")
                        self.append_output(f"  Вложено: {invested:12,.2f} ₽\n")
                        self.append_output(f"  Сейчас:  {current_value:12,.2f} ₽\n")
                        self.append_output(f"  {symbol} {profit:+12,.2f} ₽ ({profit_pct:+.2f}%)\n\n")
                    else:
                        self.append_output(f"{pos['secid']:8s} | Цена недоступна\n\n")
                        total_current += invested  # Считаем по цене покупки
                        
                except Exception as e:
                    self.append_output(f"{pos['secid']:8s} | Ошибка: {e}\n\n")
                    total_current += invested
            
            loop.close()
            
            # Итоги
            total_profit = total_current - total_invested
            total_profit_pct = (total_profit / total_invested) * 100 if total_invested > 0 else 0
            
            self.append_output("=" * 60 + "\n")
            self.append_output(f"💼 ИТОГО:\n")
            self.append_output(f"  Вложено:        {total_invested:12,.2f} ₽\n")
            self.append_output(f"  Текущая стоимость: {total_current:12,.2f} ₽\n")
            
            symbol = "📈" if total_profit > 0 else "📉"
            self.append_output(f"  {symbol} Прибыль/убыток: {total_profit:+12,.2f} ₽ ({total_profit_pct:+.2f}%)\n")
            
            db.close()
            
        except Exception as e:
            self.append_output(f"❌ Ошибка: {e}\n")
    
    def load_portfolios_for_rebalance(self):
        """Загрузка портфелей для ребалансировки"""
        try:
            db = Database()
            portfolios = db.list_portfolios()
            db.close()
            
            if portfolios:
                portfolio_names = [f"#{p['id']}: {p['name']}" for p in portfolios]
                self.rebalance_portfolio_combo['values'] = portfolio_names
                
                if portfolio_names:
                    self.rebalance_portfolio_combo.current(0)
                    self.load_instruments_for_rebalance()
            else:
                self.rebalance_portfolio_combo['values'] = ["Создайте портфель сначала"]
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить портфели: {e}")
    
    def get_rebalance_portfolio_id(self):
        """Получение ID портфеля для ребалансировки"""
        selected = self.rebalance_portfolio_var.get()
        if not selected or "Создайте" in selected:
            return None
        
        try:
            portfolio_id = int(selected.split('#')[1].split(':')[0])
            return portfolio_id
        except:
            return None
    
    def load_instruments_for_rebalance(self):
        """Загрузка инструментов портфеля"""
        portfolio_id = self.get_rebalance_portfolio_id()
        
        if not portfolio_id:
            return
        
        try:
            db = Database()
            positions = db.get_portfolio_positions(portfolio_id)
            db.close()
            
            self.rebalance_instruments_listbox.delete(0, tk.END)
            
            if positions.empty:
                self.rebalance_instruments_listbox.insert(tk.END, "Нет позиций в портфеле")
                return
            
            for _, pos in positions.iterrows():
                text = f"{pos['secid']:8s} | {pos['shares']:5d} шт | {pos['avg_price']:8.2f} ₽"
                self.rebalance_instruments_listbox.insert(tk.END, text)
            
            # Автоматически выбираем все
            self.select_all_instruments()
                
        except Exception as e:
            self.rebalance_instruments_listbox.delete(0, tk.END)
            self.rebalance_instruments_listbox.insert(tk.END, f"Ошибка: {e}")
    
    def select_all_instruments(self):
        """Выбрать все инструменты"""
        self.rebalance_instruments_listbox.select_set(0, tk.END)
    
    def deselect_all_instruments(self):
        """Снять выбор со всех"""
        self.rebalance_instruments_listbox.select_clear(0, tk.END)
    
    def calculate_rebalance(self):
        """Расчет распределения пополнения"""
        portfolio_id = self.get_rebalance_portfolio_id()
        
        if not portfolio_id:
            messagebox.showwarning("Предупреждение", "Выберите портфель")
            return
        
        try:
            amount = float(self.rebalance_amount_entry.get().strip())
        except ValueError:
            messagebox.showerror("Ошибка", "Неверный формат суммы")
            return
        
        if amount <= 0:
            messagebox.showwarning("Предупреждение", "Сумма должна быть больше 0")
            return
        
        # Получаем выбранные инструменты
        selected_indices = self.rebalance_instruments_listbox.curselection()
        
        if not selected_indices:
            messagebox.showwarning("Предупреждение", "Выберите инструменты")
            return
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=self.run_rebalance_calculation, args=(portfolio_id, amount, selected_indices))
        thread.start()
    
    def run_rebalance_calculation(self, portfolio_id, amount, selected_indices):
        """Расчет в отдельном потоке"""
        try:
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            # Получаем позиции
            positions = db.get_portfolio_positions(portfolio_id)
            
            # Фильтруем выбранные
            selected_tickers = []
            for idx in selected_indices:
                text = self.rebalance_instruments_listbox.get(idx)
                ticker = text.split('|')[0].strip()
                selected_tickers.append(ticker)
            
            selected_positions = positions[positions['secid'].isin(selected_tickers)]
            
            if selected_positions.empty:
                self.rebalance_distribution_text.delete(1.0, tk.END)
                self.rebalance_distribution_text.insert(tk.END, "Нет выбранных позиций")
                db.close()
                return
            
            # Получаем текущие цены и изменения за 2 недели
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            distribution = []
            total_value = 0
            
            for _, pos in selected_positions.iterrows():
                current_price = loop.run_until_complete(
                    moex_client.get_current_price(pos['secid'])
                )
                
                # Получаем изменение цены за 2 недели
                price_change_2w = loop.run_until_complete(
                    moex_client.get_price_change(pos['secid'], days=14)
                )
                
                if current_price:
                    current_value = pos['shares'] * current_price
                    total_value += current_value
                    
                    distribution.append({
                        'ticker': pos['secid'],
                        'shares': pos['shares'],
                        'price': current_price,
                        'value': current_value,
                        'percent': 0,  # Рассчитаем позже
                        'price_change_2w': price_change_2w or 0,
                        'target_weight': pos.get('target_weight')  # Целевая доля из БД
                    })
            
            loop.close()
            
            # Рассчитываем текущие проценты
            for item in distribution:
                item['percent'] = (item['value'] / total_value * 100) if total_value > 0 else 0
            
            # Рассчитываем целевые доли (если не заданы)
            for item in distribution:
                if not item['target_weight']:
                    # Равные доли по умолчанию
                    item['target_weight'] = 100 / len(distribution)
            
            # Распределяем сумму по стратегии
            strategy = self.rebalance_strategy_var.get()
            
            if strategy == "равномерно":
                # Равномерно
                per_instrument = amount / len(distribution)
                for item in distribution:
                    item['add_amount'] = per_instrument
                    item['add_shares'] = int(per_instrument / item['price'])
            
            elif strategy == "по текущим долям":
                # По текущим долям
                for item in distribution:
                    item['add_amount'] = amount * (item['percent'] / 100)
                    item['add_shares'] = int(item['add_amount'] / item['price'])
            
            elif strategy == "ребалансировка к целевым":
                # Ребалансировка к целевым долям
                for item in distribution:
                    # Отклонение от целевой доли
                    deviation = item['target_weight'] - item['percent']
                    
                    # Базовое распределение: больше тем, кто ниже цели
                    if deviation > 0:
                        # Недовес - докупаем больше
                        weight_multiplier = 1.0 + (deviation / 100)
                    else:
                        # Перевес - докупаем меньше
                        weight_multiplier = max(0.3, 1.0 + (deviation / 100))
                    
                    base_amount = (amount / len(distribution))
                    item['add_amount'] = base_amount * weight_multiplier
                    item['add_shares'] = int(item['add_amount'] / item['price'])
                
                # Нормализуем чтобы сумма = amount
                total_allocated = sum(item['add_amount'] for item in distribution)
                if total_allocated > 0:
                    for item in distribution:
                        item['add_amount'] = (item['add_amount'] / total_allocated) * amount
                        item['add_shares'] = int(item['add_amount'] / item['price'])
            
            elif strategy == "ребалансировка + просадки":
                # Умная стратегия: ребалансировка + учет просадок
                for item in distribution:
                    # 1. Отклонение от целевой доли
                    deviation = item['target_weight'] - item['percent']
                    
                    # 2. Базовое распределение
                    if deviation > 0:
                        weight_multiplier = 1.0 + (deviation / 100)
                    else:
                        weight_multiplier = max(0.3, 1.0 + (deviation / 100))
                    
                    # 3. Корректировка на просадки (небольшая!)
                    dip_multiplier = 1.0
                    if item['price_change_2w'] < -10:
                        dip_multiplier = 1.3  # +30% если сильная просадка
                    elif item['price_change_2w'] < -5:
                        dip_multiplier = 1.2  # +20% если средняя просадка
                    elif item['price_change_2w'] > 10:
                        dip_multiplier = 0.8  # -20% если сильный рост
                    elif item['price_change_2w'] > 5:
                        dip_multiplier = 0.9  # -10% если средний рост
                    
                    # Комбинируем
                    base_amount = (amount / len(distribution))
                    item['add_amount'] = base_amount * weight_multiplier * dip_multiplier
                    item['add_shares'] = int(item['add_amount'] / item['price'])
                
                # Нормализуем
                total_allocated = sum(item['add_amount'] for item in distribution)
                if total_allocated > 0:
                    for item in distribution:
                        item['add_amount'] = (item['add_amount'] / total_allocated) * amount
                        item['add_shares'] = int(item['add_amount'] / item['price'])
                
                # Проверяем лимиты (15-50%)
                for item in distribution:
                    new_value = item['value'] + item['add_amount']
                    new_total = total_value + amount
                    new_percent = (new_value / new_total) * 100
                    
                    # Если превышает 50% - урезаем
                    if new_percent > 50:
                        max_amount = (0.50 * new_total) - item['value']
                        item['add_amount'] = max(0, max_amount)
                        item['add_shares'] = int(item['add_amount'] / item['price'])
            
            else:  # кастомное
                # Равномерно по умолчанию, потом можно редактировать
                per_instrument = amount / len(distribution)
                for item in distribution:
                    item['add_amount'] = per_instrument
                    item['add_shares'] = int(per_instrument / item['price'])
            
            # Форматируем вывод
            self.rebalance_distribution_text.delete(1.0, tk.END)
            self.rebalance_distribution_text.insert(tk.END, f"💰 РАСПРЕДЕЛЕНИЕ {amount:,.0f} ₽\n")
            self.rebalance_distribution_text.insert(tk.END, f"Стратегия: {strategy}\n")
            self.rebalance_distribution_text.insert(tk.END, "=" * 50 + "\n\n")
            
            total_allocated = 0
            total_shares = 0
            
            for item in distribution:
                # Индикатор просадки
                dip_icon = ""
                if item['price_change_2w'] < -10:
                    dip_icon = " 📉📉"
                elif item['price_change_2w'] < -5:
                    dip_icon = " 📉"
                elif item['price_change_2w'] > 10:
                    dip_icon = " 📈📈"
                elif item['price_change_2w'] > 5:
                    dip_icon = " 📈"
                
                self.rebalance_distribution_text.insert(tk.END, f"{item['ticker']:8s}{dip_icon}\n")
                self.rebalance_distribution_text.insert(tk.END, f"  Текущая доля: {item['percent']:6.2f}% (цель: {item['target_weight']:6.2f}%)\n")
                
                # Показываем изменение за 2 недели
                change_sign = "+" if item['price_change_2w'] >= 0 else ""
                self.rebalance_distribution_text.insert(tk.END, f"  За 2 недели: {change_sign}{item['price_change_2w']:.2f}%\n")
                
                self.rebalance_distribution_text.insert(tk.END, f"  Цена: {item['price']:10.2f} ₽\n")
                self.rebalance_distribution_text.insert(tk.END, f"  Докупить:\n")
                self.rebalance_distribution_text.insert(tk.END, f"    • {item['add_amount']:10,.2f} ₽\n")
                self.rebalance_distribution_text.insert(tk.END, f"    • {item['add_shares']:5d} шт\n")
                self.rebalance_distribution_text.insert(tk.END, f"    • {(item['add_amount']/amount*100):6.2f}% от суммы\n")
                
                # Новая доля после докупки
                new_value = item['value'] + item['add_amount']
                new_total = total_value + amount
                new_percent = (new_value / new_total) * 100
                self.rebalance_distribution_text.insert(tk.END, f"  → Новая доля: {new_percent:6.2f}%\n\n")
                
                total_allocated += item['add_amount']
                total_shares += item['add_shares']
            
            self.rebalance_distribution_text.insert(tk.END, "=" * 50 + "\n")
            self.rebalance_distribution_text.insert(tk.END, f"Всего: {total_allocated:,.2f} ₽\n")
            self.rebalance_distribution_text.insert(tk.END, f"Остаток: {(amount - total_allocated):,.2f} ₽\n")
            
            # Сохраняем для редактирования
            self.current_distribution = distribution
            self.current_rebalance_amount = amount
            
            db.close()
            
        except Exception as e:
            self.rebalance_distribution_text.delete(1.0, tk.END)
            self.rebalance_distribution_text.insert(tk.END, f"❌ Ошибка: {e}\n")
    
    def edit_distribution_manually(self):
        """Открыть окно для ручного редактирования"""
        if not hasattr(self, 'current_distribution') or not self.current_distribution:
            messagebox.showwarning("Предупреждение", "Сначала рассчитайте распределение")
            return
        
        # Создаем диалоговое окно
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Редактирование распределения")
        edit_window.geometry("600x400")
        
        ttk.Label(
            edit_window,
            text="Редактируйте количество акций или проценты",
            font=('Arial', 12, 'bold')
        ).pack(pady=10)
        
        # Фрейм с таблицей
        table_frame = ttk.Frame(edit_window)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Заголовки
        headers = ["Тикер", "Цена", "Количество (шт)", "Процент (%)"]
        for i, header in enumerate(headers):
            ttk.Label(table_frame, text=header, font=('Arial', 10, 'bold')).grid(row=0, column=i, padx=5, pady=5)
        
        # Поля для редактирования
        edit_entries = []
        
        for i, item in enumerate(self.current_distribution):
            row = i + 1
            
            # Тикер
            ttk.Label(table_frame, text=item['ticker']).grid(row=row, column=0, padx=5, pady=5)
            
            # Цена
            ttk.Label(table_frame, text=f"{item['price']:.2f} ₽").grid(row=row, column=1, padx=5, pady=5)
            
            # Количество (редактируемое)
            shares_var = tk.StringVar(value=str(item['add_shares']))
            shares_entry = ttk.Entry(table_frame, textvariable=shares_var, width=15)
            shares_entry.grid(row=row, column=2, padx=5, pady=5)
            
            # Процент (редактируемый)
            percent_var = tk.StringVar(value=f"{(item['add_amount']/self.current_rebalance_amount*100):.2f}")
            percent_entry = ttk.Entry(table_frame, textvariable=percent_var, width=15)
            percent_entry.grid(row=row, column=3, padx=5, pady=5)
            
            edit_entries.append({
                'item': item,
                'shares_var': shares_var,
                'percent_var': percent_var,
                'shares_entry': shares_entry,
                'percent_entry': percent_entry
            })
        
        # Функции синхронизации
        def on_shares_change(idx):
            entry = edit_entries[idx]
            try:
                new_shares = int(entry['shares_var'].get())
                new_amount = new_shares * entry['item']['price']
                new_percent = (new_amount / self.current_rebalance_amount) * 100
                entry['percent_var'].set(f"{new_percent:.2f}")
                entry['item']['add_shares'] = new_shares
                entry['item']['add_amount'] = new_amount
            except:
                pass
        
        def on_percent_change(idx):
            entry = edit_entries[idx]
            try:
                new_percent = float(entry['percent_var'].get())
                new_amount = (new_percent / 100) * self.current_rebalance_amount
                new_shares = int(new_amount / entry['item']['price'])
                entry['shares_var'].set(str(new_shares))
                entry['item']['add_shares'] = new_shares
                entry['item']['add_amount'] = new_amount
            except:
                pass
        
        # Привязываем события
        for i, entry in enumerate(edit_entries):
            entry['shares_entry'].bind('<FocusOut>', lambda e, idx=i: on_shares_change(idx))
            entry['percent_entry'].bind('<FocusOut>', lambda e, idx=i: on_percent_change(idx))
        
        # Кнопки
        btn_frame = ttk.Frame(edit_window)
        btn_frame.pack(pady=10)
        
        def apply_changes():
            # Обновляем вывод
            self.rebalance_distribution_text.delete(1.0, tk.END)
            self.rebalance_distribution_text.insert(tk.END, f"💰 РАСПРЕДЕЛЕНИЕ {self.current_rebalance_amount:,.0f} ₽\n")
            self.rebalance_distribution_text.insert(tk.END, "Стратегия: кастомное (отредактировано)\n")
            self.rebalance_distribution_text.insert(tk.END, "=" * 50 + "\n\n")
            
            total_allocated = 0
            
            for item in self.current_distribution:
                self.rebalance_distribution_text.insert(tk.END, f"{item['ticker']:8s}\n")
                self.rebalance_distribution_text.insert(tk.END, f"  Цена: {item['price']:10.2f} ₽\n")
                self.rebalance_distribution_text.insert(tk.END, f"  Докупить:\n")
                self.rebalance_distribution_text.insert(tk.END, f"    • {item['add_amount']:10,.2f} ₽\n")
                self.rebalance_distribution_text.insert(tk.END, f"    • {item['add_shares']:5d} шт\n")
                self.rebalance_distribution_text.insert(tk.END, f"    • {(item['add_amount']/self.current_rebalance_amount*100):6.2f}% от суммы\n\n")
                
                total_allocated += item['add_amount']
            
            self.rebalance_distribution_text.insert(tk.END, "=" * 50 + "\n")
            self.rebalance_distribution_text.insert(tk.END, f"Всего: {total_allocated:,.2f} ₽\n")
            self.rebalance_distribution_text.insert(tk.END, f"Остаток: {(self.current_rebalance_amount - total_allocated):,.2f} ₽\n")
            
            edit_window.destroy()
        
        ttk.Button(btn_frame, text="✅ Применить", command=apply_changes, style='Big.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="❌ Отмена", command=edit_window.destroy).pack(side=tk.LEFT, padx=10)
    
    def detailed_portfolio_analytics(self):
        """Детальная аналитика портфеля"""
        portfolio_id = self.get_selected_portfolio_id()
        
        if not portfolio_id:
            messagebox.showwarning("Предупреждение", "Выберите портфель")
            return
        
        self.clear_output()
        self.append_output("📊 ДЕТАЛЬНАЯ АНАЛИТИКА ПОРТФЕЛЯ\n")
        self.append_output("=" * 60 + "\n\n")
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=self.run_detailed_analytics, args=(portfolio_id,))
        thread.start()
    
    def run_detailed_analytics(self, portfolio_id):
        """Запуск детальной аналитики"""
        try:
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            positions = db.get_portfolio_positions(portfolio_id)
            
            if positions.empty:
                self.append_output("❌ Нет позиций в портфеле\n")
                db.close()
                return
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Собираем данные
            portfolio_data = []
            total_value = 0
            
            for _, pos in positions.iterrows():
                try:
                    current_price = loop.run_until_complete(moex_client.get_current_price(pos['secid']))
                    analysis = loop.run_until_complete(financial_analyzer.analyze_company(pos['secid']))
                    
                    if current_price:
                        current_value = pos['shares'] * current_price
                        total_value += current_value
                        
                        portfolio_data.append({
                            'ticker': pos['secid'],
                            'shares': pos['shares'],
                            'price': current_price,
                            'value': current_value,
                            'sector': analysis.get('sector') or 'Неизвестно',
                            'volatility': analysis.get('volatility') or 0,
                            'dividend_yield': analysis.get('dividend_yield') or 0,
                            'price_change_1y': analysis.get('price_change_1y') or 0
                        })
                except:
                    pass
            
            loop.close()
            
            if not portfolio_data:
                self.append_output("❌ Не удалось получить данные\n")
                db.close()
                return
            
            # Рассчитываем доли
            for item in portfolio_data:
                item['percent'] = (item['value'] / total_value * 100) if total_value > 0 else 0
            
            # 1. Распределение по инструментам
            self.append_output("💼 РАСПРЕДЕЛЕНИЕ ПО ИНСТРУМЕНТАМ:\n")
            for item in sorted(portfolio_data, key=lambda x: x['value'], reverse=True):
                self.append_output(f"  {item['ticker']:8s} | {item['percent']:6.2f}% | {item['value']:12,.0f} ₽\n")
            
            # 2. Диверсификация по секторам
            self.append_output(f"\n🏭 ДИВЕРСИФИКАЦИЯ ПО СЕКТОРАМ:\n")
            sectors = {}
            for item in portfolio_data:
                sector = item['sector'] or 'Неизвестно'  # Заменяем None на 'Неизвестно'
                if sector not in sectors:
                    sectors[sector] = 0
                sectors[sector] += item['value']
            
            for sector, value in sorted(sectors.items(), key=lambda x: x[1], reverse=True):
                percent = (value / total_value * 100) if total_value > 0 else 0
                self.append_output(f"  {sector:20s} | {percent:6.2f}% | {value:12,.0f} ₽\n")
            
            # 3. Средневзвешенные показатели
            self.append_output(f"\n📊 СРЕДНЕВЗВЕШЕННЫЕ ПОКАЗАТЕЛИ:\n")
            
            # Волатильность портфеля
            weighted_volatility = sum(item['volatility'] * item['percent'] / 100 for item in portfolio_data if item['volatility'])
            self.append_output(f"  • Волатильность портфеля: {weighted_volatility:.2f}%\n")
            
            # Дивдоходность портфеля
            weighted_dividend = sum(item['dividend_yield'] * item['percent'] / 100 for item in portfolio_data if item['dividend_yield'])
            self.append_output(f"  • Дивидендная доходность: {weighted_dividend:.2f}%\n")
            
            # Средняя доходность
            weighted_return = sum(item['price_change_1y'] * item['percent'] / 100 for item in portfolio_data if item['price_change_1y'])
            self.append_output(f"  • Средняя динамика за год: {weighted_return:+.2f}%\n")
            
            # 4. Концентрация рисков
            self.append_output(f"\n⚠️ КОНЦЕНТРАЦИЯ РИСКОВ:\n")
            top3_value = sum(item['value'] for item in sorted(portfolio_data, key=lambda x: x['value'], reverse=True)[:3])
            top3_percent = (top3_value / total_value * 100) if total_value > 0 else 0
            self.append_output(f"  • Топ-3 позиции: {top3_percent:.2f}% портфеля\n")
            
            if top3_percent > 60:
                self.append_output(f"    ⚠️ Высокая концентрация! Рекомендуется диверсифицировать\n")
            elif top3_percent > 40:
                self.append_output(f"    ⚙️ Умеренная концентрация\n")
            else:
                self.append_output(f"    ✅ Хорошая диверсификация\n")
            
            # 5. Итоги
            self.append_output(f"\n💰 ОБЩАЯ СТОИМОСТЬ: {total_value:,.0f} ₽\n")
            self.append_output(f"📈 Количество позиций: {len(portfolio_data)}\n")
            
            self.append_output("\n" + "=" * 60 + "\n")
            
            db.close()
            
        except Exception as e:
            self.append_output(f"❌ Ошибка: {e}\n")
    
    def search_news(self):
        """Поиск новостей по тикеру"""
        ticker = self.news_ticker_entry.get().strip().upper()
        
        if not ticker:
            messagebox.showwarning("Предупреждение", "Введите тикер")
            return
        
        try:
            days = int(self.news_days_spinbox.get())
        except:
            days = 7
        
        self.news_text.delete(1.0, tk.END)
        self.news_text.insert(tk.END, f"🔍 Поиск новостей для {ticker}...\n")
        
        # Запускаем в отдельном потоке
        thread = threading.Thread(target=self.run_news_search, args=(ticker, days))
        thread.start()
    
    def run_news_search(self, ticker, days):
        """Запуск поиска новостей в отдельном потоке"""
        try:
            from news_parser import NewsParser
            
            parser = NewsParser()
            news_list = parser.get_all_news(ticker, days)
            summary = parser.get_news_summary(news_list)
            
            # Сохраняем для AI-анализа
            self.current_news = news_list
            
            # Обновляем статистику
            stats_text = f"📊 Всего найдено: {summary['total']} новостей\n"
            stats_text += f"📈 Позитивных: {summary['positive']} | "
            stats_text += f"📉 Негативных: {summary['negative']} | "
            stats_text += f"⚪ Нейтральных: {summary['neutral']}\n"
            
            if summary['total'] > 0:
                avg_score = summary['avg_sentiment']
                overall = "📈 ПОЗИТИВНЫЙ" if avg_score > 0.1 else "📉 НЕГАТИВНЫЙ" if avg_score < -0.1 else "⚪ НЕЙТРАЛЬНЫЙ"
                stats_text += f"Общий настрой: {overall}"
            
            self.news_stats_label.config(text=stats_text)
            
            # Выводим новости
            self.news_text.delete(1.0, tk.END)
            
            if not news_list:
                self.news_text.insert(tk.END, f"❌ Новостей не найдено за последние {days} дней\n")
                self.news_text.insert(tk.END, "\nПопробуйте:\n")
                self.news_text.insert(tk.END, "• Увеличить период поиска\n")
                self.news_text.insert(tk.END, "• Проверить правильность тикера\n")
                return
            
            self.news_text.insert(tk.END, f"📰 НОВОСТИ {ticker} (последние {days} дней)\n")
            self.news_text.insert(tk.END, "=" * 60 + "\n\n")
            
            for news in news_list[:20]:  # Показываем первые 20
                # Иконка тональности
                if news['sentiment'] == 'positive':
                    icon = "📈"
                elif news['sentiment'] == 'negative':
                    icon = "📉"
                else:
                    icon = "⚪"
                
                # Дата и источник
                date_str = news['date'].strftime('%d.%m.%Y %H:%M')
                self.news_text.insert(tk.END, f"{icon} {date_str} | {news['source']}\n")
                
                # Заголовок
                self.news_text.insert(tk.END, f"{news['title']}\n")
                
                # Краткое содержание
                if news['summary']:
                    summary_short = news['summary'][:200] + "..." if len(news['summary']) > 200 else news['summary']
                    self.news_text.insert(tk.END, f"{summary_short}\n")
                
                # Ссылка
                self.news_text.insert(tk.END, f"🔗 {news['link']}\n")
                self.news_text.insert(tk.END, "-" * 60 + "\n\n")
            
            if len(news_list) > 20:
                self.news_text.insert(tk.END, f"\n... и еще {len(news_list) - 20} новостей\n")
            
        except Exception as e:
            self.news_text.delete(1.0, tk.END)
            self.news_text.insert(tk.END, f"❌ Ошибка поиска новостей: {e}\n")
            import traceback
            self.news_text.insert(tk.END, traceback.format_exc())
    
    def ai_analyze_news(self):
        """AI-анализ новостей через Anthropic API"""
        if not self.ai_enabled_var.get():
            messagebox.showinfo(
                "AI-анализ отключен",
                "Включите опцию 'Включить AI-анализ' и добавьте API ключ Anthropic"
            )
            return
        
        if not hasattr(self, 'current_news') or not self.current_news:
            messagebox.showwarning("Предупреждение", "Сначала найдите новости")
            return
        
        # TODO: Реализовать AI-анализ через Anthropic API
        messagebox.showinfo(
            "В разработке",
            "AI-анализ будет доступен в следующей версии.\n\n"
            "Для работы потребуется:\n"
            "• API ключ Anthropic\n"
            "• ~$0.02 за анализ\n\n"
            "Пока используйте локальный анализ тональности в результатах."
        )
    
    # === АСИНХРОННЫЕ ОПЕРАЦИИ ===
    
    def analyze_company(self):
        """Анализ компании"""
        ticker = self.ticker_entry.get().strip().upper()
        
        if not ticker:
            messagebox.showwarning("Предупреждение", "Введите тикер")
            return
        
        self.clear_output()
        self.append_output(f"🔍 Анализирую {ticker}...\n")
        
        # Запуск в отдельном потоке
        thread = threading.Thread(target=self.run_async_analysis, args=(ticker,))
        thread.start()
    
    def run_async_analysis(self, ticker):
        """Запуск асинхронного анализа"""
        try:
            # Создаем компоненты в текущем потоке
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            analysis = loop.run_until_complete(
                financial_analyzer.analyze_company(ticker)
            )
            
            # Форматируем результат
            output = self.format_analysis(analysis)
            self.append_output(output)
            
            # Закрываем БД
            db.close()
            
        except Exception as e:
            self.append_output(f"❌ Ошибка: {e}\n")
        finally:
            loop.close()
    
    def create_portfolio(self):
        """Создание портфеля"""
        try:
            name = self.portfolio_name_entry.get().strip()
            risk_level = self.risk_level_var.get()
            years = int(self.years_spinbox.get())
            initial_capital = float(self.initial_capital_entry.get().strip())
            
            if not name:
                messagebox.showwarning("Предупреждение", "Введите название портфеля")
                return
            
            self.clear_output()
            self.append_output(f"🎯 Создаю портфель '{name}'...\n")
            
            # Создаем компоненты в главном потоке
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            # Если выбран кастомный профиль, обрабатываем отдельно
            if risk_level == "кастомный":
                custom_return = float(self.custom_return_spinbox.get())
                custom_volatility = float(self.custom_volatility_spinbox.get())
                custom_description = self.custom_description_entry.get().strip()
                
                # Создаем портфель напрямую в БД с кастомными параметрами
                cursor = db.conn.cursor()
                cursor.execute('''
                    INSERT INTO portfolios (name, description, risk_level, target_years, created_at)
                    VALUES (?, ?, ?, ?, datetime('now'))
                ''', (
                    name,
                    f"{custom_description} (доходность: {custom_return}%, волатильность: {custom_volatility}%)",
                    "кастомный",
                    years
                ))
                
                portfolio_id = cursor.lastrowid
                
                # Добавляем начальное пополнение если указано
                if initial_capital > 0:
                    cursor.execute('''
                        INSERT INTO portfolio_contributions (portfolio_id, amount, contribution_date)
                        VALUES (?, ?, datetime('now'))
                    ''', (portfolio_id, initial_capital))
                
                db.conn.commit()
                
                self.append_output(f"✅ Кастомный портфель создан с ID: {portfolio_id}\n\n")
                self.append_output("=" * 60 + "\n")
                self.append_output(f"  📂 ПОРТФЕЛЬ: {name}\n")
                self.append_output("=" * 60 + "\n\n")
                self.append_output(f"📋 ПАРАМЕТРЫ:\n")
                self.append_output(f"  • Описание: {custom_description}\n")
                self.append_output(f"  • Уровень риска: КАСТОМНЫЙ\n")
                self.append_output(f"  • Горизонт: {years} лет\n\n")
                self.append_output(f"📊 ОЖИДАЕМЫЕ ПОКАЗАТЕЛИ:\n")
                self.append_output(f"  • Доходность: {custom_return}% годовых\n")
                self.append_output(f"  • Волатильность: {custom_volatility}%\n\n")
                
                if initial_capital > 0:
                    self.append_output(f"💰 НАЧАЛЬНЫЙ КАПИТАЛ:\n")
                    self.append_output(f"  • Внесено: {initial_capital:,.0f} ₽\n\n")
                
                self.append_output("💡 Добавьте свои позиции во вкладке 'Управление портфелем'\n")
                self.append_output("=" * 60 + "\n")
                
            else:
                # Стандартный профиль - используем portfolio_builder
                portfolio_id = portfolio_builder.create_portfolio(
                    name=name,
                    risk_level=risk_level,
                    target_years=years,
                    initial_capital=initial_capital if initial_capital > 0 else None
                )
                
                self.append_output(f"✅ Портфель создан с ID: {portfolio_id}\n\n")
                
                # Показываем детали
                summary = portfolio_builder.get_portfolio_summary(portfolio_id)
                output = self.format_portfolio(summary)
                self.append_output(output)
            
            # Закрываем БД
            db.close()
            
            # Обновляем список
            self.refresh_portfolios()
            
            messagebox.showinfo("Успех", f"Портфель '{name}' создан!")
            
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Неверный формат данных: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать портфель: {e}")
    
    def simulate_scenario(self):
        """Моделирование сценария"""
        try:
            initial = float(self.scenario_initial_entry.get().strip())
            years = int(self.scenario_years_spinbox.get())
            annual_return = float(self.annual_return_spinbox.get())
            monthly_contrib = float(self.monthly_contrib_entry.get().strip())
            volatility = float(self.volatility_spinbox.get())
            
            self.clear_output()
            self.append_output(f"🔮 Моделирую сценарий...\n")
            
            # Создаем компоненты в главном потоке
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            # Моделирование
            results = scenario_generator.simulate_growth(
                initial_capital=initial,
                years=years,
                annual_return=annual_return,
                monthly_contribution=monthly_contrib,
                annual_volatility=volatility
            )
            
            # Форматируем результат
            output = self.format_scenario(results)
            self.append_output(output)
            
            # Закрываем БД
            db.close()
            
        except ValueError as e:
            messagebox.showerror("Ошибка", f"Неверный формат данных: {e}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Ошибка моделирования: {e}")
    
    def view_portfolio(self, portfolio_id):
        """Просмотр портфеля"""
        try:
            self.clear_output()
            self.append_output(f"📂 Загружаю портфель #{portfolio_id}...\n\n")
            
            # Создаем компоненты в главном потоке
            db, moex_client, financial_analyzer, portfolio_builder, scenario_generator = self.get_components()
            
            summary = portfolio_builder.get_portfolio_summary(portfolio_id)
            output = self.format_portfolio(summary)
            self.append_output(output)
            
            # Закрываем БД
            db.close()
            
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить портфель: {e}")
    
    def compare_risk_profiles(self):
        """Сравнение профилей риска"""
        self.clear_output()
        self.append_output("📊 СРАВНЕНИЕ ПРОФИЛЕЙ РИСКА\n")
        self.append_output("=" * 60 + "\n\n")
        
        # Используем напрямую из класса, без БД
        from portfolio_builder import PortfolioBuilder
        profiles = PortfolioBuilder.RISK_PROFILES
        
        for risk_level, profile in profiles.items():
            self.append_output(f"🎯 {risk_level.upper()}\n")
            self.append_output(f"  • Описание: {profile['description']}\n")
            self.append_output(f"  • Доходность: {profile['expected_return']}% годовых\n")
            self.append_output(f"  • Волатильность: {profile['volatility']}%\n")
            self.append_output(f"  • Распределение:\n")
            
            for asset_class, pct in profile['allocation'].items():
                self.append_output(f"    - {asset_class}: {pct}%\n")
            
            self.append_output("\n")
    
    # === ФОРМАТИРОВАНИЕ ВЫВОДА ===
    
    def format_analysis(self, analysis):
        """Форматирование анализа компании"""
        output = []
        output.append("=" * 60 + "\n")
        output.append(f"  📊 {analysis.get('name', analysis['shortname'])}\n")
        output.append("=" * 60 + "\n\n")
        
        output.append(f"🎯 Тикер: {analysis['secid']}\n")
        if analysis.get('sector'):
            output.append(f"🏭 Сектор: {analysis['sector']}\n")
        
        output.append(f"\n💵 ТЕКУЩАЯ ЦЕНА И ДИНАМИКА:\n")
        if analysis.get('current_price'):
            output.append(f"  • Текущая цена: {analysis['current_price']} ₽\n")
        
        if analysis.get('price_52w_high'):
            output.append(f"  • Годовой максимум: {analysis['price_52w_high']:.2f} ₽\n")
        
        if analysis.get('price_52w_low'):
            output.append(f"  • Годовой минимум: {analysis['price_52w_low']:.2f} ₽\n")
        
        if analysis.get('price_change_1y') is not None:
            change = analysis['price_change_1y']
            symbol = "📈" if change > 0 else "📉"
            output.append(f"  • Изменение за год: {symbol} {change:+.2f}%\n")
        
        if analysis.get('price_change_6m') is not None:
            change = analysis['price_change_6m']
            symbol = "📈" if change > 0 else "📉"
            output.append(f"  • Изменение за 6 месяцев: {symbol} {change:+.2f}%\n")
        
        output.append(f"\n📊 РИСК И ВОЛАТИЛЬНОСТЬ:\n")
        if analysis.get('volatility'):
            output.append(f"  • Волатильность (годовая): {analysis['volatility']}%\n")
        
        output.append(f"\n💰 ДИВИДЕНДЫ:\n")
        if analysis.get('dividend_yield'):
            output.append(f"  • Дивидендная доходность: {analysis['dividend_yield']}%\n")
            if analysis.get('yield_warning'):
                output.append(f"    {analysis['yield_warning']}\n")
        
        if analysis.get('dividend_regularity'):
            output.append(f"  • Регулярность: {analysis['dividend_regularity']}\n")
        
        if analysis.get('total_dividend_payments'):
            years = analysis.get('dividend_years_analyzed', 3)
            output.append(f"  • Всего выплат за {years:.0f} года: {analysis['total_dividend_payments']}\n")
        
        if analysis.get('avg_dividend_payment'):
            output.append(f"  • Средняя выплата: {analysis['avg_dividend_payment']} ₽\n")
        
        if analysis.get('dividend_history'):
            output.append(f"  • История (последние 5):\n")
            for div in analysis['dividend_history']:
                output.append(f"    - {div.get('date', 'N/A')}: {div.get('value', 0)} {div.get('currency', 'RUB')}\n")
        
        output.append(f"\n🔍 КЛЮЧЕВЫЕ ВЫВОДЫ:\n")
        for insight in analysis.get('key_insights', []):
            output.append(f"  {insight}\n")
        
        output.append("\n" + "=" * 60 + "\n")
        
        return "".join(output)
    
    def format_portfolio(self, summary):
        """Форматирование информации о портфеле"""
        output = []
        portfolio = summary['portfolio']
        profile = summary.get('risk_profile', {})
        
        output.append("=" * 60 + "\n")
        output.append(f"  📂 ПОРТФЕЛЬ: {portfolio['name']}\n")
        output.append("=" * 60 + "\n\n")
        
        output.append(f"📋 ПАРАМЕТРЫ:\n")
        output.append(f"  • Описание: {portfolio['description']}\n")
        output.append(f"  • Уровень риска: {portfolio['risk_level'].upper()}\n")
        output.append(f"  • Горизонт: {portfolio['target_years']} лет\n")
        
        if profile:
            output.append(f"\n📊 ПРОФИЛЬ РИСКА:\n")
            output.append(f"  • Ожидаемая доходность: {profile['expected_return']}% годовых\n")
            output.append(f"  • Волатильность: {profile['volatility']}%\n")
        
        output.append(f"\n🎯 ЦЕЛЕВОЕ РАСПРЕДЕЛЕНИЕ АКТИВОВ:\n")
        for alloc in summary['target_allocation']:
            output.append(f"  • {alloc['asset_class']}: {alloc['target_percentage']}%\n")
        
        if summary['total_contributions'] > 0:
            output.append(f"\n💰 ФИНАНСЫ:\n")
            output.append(f"  • Всего внесено: {summary['total_contributions']:,.0f} ₽\n")
        
        output.append("\n" + "=" * 60 + "\n")
        
        return "".join(output)
    
    def format_scenario(self, results):
        """Форматирование сценария"""
        output = []
        params = results['parameters']
        det = results['deterministic']
        stats = results.get('statistics')
        
        output.append("=" * 60 + "\n")
        output.append("  🔮 СЦЕНАРИЙ РОСТА ПОРТФЕЛЯ\n")
        output.append("=" * 60 + "\n\n")
        
        output.append(f"📊 ПАРАМЕТРЫ:\n")
        output.append(f"  • Начальный капитал: {params['initial_capital']:,.0f} ₽\n")
        output.append(f"  • Период: {params['years']} лет\n")
        output.append(f"  • Доходность: {params['annual_return']}% годовых\n")
        output.append(f"  • Пополнение: {params['monthly_contribution']:,.0f} ₽/мес\n")
        output.append(f"  • Волатильность: {params['annual_volatility']}%\n")
        
        final = det.iloc[-1]
        
        output.append(f"\n💰 ДЕТЕРМИНИРОВАННЫЙ ПРОГНОЗ:\n")
        output.append(f"  • Итоговый капитал: {final['capital']:,.0f} ₽\n")
        output.append(f"  • Всего вложено: {final['invested']:,.0f} ₽\n")
        output.append(f"  • Прибыль: {final['profit']:,.0f} ₽\n")
        output.append(f"  • Доходность: {(final['profit'] / final['invested'] * 100):.1f}%\n")
        
        if stats:
            output.append(f"\n📈 СТАТИСТИКА (1000 симуляций):\n")
            output.append(f"  • Среднее: {stats['mean']:,.0f} ₽\n")
            output.append(f"  • Медиана: {stats['median']:,.0f} ₽\n")
            output.append(f"\n  📊 Перцентили:\n")
            output.append(f"     • 10% (пессимист): {stats['percentiles'][10]:,.0f} ₽\n")
            output.append(f"     • 50% (медиана): {stats['percentiles'][50]:,.0f} ₽\n")
            output.append(f"     • 90% (оптимист): {stats['percentiles'][90]:,.0f} ₽\n")
            output.append(f"\n  ⚠️ Вероятность потери: {stats['probability_of_loss']:.2f}%\n")
        
        output.append(f"\n💡 ДИНАМИКА ПО ГОДАМ:\n")
        years_data = det[det['month'] % 12 == 0]
        for _, row in years_data.iterrows():
            year = int(row['month'] / 12)
            if year > 0 and year % 5 == 0:  # Каждые 5 лет
                output.append(f"  Год {year:2d}: {row['capital']:12,.0f} ₽\n")
        
        output.append("\n" + "=" * 60 + "\n")
        
        return "".join(output)
    
    def append_output(self, text):
        """Добавление текста в область вывода"""
        self.output_text.insert(tk.END, text)
        self.output_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_output(self):
        """Очистка области вывода"""
        self.output_text.delete(1.0, tk.END)
    
    def on_closing(self):
        """Обработка закрытия окна"""
        if messagebox.askokcancel("Выход", "Закрыть приложение?"):
            self.root.destroy()


def main():
    """Запуск GUI приложения"""
    root = tk.Tk()
    app = PortfolioAnalyzerGUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()


if __name__ == "__main__":
    main()
