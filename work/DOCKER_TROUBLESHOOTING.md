# 🔧 Docker 故障排除指南

## 🚨 常見問題和解決方案

### 問題 1: airflow-init 服務失敗

**錯誤信息：**
```
service "airflow-init" didn't complete successfully: exit 1
```

**解決方案：**
使用簡化版配置，移除複雜的初始化腳本：

```bash
# 使用簡化版啟動
.\start_airflow_simple.bat
```

### 問題 2: AIRFLOW_UID 警告

**錯誤信息：**
```
The "AIRFLOW_UID" variable is not set. Defaulting to a blank string.
```

**解決方案：**
在 Windows 上可以忽略此警告，或設置環境變數：

```bash
set AIRFLOW_UID=50000
```

### 問題 3: 端口被佔用

**錯誤信息：**
```
Error response from daemon: driver failed programming external connectivity on endpoint
```

**解決方案：**
1. 檢查端口是否被佔用：
```bash
netstat -an | findstr :8080
```

2. 修改端口映射：
```yaml
# 在 docker-compose-simple.yml 中
ports:
  - "8081:8080"  # 改為 8081
```

### 問題 4: 容器啟動失敗

**解決方案：**
1. 清理所有容器和數據：
```bash
docker-compose -f docker-compose-simple.yml down -v
docker system prune -f
```

2. 重新啟動：
```bash
.\start_airflow_simple.bat
```

### 問題 5: DAG 不顯示

**解決方案：**
1. 檢查 DAG 文件是否在正確位置：
```bash
dir dags\
```

2. 檢查文件語法：
```bash
python -m py_compile dags\delivery_prediction_airflow_dag.py
```

3. 查看 scheduler 日誌：
```bash
docker-compose -f docker-compose-simple.yml logs airflow-scheduler
```

## 🛠️ 診斷步驟

### 步驟 1: 檢查 Docker 狀態
```bash
docker --version
docker-compose --version
```

### 步驟 2: 檢查容器狀態
```bash
docker-compose -f docker-compose-simple.yml ps
```

### 步驟 3: 查看日誌
```bash
# 查看所有日誌
docker-compose -f docker-compose-simple.yml logs

# 查看特定服務日誌
docker-compose -f docker-compose-simple.yml logs airflow-webserver
docker-compose -f docker-compose-simple.yml logs airflow-scheduler
```

### 步驟 4: 檢查網絡連接
```bash
# 檢查端口
netstat -an | findstr :8080

# 測試連接
curl http://localhost:8080
```

## 🔄 重新開始的完整流程

如果遇到嚴重問題，可以完全重新開始：

### 1. 停止所有服務
```bash
docker-compose -f docker-compose-simple.yml down -v
```

### 2. 清理 Docker 系統
```bash
docker system prune -f
docker volume prune -f
```

### 3. 重新啟動
```bash
.\start_airflow_simple.bat
```

### 4. 等待服務啟動
```bash
# 查看啟動進度
docker-compose -f docker-compose-simple.yml logs -f
```

## 📊 健康檢查

### 檢查服務狀態
```bash
# 查看容器狀態
docker-compose -f docker-compose-simple.yml ps

# 應該看到：
# - work-postgres-1: Up
# - work-airflow-webserver-1: Up
# - work-airflow-scheduler-1: Up
```

### 檢查 Web 界面
1. 打開瀏覽器訪問：http://localhost:8080
2. 使用 admin/admin 登入
3. 檢查 DAG 是否顯示

### 檢查資料庫連接
在 Airflow Web UI 中：
1. 導航到 Admin > Connections
2. 檢查連接配置

## 🎯 推薦的啟動順序

1. **使用簡化版配置**：
   ```bash
   .\start_airflow_simple.bat
   ```

2. **等待 2-3 分鐘**讓服務完全啟動

3. **檢查 Web 界面**：http://localhost:8080

4. **如果失敗，查看日誌**：
   ```bash
   docker-compose -f docker-compose-simple.yml logs -f
   ```

## 📞 如果問題持續

如果所有方案都無法解決問題：

1. **檢查 Docker Desktop 設置**：
   - 確保 Docker Desktop 正在運行
   - 檢查資源分配（記憶體、CPU）

2. **重啟 Docker Desktop**：
   - 完全關閉 Docker Desktop
   - 重新啟動

3. **檢查防火牆設置**：
   - 確保 Docker 可以訪問網絡

4. **更新 Docker Desktop**：
   - 確保使用最新版本

---

**記住：簡化版配置 (`docker-compose-simple.yml`) 更穩定，建議優先使用！** 