# 🚀 Airflow 啟動指南

## 📋 當前狀況

### ✅ 已完成的工作
1. **環境變數設置** - ✅ 完成
2. **資料庫連接測試** - ✅ 成功
3. **Airflow 安裝** - ✅ 完成
4. **DAG 文件準備** - ✅ 完成

### ⚠️ 遇到的問題
由於您使用的是 Python 3.13，與 Airflow 2.7.1 存在兼容性問題，導致無法正常啟動。

## 🔧 解決方案

### 方案 1: 使用簡化啟動腳本（推薦）

我已經為您創建了一個簡化的啟動腳本：

```bash
python start_airflow_simple.py
```

這個腳本會：
1. 自動設置所有環境變數
2. 檢查 Airflow 安裝
3. 初始化資料庫（如果需要）
4. 創建用戶（如果需要）
5. 啟動 Web 服務器

### 方案 2: 手動啟動

如果您想手動啟動，請按以下步驟：

#### 步驟 1: 設置環境變數
```powershell
$env:AIRFLOW_HOME="C:\awesung\work\airflow"
$env:AIRFLOW__CORE__DAGS_FOLDER="C:\awesung\work"
$env:AIRFLOW__CORE__EXECUTOR="LocalExecutor"
$env:AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///C:\awesung\work\airflow\airflow.db"
$env:AIRFLOW__CORE__LOAD_EXAMPLES="False"
```

#### 步驟 2: 初始化資料庫
```bash
airflow db init
```

#### 步驟 3: 創建用戶
```bash
airflow users create --username admin --firstname Admin --lastname User --role Admin --email admin@example.com --password admin
```

#### 步驟 4: 啟動 Web 服務器
```bash
airflow webserver --port 8080
```

### 方案 3: 使用 Docker（如果兼容性問題無法解決）

如果本地啟動仍然有問題，可以嘗試 Docker 方案：

```bash
# 啟動 Docker 版本
.\start_airflow_docker.bat

# 停止 Docker 版本
.\stop_airflow_docker.bat
```

## 🧪 測試啟動

### 1. 運行簡化啟動腳本
```bash
python start_airflow_simple.py
```

### 2. 檢查服務器狀態
啟動後，在瀏覽器中訪問：http://localhost:8080

### 3. 登入信息
- **用戶名**: admin
- **密碼**: admin

### 4. 檢查 DAG
登入後，查找 `delivery_prediction_pipeline` DAG

## 📊 驗證設置

### 檢查 DAG 是否載入
1. 訪問 http://localhost:8080
2. 登入（admin/admin）
3. 查找 `delivery_prediction_pipeline` DAG
4. 確認狀態為 "Active"

### 測試資料庫連接
在 Airflow Web UI 中：
1. 導航到 Admin > Connections
2. 檢查 `mysql_default` 連接配置

### 手動觸發 DAG
1. 點擊 DAG 名稱
2. 點擊 "Trigger DAG" 按鈕
3. 監控執行狀態

## 🔍 故障排除

### 常見問題

1. **Python 版本兼容性問題**
   - 錯誤信息：`TypeError: 'module' object is not callable`
   - 解決方案：使用簡化啟動腳本或考慮降級 Python 版本

2. **資料庫連接失敗**
   - 檢查環境變數設置
   - 確認資料庫服務狀態

3. **DAG 不顯示**
   - 檢查 DAG 文件語法
   - 確認文件在正確目錄

4. **端口被佔用**
   - 更改端口：`airflow webserver --port 8081`

### 日誌檢查

```bash
# 檢查 Airflow 日誌
tail -f C:\awesung\work\airflow\logs\scheduler\latest\*.log
```

## 📞 支援

如果遇到問題：

1. **檢查日誌**: 查看 Airflow 和應用程式日誌
2. **驗證配置**: 確認環境變數和連接設置
3. **重啟服務**: 嘗試重新啟動 Airflow 服務
4. **使用簡化腳本**: 運行 `python start_airflow_simple.py`

## 🎯 下一步

1. **啟動 Airflow**: 運行簡化啟動腳本
2. **測試 DAG**: 手動觸發一次執行
3. **監控執行**: 觀察任務執行狀態
4. **調整配置**: 根據需要優化參數

---

**狀態**: ⚠️ 需要解決 Python 兼容性問題
**最後更新**: 2025-01-28
**推薦方案**: 使用 `python start_airflow_simple.py` 