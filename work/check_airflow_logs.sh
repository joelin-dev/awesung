#!/bin/bash

# Airflow 日誌查看腳本

echo "🔍 查看 Airflow 日誌中的快取機制執行情況"
echo "=================================================="

# 方法1: 查看 scheduler 日誌
echo "📋 方法1: 查看 Scheduler 日誌"
echo "docker-compose -f docker-compose-working.yml logs airflow-scheduler | grep -A 10 -B 5 'extract_data'"
echo ""

# 方法2: 查看特定任務的日誌文件
echo "📋 方法2: 查看任務日誌文件"
echo "docker exec -it \$(docker-compose -f docker-compose-working.yml ps -q airflow-webserver) find /opt/airflow/logs -name '*delivery_prediction_working*' -type d"
echo ""

# 方法3: 實時查看日誌
echo "📋 方法3: 實時查看日誌"
echo "docker-compose -f docker-compose-working.yml logs -f airflow-scheduler"
echo ""

# 方法4: 查看最近的執行記錄
echo "📋 方法4: 查看最近的執行記錄"
echo "docker exec -it \$(docker-compose -f docker-compose-working.yml ps -q airflow-webserver) ls -la /opt/airflow/logs/"
echo ""

echo "💡 關鍵字搜索:"
echo "   - '快取檢查' - 顯示快取檢查過程"
echo "   - '使用本地快取資料' - 表示使用了快取"
echo "   - '執行 MySQL 資料庫查詢' - 表示執行了查詢"
echo "   - '距離上次執行時間' - 顯示時間間隔"
echo ""

echo "🎯 快速檢查命令:"
echo "docker-compose -f docker-compose-working.yml logs airflow-scheduler | grep -E '(快取|cache|本地|local|MySQL|SQL|查詢|query)'"


