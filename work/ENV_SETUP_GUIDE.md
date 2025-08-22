# 🔧 環境變數設置指南

## 📋 需要設置的環境變數

根據您的配置，您需要設置以下環境變數：

### 1. 資料庫連接配置（必需）

```env
# 資料庫連接配置
DB_HOST=localhost
DB_PORT=3306
DB_NAME=alpaca
DB_USER=awedata
DB_PASSWORD=your_actual_password_here
```

**重要提醒：**
- `DB_PASSWORD` 需要替換為您的實際 MySQL 密碼
- 其他參數如果與您的設置不同，也需要調整

### 2. Airflow 配置（必需）

```env
# Airflow 連接 ID
MYSQL_CONN_ID=mysql_default

# Airflow 配置
AIRFLOW_HOME=C:\awesung\work\airflow
AIRFLOW__CORE__DAGS_FOLDER=C:\awesung\work
AIRFLOW__CORE__EXECUTOR=LocalExecutor
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=sqlite:///C:\awesung\work\airflow\airflow.db
```

### 3. MLflow 配置（可選）

```env
# MLflow 配置
MLFLOW_TRACKING_URI=file:///c:/awesung/work/mlruns
```

## 🚀 設置步驟

### 步驟 1: 編輯環境變數文件

1. 打開 `env_template.txt` 文件
2. 找到 `DB_PASSWORD=your_actual_password_here` 這一行
3. 將 `your_actual_password_here` 替換為您的實際 MySQL 密碼

### 步驟 2: 重命名文件

將 `env_template.txt` 重命名為 `.env`：

```bash
# Windows PowerShell
Rename-Item env_template.txt .env

# 或者手動重命名
```

### 步驟 3: 驗證設置

運行以下命令驗證環境變數是否正確設置：

```bash
python -c "
import os
from dotenv import load_dotenv
load_dotenv()

print('🔍 環境變數檢查:')
print(f'DB_HOST: {os.getenv(\"DB_HOST\", \"未設置\")}')
print(f'DB_PORT: {os.getenv(\"DB_PORT\", \"未設置\")}')
print(f'DB_NAME: {os.getenv(\"DB_NAME\", \"未設置\")}')
print(f'DB_USER: {os.getenv(\"DB_USER\", \"未設置\")}')
print(f'DB_PASSWORD: {\"已設置\" if os.getenv(\"DB_PASSWORD\") else \"未設置\"}')
print(f'AIRFLOW_HOME: {os.getenv(\"AIRFLOW_HOME\", \"未設置\")}')
"
```

## 🔍 如何找到您的 MySQL 密碼

### 方法 1: 檢查現有配置
如果您之前已經成功連接過 MySQL，可以檢查：

1. **SQLTools 配置**: 在 VS Code 中查看 SQLTools 連接設置
2. **其他應用程式**: 檢查其他使用 MySQL 的應用程式配置
3. **系統環境變數**: 檢查是否已經設置了相關環境變數

### 方法 2: 測試連接
創建一個測試腳本來驗證連接：

```python
# test_db_connection.py
import pymysql
import os
from dotenv import load_dotenv

load_dotenv()

def test_connection():
    try:
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER', 'awedata'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME', 'alpaca')
        )
        print("✅ 資料庫連接成功！")
        connection.close()
        return True
    except Exception as e:
        print(f"❌ 資料庫連接失敗: {e}")
        return False

if __name__ == "__main__":
    test_connection()
```

## ⚠️ 常見問題

### 1. 密碼包含特殊字符
如果您的密碼包含特殊字符，請確保正確轉義：

```env
# 例如密碼是: my@password123
DB_PASSWORD=my@password123

# 或者使用引號
DB_PASSWORD="my@password123"
```

### 2. 資料庫主機不是 localhost
如果您的 MySQL 不是運行在本地：

```env
DB_HOST=your_mysql_server_ip
```

### 3. 端口不是 3306
如果您的 MySQL 使用不同端口：

```env
DB_PORT=3307
```

### 4. 資料庫名稱不同
如果您的資料庫名稱不是 `alpaca`：

```env
DB_NAME=your_database_name
```

## 🧪 測試設置

設置完成後，運行以下測試：

```bash
# 測試環境變數
python -c "from dotenv import load_dotenv; import os; load_dotenv(); print('DB_PASSWORD:', '已設置' if os.getenv('DB_PASSWORD') else '未設置')"

# 測試資料庫連接
python test_db_connection.py

# 測試 Airflow 配置
python simple_config_test.py
```

## 📞 需要幫助？

如果您不確定密碼或連接參數：

1. **檢查 SQLTools**: 在 VS Code 中查看您的 SQLTools 連接設置
2. **聯繫資料庫管理員**: 確認連接參數
3. **查看其他配置文件**: 檢查是否有其他應用程式使用相同的資料庫

---

**狀態**: ⚠️ 需要設置實際密碼
**最後更新**: 2025-01-28 