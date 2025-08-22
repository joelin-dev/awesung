# Airflow 多模型運行優勢詳解

## 概述

Airflow 在機器學習工作流程中具有獨特的優勢，特別是在多模型訓練和比較方面。本文檔詳細說明 Airflow 如何實現一次運行多個模型，並針對不同模型設計不同的 Operator，同時共用同一個 Operator。

## 1. 一次運行多個模型

### 1.1 並行執行優勢

```python
# 並行訓練多個模型
prepare_data_task >> [train_xgboost, train_random_forest, train_logistic_regression, train_gradient_boosting]
```

**優勢：**
- **時間效率**：多個模型可以同時訓練，大幅縮短總執行時間
- **資源利用**：充分利用多核 CPU 和 GPU 資源
- **獨立性**：每個模型的失敗不會影響其他模型

### 1.2 實際應用場景

在您的 `delivery_prediction_working.py` 中：

```python
experiments = [
    {
        'name': 'XGBoost_Original_clean',
        'model': XGBClassifier(...),
        'description': 'XGBoost (你之前的成功配置)',
        'use_weights': True
    },
    {
        'name': 'RandomForest_clean',
        'model': RandomForestClassifier(...),
        'description': 'RandomForest (基線模型)',
        'use_weights': True
    },
    # ... 更多模型
]
```

## 2. 針對不同模型設計不同的 Operator

### 2.1 XGBoost 專用 Operator

```python
def train_xgboost_model(**context):
    """XGBoost 模型專用 Operator - 使用 GPU 加速"""
    model = XGBClassifier(
        n_estimators=200,
        max_depth=8,
        learning_rate=0.1,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
        tree_method='hist',  # 使用 GPU 友好的方法
        gpu_id=0  # 如果有 GPU
    )
```

**特點：**
- GPU 加速配置
- 特定的超參數調優
- 記憶體優化設置

### 2.2 Random Forest 專用 Operator

```python
def train_random_forest_model(**context):
    """Random Forest 模型專用 Operator - 並行處理"""
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        n_jobs=-1,  # 使用所有 CPU 核心
        random_state=42,
        bootstrap=True,
        oob_score=True  # 使用 OOB 評分
    )
```

**特點：**
- 多核心並行處理
- OOB (Out-of-Bag) 評分
- 自舉採樣配置

### 2.3 Logistic Regression 專用 Operator

```python
def train_logistic_regression_model(**context):
    """Logistic Regression 模型專用 Operator - 快速線性模型"""
    model = LogisticRegression(
        max_iter=1000,
        random_state=42,
        solver='lbfgs',
        C=1.0
    )
```

**特點：**
- 快速訓練
- 線性模型特性
- 正則化參數調優

## 3. 共用同一個 Operator

### 3.1 數據準備共用

```python
def prepare_data(**context):
    """準備共用數據"""
    # 創建模擬數據
    data = pd.DataFrame({...})
    
    # 保存數據供所有模型使用
    data.to_csv('/opt/airflow/reports/shared_data.csv', index=False)
    
    context['task_instance'].xcom_push(key='data_path', value='/opt/airflow/reports/shared_data.csv')
```

### 3.2 模型比較共用

```python
def compare_models(**context):
    """比較所有模型的結果 - 共用 Operator"""
    # 獲取所有模型的結果
    xgboost_acc = context['task_instance'].xcom_pull(key='xgboost_accuracy')
    rf_acc = context['task_instance'].xcom_pull(key='rf_accuracy')
    lr_acc = context['task_instance'].xcom_pull(key='lr_accuracy')
    gb_acc = context['task_instance'].xcom_pull(key='gb_accuracy')
    
    # 統一的比較邏輯
    comparison = {...}
    best_model = max(comparison.items(), key=lambda x: x[1]['accuracy'])
```

### 3.3 模型部署共用

```python
def deploy_best_model(**context):
    """部署最佳模型 - 共用 Operator"""
    best_model_name = context['task_instance'].xcom_pull(key='best_model')
    best_accuracy = context['task_instance'].xcom_pull(key='best_accuracy')
    
    # 統一的部署邏輯
    production_path = f'/opt/airflow/reports/production/{best_model_name.lower()}_model.pkl'
    shutil.copy2(best_model_path, production_path)
```

