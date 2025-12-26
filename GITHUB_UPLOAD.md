# 📤 Как загрузить проект на GitHub

## 🎯 Цель
Разместить MOEX Portfolio Analyzer на GitHub, чтобы друзья могли скачать.

---

## ✅ Вариант 1: Через GitHub Desktop (ПРОЩЕ ВСЕГО!)

### Шаг 1: Установить GitHub Desktop
Скачай: https://desktop.github.com/

### Шаг 2: Войти в GitHub
1. Открой GitHub Desktop
2. Нажми **"Sign in to GitHub.com"**
3. Введи свой логин/пароль

### Шаг 3: Создать репозиторий
1. Нажми **File → Add Local Repository**
2. Выбери папку `moex_portfolio_analyzer`
3. Нажми **"Create a repository on GitHub"**
4. Название: `moex-portfolio-analyzer`
5. Description: `Анализатор портфелей МосБиржи`
6. **Сними галочку "Keep this code private"** (чтобы друг мог скачать)
7. Нажми **"Publish repository"**

### Шаг 4: Готово!
Проект загружен на GitHub!

Ссылка будет:
```
https://github.com/ВАШ_USERNAME/moex-portfolio-analyzer
```

---

## ✅ Вариант 2: Через сайт GitHub (БЕЗ Git)

### Шаг 1: Создать репозиторий
1. Перейди на https://github.com/
2. Нажми **"+"** → **"New repository"**
3. Название: `moex-portfolio-analyzer`
4. Description: `Анализатор портфелей МосБиржи`
5. **Выбери "Public"** (чтобы друг мог скачать)
6. Нажми **"Create repository"**

### Шаг 2: Загрузить файлы
1. Нажми **"uploading an existing file"**
2. Перетащи ВСЕ файлы из папки (или выбери через "choose your files")
3. Commit message: `Initial commit`
4. Нажми **"Commit changes"**

### Шаг 3: Готово!
Проект доступен по ссылке:
```
https://github.com/ВАШ_USERNAME/moex-portfolio-analyzer
```

---

## ✅ Вариант 3: Через командную строку (для продвинутых)

### Шаг 1: Установить Git
Скачай: https://git-scm.com/downloads

### Шаг 2: Настроить Git (один раз)
```bash
git config --global user.name "Ваше Имя"
git config --global user.email "ваш@email.com"
```

### Шаг 3: Создать репозиторий на GitHub
1. Перейди на https://github.com/new
2. Название: `moex-portfolio-analyzer`
3. Public
4. **НЕ добавляй** README, .gitignore, license (у нас уже есть)
5. Create repository

### Шаг 4: Загрузить проект
```bash
cd moex_portfolio_analyzer

# Инициализируй репозиторий
git init

# Добавь все файлы
git add .

# Сделай первый коммит
git commit -m "Initial commit: MOEX Portfolio Analyzer"

# Подключи GitHub репозиторий (замени YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/moex-portfolio-analyzer.git

# Загрузи на GitHub
git branch -M main
git push -u origin main
```

### Шаг 5: Готово!

---

## 📤 Что получится на GitHub:

Твой проект будет выглядеть так:

```
moex-portfolio-analyzer/
├── 📄 README.md                    ← Главная страница с описанием
├── 📄 LICENSE                      ← MIT лицензия
├── 📄 .gitignore                   ← Игнорируемые файлы
├── 📄 requirements.txt             ← Зависимости
├── 🐍 main_gui.py                  ← Код
├── 🐍 database.py
├── 🐍 moex_client.py
├── ... и остальные файлы
└── 📄 GITHUB_UPLOAD.md             ← Эта инструкция
```

---

## 👥 Как друг скачает проект:

### Вариант 1: Скачать ZIP (проще всего)
1. Открыть твой репозиторий
2. Нажать **"Code"** → **"Download ZIP"**
3. Распаковать архив
4. Установить зависимости: `pip install -r requirements.txt`
5. Запустить: `python main_gui.py`

### Вариант 2: Клонировать через Git
```bash
git clone https://github.com/YOUR_USERNAME/moex-portfolio-analyzer.git
cd moex-portfolio-analyzer
pip install -r requirements.txt
python main_gui.py
```

---

## 🔗 Как поделиться ссылкой:

Просто отправь другу ссылку:
```
https://github.com/YOUR_USERNAME/moex-portfolio-analyzer
```

Он увидит:
- Описание проекта
- Кнопку **"Code" → "Download ZIP"**
- Инструкцию по установке в README.md

---

## 📝 Важные моменты:

### ✅ Что загружать:
- Все `.py` файлы
- `requirements.txt`
- `schema.sql`
- `README.md`
- `.gitignore`
- `LICENSE`
- Документацию (`.md` файлы)

### ❌ Что НЕ загружать:
- `moex_portfolio.db` (база данных - у каждого своя)
- `__pycache__/` (кэш Python)
- `.vscode/`, `.idea/` (настройки IDE)
- `build/`, `dist/` (скомпилированные файлы)

`.gitignore` уже настроен - эти файлы не попадут на GitHub!

---

## 🔄 Как обновить проект на GitHub:

### Через GitHub Desktop:
1. Открой проект
2. Внеси изменения в файлы
3. Увидишь список изменений
4. Напиши описание (например: "Добавил новую функцию")
5. Нажми **"Commit to main"**
6. Нажми **"Push origin"**

### Через командную строку:
```bash
git add .
git commit -m "Описание изменений"
git push
```

---

## 🎉 Готово!

После загрузки проект будет доступен по адресу:
```
https://github.com/YOUR_USERNAME/moex-portfolio-analyzer
```

**Скопируй эту ссылку и отправь другу!**

Он сможет:
- ⬇️ Скачать ZIP архив
- 👀 Посмотреть код
- 📖 Прочитать инструкцию
- ⭐ Поставить звезду (если понравится!)

---

## 💡 Советы:

1. **Красивый README** - он будет главной страницей проекта
2. **Добавь скриншоты** - создай папку `screenshots/` и добавь картинки
3. **Releases** - когда сделаешь важное обновление, создай Release на GitHub
4. **Issues** - друг может писать вопросы/предложения через Issues

---

## 🆘 Проблемы?

### "Permission denied"
Решение: Проверь что залогинился в GitHub

### "Repository already exists"
Решение: Выбери другое название или удали старый репозиторий

### Большие файлы не загружаются
Решение: GitHub не принимает файлы >100MB. Убедись что не загружаешь БД.

---

Удачи! 🚀
