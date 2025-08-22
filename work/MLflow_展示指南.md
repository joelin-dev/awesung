# MLflow 展示指南

## 🎯 目標
讓您的MLflow實驗可以展示給其他人查看

## 📋 當前狀況
您的MLflow目前使用本地文件系統存儲（`file:///c:/awesung/work/mlruns`），只能在本機查看。

## 🚀 解決方案

### 方案1：啟動MLflow UI服務器（推薦）

#### 方法1：使用批處理文件（最簡單）
1. 雙擊運行 `start_mlflow.bat`
2. 等待服務器啟動
3. 在瀏覽器中打開 `http://localhost:5000`
4. 其他人可以通過 `http://[您的IP地址]:5000` 訪問

#### 方法2：使用Python腳本
```bash
python start_mlflow_server.py
```

#### 方法3：手動啟動
```bash
mlflow ui --host 0.0.0.0 --port 5000 --backend-store-uri file:///c:/awesung/work/mlruns
```

### 方案2：使用雲端MLflow服務

#### 使用Databricks MLflow（免費）
1. 註冊 [Databricks Community Edition](https://community.cloud.databricks.com/)
2. 創建MLflow實驗
3. 獲取追蹤URI
4. 修改您的代碼：

```python
import mlflow

# 設置雲端追蹤URI
mlflow.set_tracking_uri("databricks")
mlflow.set_experiment("/Users/your-email/experiment-name")

# 您的實驗代碼...
```

#### 使用其他MLflow託管服務
- [Weights & Biases](https://wandb.ai/)
- [Comet ML](https://www.comet.ml/)
- [Neptune](https://neptune.ai/)

### 方案3：導出實驗結果

#### 導出為HTML報告
```python
import mlflow
import pandas as pd

# 獲取實驗結果
experiment = mlflow.get_experiment_by_name("your_experiment_name")
runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])

# 創建HTML報告
html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>MLflow 實驗結果</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
        .metric {{ font-weight: bold; color: #2196F3; }}
    </style>
</head>
<body>
    <h1>MLflow 實驗結果報告</h1>
    <p>生成時間: {pd.Timestamp.now()}</p>
    
    <h2>實驗概覽</h2>
    <table>
        <tr>
            <th>實驗名稱</th>
            <th>運行次數</th>
            <th>最佳F1分數</th>
            <th>最佳準確率</th>
        </tr>
        <tr>
            <td>{experiment.name}</td>
            <td>{len(runs)}</td>
            <td class="metric">{runs['metrics.overall_f1_score'].max():.4f}</td>
            <td class="metric">{runs['metrics.overall_accuracy'].max():.4f}</td>
        </tr>
    </table>
    
    <h2>詳細結果</h2>
    {runs.to_html()}
</body>
</html>
"""

# 保存HTML文件
with open('mlflow_report.html', 'w', encoding='utf-8') as f:
    f.write(html_content)

print("✅ HTML報告已生成: mlflow_report.html")
```

#### 導出為Excel報告
```python
# 導出實驗結果到Excel
runs.to_excel('mlflow_experiment_results.xlsx', index=False)
print("✅ Excel報告已生成: mlflow_experiment_results.xlsx")
```

## 🔧 配置說明

### 網絡配置
- **端口5000**：確保防火牆允許5000端口
- **IP地址**：其他人需要知道您的IP地址
- **網絡**：確保在同一網絡或可以互相訪問

### 安全考慮
- 只允許信任的人訪問
- 考慮使用VPN或SSH隧道
- 定期檢查訪問日誌

## 📊 您的實驗內容

根據您的代碼，您的MLflow實驗包含：

### 實驗類型
1. **無權重模型** (`no_weights`)
2. **有權重模型** (`with_weights`)
3. **平衡權重模型** (`balanced_weights`)
4. **XGBoost原始清理模型** (`XGBoost_Original_clean`)
5. **GradientBoosting模型** (`GradientBoosting_clean`)

### 追蹤指標
- 整體準確率 (`overall_accuracy`)
- F1分數 (`overall_f1_score`)
- ROC-AUC (`overall_roc_auc`)
- 精確率 (`overall_precision`)
- 召回率 (`overall_recall`)

### 客戶權重系統
- COSTWAY: 5.0 (最大權重)
- 其他客戶: 1.0-5.0 (基於訂單量)

## 🎯 最佳實踐

### 展示前準備
1. **清理實驗**：刪除失敗的運行
2. **標記重要實驗**：使用標籤標記最佳模型
3. **準備說明**：為每個實驗添加描述

### 展示技巧
1. **重點突出**：強調最佳模型和關鍵指標
2. **比較分析**：展示不同策略的效果
3. **業務價值**：解釋模型對業務的影響

### 維護建議
1. **定期備份**：備份mlruns目錄
2. **版本控制**：記錄重要的實驗版本
3. **文檔更新**：保持實驗文檔的最新狀態

## 🆘 故障排除

### 常見問題
1. **端口被佔用**：使用其他端口 `--port 5001`
2. **防火牆阻擋**：檢查Windows防火牆設置
3. **MLflow未安裝**：運行 `pip install mlflow`

### 調試命令
```bash
# 檢查端口使用情況
netstat -an | findstr :5000

# 檢查MLflow安裝
python -c "import mlflow; print(mlflow.__version__)"

# 檢查mlruns目錄
dir mlruns
```

## 📞 聯繫支持
如果遇到問題，請檢查：
1. MLflow版本是否最新
2. Python環境是否正確
3. 網絡連接是否正常
4. 防火牆設置是否允許

---

**祝您展示成功！** 🎉 