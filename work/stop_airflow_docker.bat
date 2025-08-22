@echo off
echo ========================================
echo 停止 Airflow (Docker 版本)
echo ========================================

echo.
echo 停止 Airflow 服務...
docker-compose down

echo.
echo 清理完成！
echo.
pause 