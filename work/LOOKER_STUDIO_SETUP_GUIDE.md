# 🚀 Looker Studio 設置指南

## 📋 **前置需求**

### **1. Google Cloud 項目設置**

1. **創建 Google Cloud 項目**
   - 訪問 [Google Cloud Console](https://console.cloud.google.com/)
   - 創建新項目或選擇現有項目
   - 記錄項目 ID

2. **啟用必要的 API**
   - Google Sheets API
   - Google Drive API

3. **創建服務帳戶**
   - 進入「IAM 與管理」→「服務帳戶」
   - 點擊「創建服務帳戶」
   - 下載 JSON 憑證文件

### **2. 環境變量配置**

創建 `.env` 文件（不要提交到 Git）：

```env
# Google Cloud 配置
# 方式1: 使用憑證文件路徑
GOOGLE_CREDENTIALS_PATH=/path/to/your/service-account.json

# 方式2: 使用 JSON 字符串（推薦用於 Docker）
GOOGLE_CREDENTIALS_JSON={"type": "service_account", "project_id": "your-project-id", ...}

# Looker Studio 配置
LOOKER_STUDIO_SPREADSHEET_NAME=送貨預測儀表板
```

## 🛠️ **設置步驟**

### **步驟 1: 獲取 Google 憑證**

1. **下載服務帳戶 JSON 文件**
2. **將文件放在安全位置**
3. **設置環境變量**

### **步驟 2: 更新 Docker Compose**

已更新 `docker-compose-working.yml`，添加了 Google Sheets API 依賴。

### **步驟 3: 重啟 Airflow**

```bash
# 停止現有容器
docker-compose -f docker-compose-working.yml down

# 重新啟動
docker-compose -f docker-compose-working.yml up -d
```

### **步驟 4: 測試 Looker Studio 集成**

1. **運行 Airflow DAG**
2. **檢查任務執行日誌**
3. **查看生成的 Google Sheets**

## 📊 **Looker Studio 儀表板設置**

### **1. 訪問 Google Sheets**

運行 DAG 後，您會得到一個 Google Sheets URL：
```
https://docs.google.com/spreadsheets/d/[spreadsheet-id]
```

### **2. 創建 Looker Studio 儀表板**

1. **訪問 [Looker Studio](https://lookerstudio.google.com)**
2. **點擊「創建」→「數據源」**
3. **選擇「Google Sheets」**
4. **選擇您的 Google Sheets 文件**

### **3. 創建圖表**

#### **頁面 1: 模型性能概覽**
- 模型 F1 分數對比（柱狀圖）
- 模型準確率雷達圖
- 最佳模型詳細指標

#### **頁面 2: 客戶分析**
- 客戶預測準確率散點圖
- 客戶訂單量分布
- 客戶層級分析

#### **頁面 3: 趨勢分析**
- 每日預測準確率趨勢
- 訂單量時間序列
- 模型性能變化

## 🔧 **故障排除**

### **常見問題**

1. **憑證錯誤**
   - 檢查 JSON 文件格式
   - 確認環境變量設置正確

2. **權限錯誤**
   - 確認服務帳戶有 Google Sheets 權限
   - 檢查 API 是否已啟用

3. **網絡錯誤**
   - 確認容器可以訪問 Google API
   - 檢查防火牆設置

### **調試命令**

```bash
# 檢查容器日誌
docker-compose -f docker-compose-working.yml logs airflow-scheduler

# 進入容器調試
docker-compose -f docker-compose-working.yml exec airflow-scheduler bash
```

## 📈 **數據流程**

```
Airflow DAG → 機器學習結果 → Google Sheets → Looker Studio → 儀表板
```

1. **Airflow 執行機器學習任務**
2. **生成模型性能數據**
3. **推送到 Google Sheets**
4. **Looker Studio 讀取數據**
5. **創建可視化儀表板**

## 🎯 **優勢**

1. **免費使用**：Google Sheets 和 Looker Studio 都免費
2. **實時更新**：每次 DAG 執行後自動更新
3. **強大可視化**：豐富的圖表類型
4. **團隊協作**：可以輕鬆分享
5. **簡單設置**：只需要 Google 帳戶

## 📞 **支持**

如果遇到問題，請檢查：
1. Google Cloud 項目設置
2. 服務帳戶權限
3. 環境變量配置
4. Docker 容器日誌


