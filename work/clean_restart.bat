@echo off
echo ========================================
echo 完全清理並重啟 Airflow Docker
echo ========================================

echo 🛑 停止所有容器...
docker-compose -f docker-compose-working.yml down

echo 🗑️ 刪除所有相關容器...
docker-compose -f docker-compose-working.yml rm -f

echo 🗑️ 清理所有 Docker 緩存...
docker system prune -f

echo 🗑️ 刪除相關映像（如果存在）...
docker images | findstr airflow | for /f "tokens=3" %%i in ('findstr /R "^"') do docker rmi %%i 2>nul

echo 🗑️ 刪除 volumes...
docker volume prune -f

echo 🚀 重新啟動容器（強制重建）...
docker-compose -f docker-compose-working.yml up -d --force-recreate --build

echo ========================================
echo 清理完成！等待容器啟動...
echo ========================================

timeout /t 10 /nobreak

echo 📋 查看啟動日誌...
docker-compose -f docker-compose-working.yml logs -f