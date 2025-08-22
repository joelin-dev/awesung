# 🐳 Docker Airflow 使用指南

## 🎯 為什麼選擇 Docker？

### ✅ 優勢
1. **版本隔離**: 避免本地 Python 版本衝突
2. **環境一致性**: 確保在不同機器上運行相同
3. **快速部署**: 一鍵啟動，無需複雜配置
4. **易於調試**: 可以快速重建環境
5. **套件管理**: 容器內已預裝所有必要套件

### 🔧 解決的問題
- Python 3.13 兼容性問題
- 套件版本衝突
- 環境配置複雜性
- 本地環境污染

## 🚀 快速開始

### 1. 啟動 Airflow
```bash
# Windows
.\start_airflow_docker_improved.bat

# 或手動啟動
docker-compose -f docker-compose-airflow.yml up -d
```

### 2. 停止 Airflow
```bash
# Windows
.\stop_airflow_docker_improved.bat

# 或手動停止
docker-compose -f docker-compose-airflow.yml down
```

### 3. 查看日誌
```bash
# 查看所有服務日誌
docker-compose -f docker-compose-airflow.yml logs -f

# 查看特定服務日誌
docker-compose -f docker-compose-airflow.yml logs -f airflow-webserver
docker-compose -f docker-compose-airflow.yml logs -f airflow-scheduler
```

## 📊 服務說明

### 核心服務
- **airflow-webserver**: Web 界面 (http://localhost:8080)
- **airflow-scheduler**: 任務調度器
- **postgres**: 資料庫
- **flower**: 監控界面 (http://localhost:5555)

### 登入信息
- **URL**: http://localhost:8080
- **用戶名**: admin
- **密碼**: admin

## 🔧 配置說明

### Docker Compose 配置
```yaml
# 使用 Python 3.11 版本，避免兼容性問題
image: apache/airflow:2.7.1-python3.11

# 掛載本地文件到容器
volumes:
  - ./dags:/opt/airflow/dags
  - ./logs:/opt/airflow/logs
  - ./plugins:/opt/airflow/plugins
  - ./config:/opt/airflow/config
  - ./reports:/opt/airflow/reports
```

### 環境變數
```bash
AIRFLOW_UID=50000
_AIRFLOW_WWW_USER_USERNAME=admin
_AIRFLOW_WWW_USER_PASSWORD=admin
```

## 📁 文件結構

```
work/
├── docker-compose-airflow.yml          # Docker 配置
├── start_airflow_docker_improved.bat   # 啟動腳本
├── stop_airflow_docker_improved.bat    # 停止腳本
├── delivery_prediction_airflow_dag.py  # DAG 文件
├── sql_queries_config_mysql.py         # SQL 配置
├── airflow_config.py                   # Airflow 配置
├── dags/                               # DAG 目錄
├── logs/                               # 日誌目錄
├── plugins/                            # 插件目錄
├── config/                             # 配置目錄
└── reports/                            # 報告目錄
```

## 🧪 測試步驟

### 1. 檢查服務狀態
```bash
docker-compose -f docker-compose-airflow.yml ps
```

### 2. 檢查 DAG 載入
1. 訪問 http://localhost:8080
2. 登入 (admin/admin)
3. 查找 `delivery_prediction_pipeline` DAG

### 3. 測試資料庫連接
在 Airflow Web UI 中：
1. 導航到 Admin > Connections
2. 檢查 `mysql_default` 連接配置

### 4. 手動觸發 DAG
1. 點擊 DAG 名稱
2. 點擊 "Trigger DAG" 按鈕
3. 監控執行狀態

## 🔍 故障排除

### 常見問題

1. **容器啟動失敗**
   ```bash
   # 查看詳細日誌
   docker-compose -f docker-compose-airflow.yml logs
   
   # 重新啟動
   docker-compose -f docker-compose-airflow.yml down
   docker-compose -f docker-compose-airflow.yml up -d
   ```

2. **DAG 不顯示**
   - 檢查 DAG 文件是否在 `dags/` 目錄
   - 檢查文件語法是否正確
   - 查看 scheduler 日誌

3. **資料庫連接失敗**
   - 確認外部資料庫可訪問
   - 檢查連接配置
   - 查看 Web 服務器日誌

4. **端口被佔用**
   ```bash
   # 修改端口
   # 在 docker-compose-airflow.yml 中更改端口映射
   ports:
     - "8081:8080"  # 改為 8081
   ```

### 日誌檢查
```bash
# 查看所有日誌
docker-compose -f docker-compose-airflow.yml logs -f

# 查看特定服務
docker-compose -f docker-compose-airflow.yml logs -f airflow-webserver
docker-compose -f docker-compose-airflow.yml logs -f airflow-scheduler
```

## 🛠️ 進階操作

### 進入容器
```bash
# 進入 Airflow 容器
docker-compose -f docker-compose-airflow.yml exec airflow-webserver bash

# 執行 Airflow 命令
docker-compose -f docker-compose-airflow.yml exec airflow-webserver airflow dags list
```

### 更新 DAG
1. 修改 DAG 文件
2. 文件會自動同步到容器
3. Airflow 會自動重新載入

### 清理環境
```bash
# 停止並刪除所有容器和數據
docker-compose -f docker-compose-airflow.yml down -v

# 刪除所有相關鏡像
docker rmi apache/airflow:2.7.1-python3.11 postgres:13
```

## 📈 性能優化

### 資源配置
- **記憶體**: 建議至少 4GB
- **CPU**: 建議至少 2 核心
- **磁盤**: 建議至少 10GB 可用空間

### 調優建議
```yaml
# 在 docker-compose-airflow.yml 中添加資源限制
services:
  airflow-webserver:
    deploy:
      resources:
        limits:
          memory: 2G
          cpus: '1.0'
```

## 🎯 下一步

1. **啟動服務**: 運行啟動腳本
2. **驗證設置**: 檢查 Web 界面和 DAG
3. **測試執行**: 手動觸發一次 DAG
4. **監控運行**: 使用 Flower 監控任務
5. **調優配置**: 根據需要調整參數

---

**狀態**: ✅ Docker 環境已準備就緒
**最後更新**: 2025-01-28
**推薦方案**: 使用 Docker 避免本地環境問題 