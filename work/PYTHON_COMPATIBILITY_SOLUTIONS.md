# 🔧 Python 3.13 兼容性問題解決方案

## 📋 問題描述

您遇到的錯誤：
```
TypeError: 'module' object is not callable
```

這是因為 Python 3.13 與 Airflow 2.7.1 中的 `pendulum` 庫存在兼容性問題。

## 🎯 解決方案

### 方案 1: 使用修復版啟動腳本（推薦）

我已經為您創建了一個修復版本的啟動腳本：

```bash
python start_airflow_fixed.py
```

這個腳本會：
1. 自動設置環境變數
2. 修復 pendulum 兼容性問題
3. 初始化 Airflow 資料庫
4. 創建用戶
5. 啟動 Web 服務器

### 方案 2: 手動修復步驟

如果您想手動修復，請按以下步驟：

#### 步驟 1: 重新安裝 pendulum
```bash
pip uninstall pendulum -y
pip install pendulum==2.1.2
```

#### 步驟 2: 創建補丁文件
創建 `pendulum_patch.py`：
```python
import sys
import types

def patch_pendulum():
    try:
        import pendulum
        
        # 修復 timezone 調用問題
        if hasattr(pendulum, 'tz') and isinstance(pendulum.tz, types.ModuleType):
            if not callable(getattr(pendulum.tz, 'timezone', None)):
                def timezone(name):
                    return pendulum.timezone(name)
                pendulum.tz.timezone = timezone
        
        return True
    except Exception as e:
        print(f"補丁失敗: {e}")
        return False

# 應用補丁
patch_pendulum()
```

#### 步驟 3: 設置環境變數
```powershell
$env:AIRFLOW_HOME="C:\awesung\work\airflow"
$env:AIRFLOW__CORE__DAGS_FOLDER="C:\awesung\work"
$env:AIRFLOW__CORE__EXECUTOR="LocalExecutor"
$env:AIRFLOW__DATABASE__SQL_ALCHEMY_CONN="sqlite:///C:\awesung\work\airflow\airflow.db"
$env:AIRFLOW__CORE__LOAD_EXAMPLES="False"
```

#### 步驟 4: 應用補丁並啟動
```bash
python pendulum_patch.py
airflow webserver --port 8080
```

### 方案 3: 使用包裝腳本

使用 `airflow_wrapper.py`：
```bash
python airflow_wrapper.py webserver --port 8080
```

### 方案 4: 降級 Python 版本

如果上述方案都不行，可以考慮降級到 Python 3.11：

```bash
# 安裝 Python 3.11
# 創建虛擬環境
python3.11 -m venv airflow_env
# 激活環境
airflow_env\Scripts\activate
# 安裝 Airflow
pip install apache-airflow==2.7.1
```

## 🧪 測試修復

### 測試 1: 檢查 pendulum 修復
```bash
python pendulum_patch.py
```

### 測試 2: 測試 Airflow 導入
```python
import pendulum_patch
pendulum_patch.patch_pendulum()
import airflow
print(f"Airflow 版本: {airflow.__version__}")
```

### 測試 3: 啟動 Web 服務器
```bash
python start_airflow_fixed.py
```

## 📊 驗證步驟

1. **啟動成功**: 腳本運行無錯誤
2. **Web 界面**: 訪問 http://localhost:8080
3. **登入**: 使用 admin/admin
4. **DAG 檢查**: 查找 `delivery_prediction_pipeline`

## 🔍 故障排除

### 常見問題

1. **pendulum 安裝失敗**
   ```bash
   pip install --force-reinstall pendulum==2.1.2
   ```

2. **補丁應用失敗**
   - 檢查 Python 版本
   - 確認 pendulum 已安裝

3. **Airflow 命令失敗**
   - 檢查環境變數設置
   - 確認資料庫初始化

4. **端口被佔用**
   ```bash
   airflow webserver --port 8081
   ```

### 日誌檢查

```bash
# 檢查 Airflow 日誌
tail -f C:\awesung\work\airflow\logs\webserver\*.log
```

## 📁 相關文件

- `start_airflow_fixed.py` - 修復版啟動腳本
- `pendulum_patch.py` - pendulum 補丁
- `airflow_wrapper.py` - Airflow 包裝腳本
- `fix_pendulum_issue.py` - 自動修復工具

## 🎯 推薦操作順序

1. **立即嘗試**: `python start_airflow_fixed.py`
2. **如果失敗**: 手動執行方案 2
3. **如果仍失敗**: 考慮降級 Python 版本

## 📞 支援

如果所有方案都失敗：

1. **檢查 Python 版本**: `python --version`
2. **檢查 Airflow 版本**: `pip show apache-airflow`
3. **檢查 pendulum 版本**: `pip show pendulum`
4. **查看完整錯誤日誌**

---

**狀態**: 🔧 需要修復 Python 兼容性問題
**最後更新**: 2025-01-28
**推薦方案**: `python start_airflow_fixed.py` 