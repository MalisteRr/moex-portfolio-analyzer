@echo off
echo Building MOEX Portfolio Analyzer...
echo.
echo Step 1: Installing PyInstaller (if needed)...
pip install pyinstaller
echo.
echo Step 2: Building .exe (this will take 2-5 minutes)...
pyinstaller --name="MOEX Portfolio Analyzer" --onefile --windowed --add-data="schema.sql;." main_gui.py
echo.
echo Done! Check dist folder for MOEX Portfolio Analyzer.exe
echo.
pause
explorer dist
