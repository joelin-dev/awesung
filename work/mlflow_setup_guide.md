# MLflow 實驗追蹤設置指南

## 1. 安裝 MLflow

```bash
pip install mlflow
```

## 2. 啟動 MLflow UI

在終端機中執行：

```bash
mlflow ui
```

然後在瀏覽器中打開：`http://localhost:5000`

## 3. 在您的 Jupyter Notebook 中使用

```python
# 導入實驗追蹤模組
from run_experiments import run_mlflow_experiments, compare_experiments

# 假設您已經有 df_model 資料
# 運行所有實驗
run_mlflow_experiments(df_model)

# 比較實驗結果
comparison_results = compare_experiments()
```

## 4. 實驗設計

我們將運行 4 個實驗來比較不同優化策略：

### 實驗 1: 基準模型 (baseline_model)
- 使用原始特徵
- 無客戶權重
- 無客戶訂單量特徵

### 實驗 2: 客戶權重優化 (customer_weighting)
- 使用原始特徵
- **啟用客戶權重**：
  - COSTWAY: 3.0
  - 艾威克斯: 2.5
  - BG棒谷: 2.0
  - XINCHENG FUTURE: 1.8
  - Linkw: 1.5
- 無客戶訂單量特徵

### 實驗 3: 客戶訂單量特徵 (customer_order_features)
- **新增客戶訂單量特徵**：
  - customer_total_orders: 客戶總訂單量
  - customer_daily_orders: 客戶每日訂單量
  - customer_weekly_orders: 客戶每週訂單量
  - customer_tier: 客戶分層 (VIP/Premium/Regular/Small)
- 無客戶權重

### 實驗 4: 組合優化 (combined_optimization)
- 客戶權重 + 客戶訂單量特徵
- 最佳組合策略

## 5. 追蹤的指標

### 整體指標
- overall_accuracy: 整體準確率
- overall_precision: 整體精確率
- overall_recall: 整體召回率
- overall_f1_score: 整體 F1 分數
- overall_roc_auc: 整體 ROC AUC

### 客戶特定指標
- important_customers_accuracy: 重要客戶準確率
- general_customers_accuracy: 一般客戶準確率
- accuracy_gap: 準確率差距

## 6. 查看實驗結果

### 在 MLflow UI 中
1. 打開 `http://localhost:5000`
2. 點擊實驗 "pickup_prediction_optimization"
3. 查看所有運行的詳細資訊

### 在 Python 中
```python
import mlflow

# 獲取實驗結果
experiment = mlflow.get_experiment_by_name("pickup_prediction_optimization")
runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])

# 查看所有指標
print(runs[['tags.mlflow.runName', 'metrics.overall_accuracy', 'metrics.important_customers_accuracy']])
```

## 7. 自定義實驗

您可以修改 `run_experiments.py` 中的參數：

```python
# 修改客戶權重
customer_weights = {
    'COSTWAY': 5.0,  # 增加權重
    '艾威克斯': 3.0,
    # ... 其他客戶
}

# 修改客戶分層標準
def categorize_customer(orders):
    if orders >= 2000:  # 調整閾值
        return 'VIP'
    elif orders >= 1000:
        return 'Premium'
    # ...
```

## 8. 最佳實踐

1. **每次修改後重新運行實驗** - 確保比較的公平性
2. **記錄實驗目的** - 在 MLflow 中添加標籤說明實驗目的
3. **保存重要模型** - 使用 `mlflow.log_model()` 保存最佳模型
4. **定期清理** - 刪除不需要的實驗運行

## 9. 故障排除

### 常見問題
1. **MLflow UI 無法啟動** - 檢查端口 5000 是否被佔用
2. **實驗結果不顯示** - 確保實驗名稱正確
3. **權重不生效** - 檢查 sample_weight 參數是否正確傳遞

### 調試技巧
```python
# 檢查資料
print(f"資料形狀: {df_model.shape}")
print(f"重要客戶數量: {df_model[df_model['客人'].isin(important_customers)].shape[0]}")

# 檢查權重
print(f"權重分佈: {df_model['sample_weight'].value_counts()}")
``` 