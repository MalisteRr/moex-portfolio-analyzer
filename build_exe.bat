@echo off
echo ========================================
echo   Building MOEX Portfolio Analyzer
echo ========================================
echo.

echo [1/3] Checking PyInstaller...
python -c "import PyInstaller" 2>nul
if %errorlevel% neq 0 (
    echo PyInstaller not found!
    echo Installing PyInstaller...
    pip install pyinstaller
    if %errorlevel% neq 0 (
        echo Error installing PyInstaller
        pause
        exit /b 1
    )
)
echo PyInstaller is ready

echo.
echo [2/3] Building .exe file...
echo This may take 2-5 minutes...
echo.

pyinstaller --name="MOEX Portfolio Analyzer" --onefile --windowed --add-data="schema.sql;." --hidden-import=aiomoex --hidden-import=feedparser --hidden-import=bs4 --noconfirm main_gui.py

if %errorlevel% neq 0 (
    echo.
    echo Build failed!
    pause
    exit /b 1
)

echo.
echo [3/3] Checking result...
if exist "dist\MOEX Portfolio Analyzer.exe" (
    echo.
    echo ========================================
    echo   SUCCESS!
    echo ========================================
    echo.
    echo File created: dist\MOEX Portfolio Analyzer.exe
    echo.
    dir "dist\MOEX Portfolio Analyzer.exe" | find "MOEX"
    echo.
    echo You can now run the .exe file!
    echo.
    echo Press any key to open folder...
    pause >nul
    explorer dist
) else (
    echo File not found!
    pause
    exit /b 1
)

