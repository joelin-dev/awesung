@echo off
echo ========================================
echo 啟動 Airflow Docker 環境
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

echo ✅ 目錄結構已準備

REM 複製 DAG 文件到 dags 目錄
if exist "delivery_prediction_airflow_dag.py" (
    copy "delivery_prediction_airflow_dag.py" "dags\" >nul
    echo ✅ DAG 文件已複製
)

REM 複製配置文件
if exist "sql_queries_config_mysql.py" (
    copy "sql_queries_config_mysql.py" "dags\" >nul
    echo ✅ SQL 配置文件已複製
)

if exist "airflow_config.py" (
    copy "airflow_config.py" "dags\" >nul
    echo ✅ Airflow 配置文件已複製
)

REM 設置環境變數
set AIRFLOW_UID=50000
set _AIRFLOW_WWW_USER_USERNAME=admin
set _AIRFLOW_WWW_USER_PASSWORD=admin

echo ✅ 環境變數已設置

REM 停止現有容器（如果存在）
echo 🔄 停止現有容器...
docker-compose -f docker-compose-airflow.yml down >nul 2>&1

REM 啟動 Airflow
echo 🚀 啟動 Airflow...
docker-compose -f docker-compose-airflow.yml up -d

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
echo 📊 Flower: http://localhost:5555

echo.
echo ⏳ 請等待 1-2 分鐘讓服務完全啟動...
echo 💡 您可以使用以下命令查看日誌：
echo    docker-compose -f docker-compose-airflow.yml logs -f

echo.
echo 按任意鍵繼續...
pause >nul 