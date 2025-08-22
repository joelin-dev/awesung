@echo off
echo ========================================
echo 啟動工作版 Airflow Docker
echo ========================================

REM 檢查 Docker 是否安裝
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker 未安裝或未啟動
    echo 請先安裝 Docker Desktop 並啟動
    pause
    exit /b 1
)

echo ✅ Docker 已安裝

REM 創建必要的目錄
if not exist "dags" mkdir dags
if not exist "logs" mkdir logs
if not exist "plugins" mkdir plugins
if not exist "config" mkdir config
if not exist "reports" mkdir reports
if not exist "sql_queries" mkdir sql_queries

echo ✅ 目錄結構已準備

REM 檢查工作版 DAG 文件
if exist "dags\delivery_prediction_working.py" (
    echo ✅ 工作版 DAG 文件已存在
) else (
    echo ❌ 工作版 DAG 文件不存在
    pause
    exit /b 1
)

REM 檢查 SQL 查詢文件
if exist "sql_queries\delivery_analysis_query.sql" (
    echo ✅ SQL 查詢文件已存在
) else (
    echo ❌ SQL 查詢文件不存在
    pause
    exit /b 1
)

REM 停止現有容器（如果存在）
echo 🔄 停止現有容器...
docker-compose -f docker-compose-working.yml down >nul 2>&1

REM 啟動 Airflow
echo 🚀 啟動 Airflow...
docker-compose -f docker-compose-working.yml up -d

if errorlevel 1 (
    echo ❌ 啟動失敗
    echo 請檢查 Docker 是否正在運行
    pause
    exit /b 1
)

echo ========================================
echo Airflow 啟動成功！
echo ========================================

echo 🌐 Web UI: http://localhost:8080
echo 👤 用戶名: admin
echo 🔑 密碼: admin

echo.
echo ⏳ 請等待 3-5 分鐘讓服務完全啟動並安裝套件...
echo 💡 您可以使用以下命令查看日誌：
echo    docker-compose -f docker-compose-working.yml logs -f

echo.
echo 📊 預測結果將保存在：
echo    C:\awesung\work\reports\

echo.
echo 按任意鍵繼續...
pause >nul 