## 4. 實際優勢對比

### 4.1 傳統方式 vs Airflow 方式

| 方面 | 傳統方式 | Airflow 方式 |
|------|----------|--------------|
| **執行方式** | 順序執行 | 並行執行 |
| **時間效率** | 慢（累加時間） | 快（最大時間） |
| **資源利用** | 低 | 高 |
| **錯誤處理** | 影響後續 | 獨立處理 |
| **可擴展性** | 困難 | 容易 |
| **監控** | 分散 | 集中 |

### 4.2 性能提升示例

假設有 4 個模型，每個訓練時間為 10 分鐘：

- **傳統順序執行**：10 + 10 + 10 + 10 = 40 分鐘
- **Airflow 並行執行**：max(10, 10, 10, 10) = 10 分鐘
- **效率提升**：75%

## 5. 進階應用場景

### 5.1 動態模型選擇

```python
def dynamic_model_selection(**context):
    """根據數據特性動態選擇模型"""
    data_characteristics = context['task_instance'].xcom_pull(key='data_characteristics')
    
    if data_characteristics['size'] > 10000:
        # 大數據集使用 XGBoost
        return 'train_xgboost_model'
    elif data_characteristics['categorical_ratio'] > 0.5:
        # 高分類特徵使用 Random Forest
        return 'train_random_forest_model'
    else:
        # 其他情況使用 Logistic Regression
        return 'train_logistic_regression_model'
```

### 5.2 條件執行

```python
# 根據條件決定是否執行某些模型
if context['dag_run'].conf.get('include_xgboost', True):
    prepare_data_task >> train_xgboost >> compare_models_task
else:
    prepare_data_task >> compare_models_task
```

### 5.3 資源優化

```python
# 為不同模型分配不同資源
train_xgboost = PythonOperator(
    task_id='train_xgboost_model',
    python_callable=train_xgboost_model,
    dag=dag,
    pool='gpu_pool',  # 使用 GPU 資源池
    pool_slots=1
)

train_logistic_regression = PythonOperator(
    task_id='train_logistic_regression_model',
    python_callable=train_logistic_regression_model,
    dag=dag,
    pool='cpu_pool',  # 使用 CPU 資源池
    pool_slots=2
)
```

## 6. 最佳實踐

### 6.1 模組化設計

```python
# 將模型配置分離
MODEL_CONFIGS = {
    'xgboost': {
        'n_estimators': 200,
        'max_depth': 8,
        'learning_rate': 0.1,
        'gpu_id': 0
    },
    'random_forest': {
        'n_estimators': 100,
        'max_depth': 10,
        'n_jobs': -1,
        'oob_score': True
    }
}

def get_model_config(model_name):
    return MODEL_CONFIGS.get(model_name, {})
```

### 6.2 錯誤處理

```python
def train_model_with_retry(**context):
    """帶重試機制的模型訓練"""
    try:
        # 模型訓練邏輯
        return train_model(**context)
    except Exception as e:
        # 記錄錯誤並重試
        context['task_instance'].xcom_push(key='error', value=str(e))
        raise e
```

### 6.3 監控和日誌

```python
def train_model_with_monitoring(**context):
    """帶監控的模型訓練"""
    start_time = datetime.now()
    
    # 模型訓練
    result = train_model(**context)
    
    # 記錄執行時間
    execution_time = (datetime.now() - start_time).total_seconds()
    context['task_instance'].xcom_push(key='execution_time', value=execution_time)
    
    return result
```

## 7. 總結

Airflow 的多模型運行優勢主要體現在：

1. **並行執行**：大幅提升效率
2. **專用優化**：針對不同模型特性優化
3. **代碼重用**：共用通用邏輯
4. **靈活配置**：動態調整執行策略
5. **統一監控**：集中管理所有模型
6. **錯誤隔離**：單個模型失敗不影響整體

這些優勢使得 Airflow 成為機器學習工作流程的理想選擇，特別是在需要訓練和比較多個模型的場景中。


