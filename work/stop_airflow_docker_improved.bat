@echo off
echo ========================================
echo 停止 Airflow Docker 環境
echo ========================================

echo 🔄 正在停止 Airflow 容器...
docker-compose -f docker-compose-airflow.yml down

if errorlevel 1 (
    echo ❌ 停止失敗
    pause
    exit /b 1
)

echo ✅ Airflow 已停止
echo.
echo 💡 如果您想完全清理，可以運行：
echo    docker-compose -f docker-compose-airflow.yml down -v
echo    這會刪除所有數據卷

echo.
echo 按任意鍵繼續...
pause >nul 