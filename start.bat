@echo off
setlocal
cd /d "%~dp0"

set "PY=%~dp0services\.venv\Scripts\python.exe"

if not exist "%PY%" (
    echo [INFO] Virtual environment not found. Creating services\.venv...
    python -m venv "%~dp0services\.venv"
    "%PY%" -m pip install -r "%~dp0services\requirements.txt"
)

echo [INFO] Starting Functionality 1 and Functionality 2 workers...
start "F1 Worker (Order & Checkout)" /D "%~dp0services" cmd /k .venv\Scripts\python.exe f1_worker.py
start "F2 Worker (Payment & Settlement)" /D "%~dp0services" cmd /k .venv\Scripts\python.exe f2_worker.py

echo [INFO] Opening Camunda Operate and Tasklist...
start "" "http://localhost:8080/operate"
start "" "http://localhost:8080/tasklist"

:menu
echo.
echo ========================================================
echo   Bristol Regional Food Network - Camunda 8 Demo Menu
echo   (Ensure Camunda 8 Run is already running on :26500)
echo ========================================================
echo   [1] F1: Happy path (apple-box x5)
echo   [2] F1: Stock shortage (apple-box x25)
echo   [3] F1: Order creation failure ^& 3-attempt retry
echo   [4] F1: Multi-vendor basket
echo   ------------------------------------------------------
echo   [5] F2: Payment success
echo   [6] F2: Payment decline
echo   [7] F2: Payment decline once (retry succeeds)
echo   [8] F2: Payment service unavailable (timeout)
echo   [9] F2: Producer notification fail-once
echo   ------------------------------------------------------
echo   [0] Exit menu (worker windows stay open)
echo ========================================================
set /p "choice=Select scenario (0-9): "

if "%choice%"=="1" ( "%PY%" "%~dp0services\start_checkout.py" & goto menu )
if "%choice%"=="2" ( "%PY%" "%~dp0services\start_checkout.py" --shortage & goto menu )
if "%choice%"=="3" ( "%PY%" "%~dp0services\start_checkout.py" --fail-order & goto menu )
if "%choice%"=="4" ( "%PY%" "%~dp0services\start_checkout.py" --multi & goto menu )
if "%choice%"=="5" ( "%PY%" "%~dp0services\start_payment.py" & goto menu )
if "%choice%"=="6" ( "%PY%" "%~dp0services\start_payment.py" --payment decline & goto menu )
if "%choice%"=="7" ( "%PY%" "%~dp0services\start_payment.py" --payment decline-once & goto menu )
if "%choice%"=="8" ( "%PY%" "%~dp0services\start_payment.py" --payment unavailable & goto menu )
if "%choice%"=="9" ( "%PY%" "%~dp0services\start_payment.py" --notification fail-once & goto menu )
if "%choice%"=="0" goto end

echo Invalid choice. Please enter 0-9.
goto menu

:end
endlocal
