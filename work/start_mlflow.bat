@echo off
chcp 65001 >nul
echo 🚀 啟動MLflow UI服務器...
echo.

REM 檢查MLflow是否已安裝
python -c "import mlflow" 2>nul
if errorlevel 1 (
    echo ❌ MLflow未安裝，正在安裝...
    pip install mlflow
    if errorlevel 1 (
        echo ❌ MLflow安裝失敗
        pause
        exit /b 1
    )
)

echo ✅ MLflow已安裝
echo.

REM 獲取當前目錄
set CURRENT_DIR=%CD%
set MLRUNS_PATH=%CURRENT_DIR%\mlruns

echo 📁 數據存儲位置: %MLRUNS_PATH%
echo 🌐 服務器地址: http://0.0.0.0:5000
echo 🔗 本地訪問: http://localhost:5000
echo.

REM 檢查mlruns目錄是否存在
if not exist "%MLRUNS_PATH%" (
    echo ⚠️ mlruns目錄不存在，將自動創建
    mkdir "%MLRUNS_PATH%"
)

echo 🚀 正在啟動MLflow UI服務器...
echo 💡 其他人可以通過 http://[您的IP地址]:5000 訪問
echo.
echo 按 Ctrl+C 停止服務器
echo.

REM 啟動MLflow UI服務器
mlflow ui --host 0.0.0.0 --port 5000 --backend-store-uri file:///%MLRUNS_PATH%

echo.
echo ✅ 服務器已停止
pause 