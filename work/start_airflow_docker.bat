@echo off
echo ========================================
echo 啟動 Airflow (Docker 版本)
echo ========================================

echo.
echo 檢查 Docker 是否安裝...
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker 未安裝或未啟動
    echo 請先安裝 Docker Desktop: https://www.docker.com/products/docker-desktop/
    pause
    exit /b 1
)

echo ✅ Docker 已安裝

echo.
echo 創建必要的目錄...
if not exist "dags" mkdir dags
if not exist "logs" mkdir logs
if not exist "plugins" mkdir plugins
if not exist "config" mkdir config
if not exist "reports" mkdir reports

echo.
echo 複製 DAG 文件到 dags 目錄...
copy "delivery_prediction_airflow_dag.py" "dags\" >nul 2>&1
copy "sql_queries_config_mysql.py" "dags\" >nul 2>&1

echo.
echo 啟動 Airflow 服務...
echo 這可能需要幾分鐘時間，請耐心等待...
echo.

docker-compose up -d

echo.
echo 等待服務啟動...
timeout /t 30 /nobreak >nul

echo.
echo ========================================
echo Airflow 啟動完成！
echo ========================================
echo.
echo 🌐 Web UI: http://localhost:8080
echo 👤 用戶名: admin
echo 🔑 密碼: admin
echo.
echo 📊 Flower (監控): http://localhost:5555
echo.
echo 要停止服務，請運行: docker-compose down
echo.
pause 