# SQLTools 使用指南

## 🚀 快速開始

### **1. 安裝VS Code擴展**

在VS Code中安裝以下擴展：
- **SQLTools** (核心擴展)
- **SQLTools MySQL Driver** (MySQL驅動)

### **2. 連接資料庫**

1. 點擊左側活動欄的 **SQLTools** 圖標
2. 在 **CONNECTIONS** 區域點擊 **"Add New Connection"** 圖標
3. 選擇 **MySQL** 驅動
4. 填入連接信息：
   - **Name**: Delivery MySQL
   - **Server**: localhost
   - **Port**: 3306
   - **Database**: delivery_db
   - **Username**: root
   - **Password**: password

### **3. 執行SQL查詢**

1. 在VS Code中打開任何 `.sql` 文件
2. 選擇要執行的SQL語句
3. 按 `Ctrl+Shift+E` 或右鍵選擇 **"Run Selected Query"**
4. 結果會顯示在 **SQLTools** 面板中

## 📁 預設SQL文件

### **01_create_database.sql**
- 創建資料庫和表結構
- 插入示例數據
- 首次設置時執行

### **02_main_data_query.sql**
- 主要的數據提取查詢
- 包含豐富的特徵工程
- 用於機器學習模型訓練

### **03_analytics_queries.sql**
- 客戶統計分析
- 地址統計分析
- 每日統計分析
- 數據質量檢查

## 🛠️ SQLTools功能

### **1. 查詢執行**
- 執行單個查詢：`Ctrl+Shift+E`
- 執行所有查詢：`Ctrl+Shift+Q`
- 執行到游標位置：`Ctrl+Shift+R`

### **2. 查詢歷史**
- 自動保存查詢歷史
- 可重新執行歷史查詢
- 支持查詢書籤

### **3. 結果導出**
- 導出為CSV
- 導出為JSON
- 複製到剪貼板

### **4. 代碼格式化**
- 自動格式化SQL代碼
- 語法高亮
- 自動完成

## 📊 常用查詢示例

### **基本查詢**
```sql
-- 查看所有訂單
SELECT * FROM orders LIMIT 10;

-- 統計訂單數量
SELECT COUNT(*) as 總訂單數 FROM orders;

-- 查看客戶列表
SELECT DISTINCT customer_id FROM orders;
```

### **分析查詢**
```sql
-- 客戶訂單統計
SELECT 
    customer_id,
    COUNT(*) as 訂單數,
    SUM(total_price) as 總金額
FROM orders 
GROUP BY customer_id
ORDER BY 總金額 DESC;
```

### **特徵工程查詢**
```sql
-- 查看特徵工程結果
SELECT 
    customer_id,
    total_price,
    CASE
        WHEN total_price >= 1000 THEN 'VIP'
        WHEN total_price >= 500 THEN 'Premium'
        WHEN total_price >= 100 THEN 'Regular'
        ELSE 'Small'
    END as customer_tier
FROM orders;
```

## 🔧 配置選項

### **VS Code設置**
```json
{
    "sqltools.connections": [
        {
            "name": "Delivery MySQL",
            "driver": "MySQL",
            "server": "localhost",
            "port": 3306,
            "database": "delivery_db",
            "username": "root",
            "password": "password"
        }
    ],
    "sqltools.format": {
        "language": "sql",
        "indentSize": 2,
        "uppercase": true
    }
}
```

### **快捷鍵**
- `Ctrl+Shift+E`: 執行選中的查詢
- `Ctrl+Shift+Q`: 執行所有查詢
- `Ctrl+Shift+R`: 執行到游標位置
- `Ctrl+Shift+C`: 取消查詢

## 🎯 最佳實踐

### **1. 查詢組織**
- 使用註釋分隔不同的查詢
- 為複雜查詢添加說明
- 使用有意義的別名

### **2. 性能優化**
- 使用LIMIT限制結果集
- 添加適當的WHERE條件
- 使用索引優化的查詢

### **3. 數據安全**
- 避免在查詢中硬編碼敏感信息
- 使用參數化查詢
- 定期備份重要數據

## 🆘 故障排除

### **連接問題**
1. 確認MySQL服務正在運行
2. 檢查端口是否正確
3. 驗證用戶名和密碼
4. 確認資料庫存在

### **查詢問題**
1. 檢查SQL語法
2. 確認表名和列名正確
3. 檢查數據類型匹配
4. 查看錯誤日誌

### **性能問題**
1. 使用EXPLAIN分析查詢計劃
2. 添加適當的索引
3. 優化WHERE條件
4. 限制結果集大小

## 📚 進階功能

### **1. 查詢書籤**
- 保存常用查詢
- 快速訪問重要查詢
- 組織查詢集合

### **2. 結果比較**
- 比較不同查詢的結果
- 數據差異分析
- 趨勢分析

### **3. 自動化腳本**
- 創建可重複執行的腳本
- 批量數據處理
- 定期報告生成

---

**提示**: SQLTools是一個強大的工具，可以大大提高您的SQL開發效率。建議多練習使用各種功能來熟悉這個工具。 