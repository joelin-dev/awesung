from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator
from airflow.operators.bash import BashOperator
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
import json

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def prepare_data(**context):
    """準備共用數據"""
    # 創建模擬數據
    np.random.seed(42)
    n_samples = 1000
    
    data = pd.DataFrame({
        'feature1': np.random.normal(0, 1, n_samples),
        'feature2': np.random.normal(0, 1, n_samples),
        'feature3': np.random.choice(['A', 'B', 'C'], n_samples),
        'feature4': np.random.choice(['X', 'Y', 'Z'], n_samples),
        'target': np.random.choice([0, 1], n_samples, p=[0.3, 0.7])
    })
    
    # 保存數據
    data.to_csv('/opt/airflow/reports/shared_data.csv', index=False)
    
    context['task_instance'].xcom_push(key='data_path', value='/opt/airflow/reports/shared_data.csv')
    context['task_instance'].xcom_push(key='data_shape', value=data.shape)
    
    return f"數據準備完成，形狀: {data.shape}"

def train_xgboost_model(**context):
    """XGBoost 模型專用 Operator - 使用 GPU 加速"""
    data_path = context['task_instance'].xcom_pull(key='data_path')
    df = pd.read_csv(data_path)
    
    # XGBoost 特定配置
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
    
    # 特徵工程
    X = pd.get_dummies(df[['feature1', 'feature2', 'feature3', 'feature4']])
    y = df['target']
    
    # 訓練
    model.fit(X, y)
    
    # 保存模型
    import joblib
    model_path = '/opt/airflow/reports/xgboost_model.pkl'
    joblib.dump(model, model_path)
    
    # 預測
    predictions = model.predict(X)
    accuracy = (predictions == y).mean()
    
    context['task_instance'].xcom_push(key='xgboost_model_path', value=model_path)
    context['task_instance'].xcom_push(key='xgboost_accuracy', value=accuracy)
    
    return f"XGBoost 模型訓練完成，準確率: {accuracy:.4f}"

def train_random_forest_model(**context):
    """Random Forest 模型專用 Operator - 並行處理"""
    data_path = context['task_instance'].xcom_pull(key='data_path')
    df = pd.read_csv(data_path)
    
    # Random Forest 特定配置 - 使用多核心
    model = RandomForestClassifier(
        n_estimators=100,
        max_depth=10,
        n_jobs=-1,  # 使用所有 CPU 核心
        random_state=42,
        bootstrap=True,
        oob_score=True  # 使用 OOB 評分
    )
    
    # 特徵工程
    X = pd.get_dummies(df[['feature1', 'feature2', 'feature3', 'feature4']])
    y = df['target']
    
    # 訓練
    model.fit(X, y)
    
    # 保存模型
    import joblib
    model_path = '/opt/airflow/reports/random_forest_model.pkl'
    joblib.dump(model, model_path)
    
    # 預測
    predictions = model.predict(X)
    accuracy = (predictions == y).mean()
    oob_score = model.oob_score_
    
    context['task_instance'].xcom_push(key='rf_model_path', value=model_path)
    context['task_instance'].xcom_push(key='rf_accuracy', value=accuracy)
    context['task_instance'].xcom_push(key='rf_oob_score', value=oob_score)
    
    return f"Random Forest 模型訓練完成，準確率: {accuracy:.4f}, OOB分數: {oob_score:.4f}"

def train_logistic_regression_model(**context):
    """Logistic Regression 模型專用 Operator - 快速線性模型"""
    data_path = context['task_instance'].xcom_pull(key='data_path')
    df = pd.read_csv(data_path)
    
    # Logistic Regression 特定配置
    model = LogisticRegression(
        max_iter=1000,
        random_state=42,
        solver='lbfgs',
        C=1.0
    )
    
    # 特徵工程
    X = pd.get_dummies(df[['feature1', 'feature2', 'feature3', 'feature4']])
    y = df['target']
    
    # 訓練
    model.fit(X, y)
    
    # 保存模型
    import joblib
    model_path = '/opt/airflow/reports/logistic_regression_model.pkl'
    joblib.dump(model, model_path)
    
    # 預測
    predictions = model.predict(X)
    accuracy = (predictions == y).mean()
    
    context['task_instance'].xcom_push(key='lr_model_path', value=model_path)
    context['task_instance'].xcom_push(key='lr_accuracy', value=accuracy)
    
    return f"Logistic Regression 模型訓練完成，準確率: {accuracy:.4f}"

def train_gradient_boosting_model(**context):
    """Gradient Boosting 模型專用 Operator - 自定義損失函數"""
    data_path = context['task_instance'].xcom_pull(key='data_path')
    df = pd.read_csv(data_path)
    
    # Gradient Boosting 特定配置
    model = GradientBoostingClassifier(
        n_estimators=100,
        max_depth=6,
        learning_rate=0.1,
        subsample=0.8,
        random_state=42,
        loss='deviance'  # 自定義損失函數
    )
    
    # 特徵工程
    X = pd.get_dummies(df[['feature1', 'feature2', 'feature3', 'feature4']])
    y = df['target']
    
    # 訓練
    model.fit(X, y)
    
    # 保存模型
    import joblib
    model_path = '/opt/airflow/reports/gradient_boosting_model.pkl'
    joblib.dump(model, model_path)
    
    # 預測
    predictions = model.predict(X)
    accuracy = (predictions == y).mean()
    
    context['task_instance'].xcom_push(key='gb_model_path', value=model_path)
    context['task_instance'].xcom_push(key='gb_accuracy', value=accuracy)
    
    return f"Gradient Boosting 模型訓練完成，準確率: {accuracy:.4f}"

def compare_models(**context):
    """比較所有模型的結果 - 共用 Operator"""
    # 獲取所有模型的結果
    xgboost_acc = context['task_instance'].xcom_pull(key='xgboost_accuracy')
    rf_acc = context['task_instance'].xcom_pull(key='rf_accuracy')
    lr_acc = context['task_instance'].xcom_pull(key='lr_accuracy')
    gb_acc = context['task_instance'].xcom_pull(key='gb_accuracy')
    rf_oob = context['task_instance'].xcom_pull(key='rf_oob_score')
    
    # 創建比較結果
    comparison = {
        'XGBoost': {
            'accuracy': xgboost_acc,
            'model_path': context['task_instance'].xcom_pull(key='xgboost_model_path'),
            'description': 'GPU加速的梯度提升'
        },
        'RandomForest': {
            'accuracy': rf_acc,
            'oob_score': rf_oob,
            'model_path': context['task_instance'].xcom_pull(key='rf_model_path'),
            'description': '多核心並行處理'
        },
        'LogisticRegression': {
            'accuracy': lr_acc,
            'model_path': context['task_instance'].xcom_pull(key='lr_model_path'),
            'description': '快速線性模型'
        },
        'GradientBoosting': {
            'accuracy': gb_acc,
            'model_path': context['task_instance'].xcom_pull(key='gb_model_path'),
            'description': '自定義損失函數'
        }
    }
    
    # 找出最佳模型
    best_model = max(comparison.items(), key=lambda x: x[1]['accuracy'])
    
    # 保存比較結果
    comparison_path = '/opt/airflow/reports/model_comparison.json'
    with open(comparison_path, 'w') as f:
        json.dump(comparison, f, indent=2)
    
    # 創建摘要報告
    summary = f"""
# 多模型比較結果

## 模型性能排名
1. {best_model[0]}: {best_model[1]['accuracy']:.4f} ({best_model[1]['description']})
2. RandomForest: {rf_acc:.4f} (OOB: {rf_oob:.4f})
3. GradientBoosting: {gb_acc:.4f}
4. LogisticRegression: {lr_acc:.4f}

## 最佳模型
{best_model[0]} 表現最佳，準確率為 {best_model[1]['accuracy']:.4f}
模型路徑: {best_model[1]['model_path']}
    """
    
    summary_path = '/opt/airflow/reports/model_comparison_summary.txt'
    with open(summary_path, 'w', encoding='utf-8') as f:
        f.write(summary)
    
    context['task_instance'].xcom_push(key='best_model', value=best_model[0])
    context['task_instance'].xcom_push(key='best_accuracy', value=best_model[1]['accuracy'])
    context['task_instance'].xcom_push(key='comparison_path', value=comparison_path)
    
    return f"模型比較完成！最佳模型: {best_model[0]} (準確率: {best_model[1]['accuracy']:.4f})"

def deploy_best_model(**context):
    """部署最佳模型 - 共用 Operator"""
    best_model_name = context['task_instance'].xcom_pull(key='best_model')
    best_accuracy = context['task_instance'].xcom_pull(key='best_accuracy')
    
    # 獲取最佳模型路徑
    model_path_key = f'{best_model_name.lower().replace(" ", "_")}_model_path'
    best_model_path = context['task_instance'].xcom_pull(key=model_path_key)
    
    # 部署邏輯（這裡只是複製到生產目錄）
    import shutil
    production_path = f'/opt/airflow/reports/production/{best_model_name.lower()}_model.pkl'
    
    # 確保目錄存在
    import os
    os.makedirs('/opt/airflow/reports/production', exist_ok=True)
    
    # 複製模型
    shutil.copy2(best_model_path, production_path)
    
    # 創建部署報告
    deployment_info = {
        'deployed_model': best_model_name,
        'accuracy': best_accuracy,
        'deployment_time': datetime.now().isoformat(),
        'model_path': production_path,
        'status': 'deployed'
    }
    
    deployment_path = '/opt/airflow/reports/deployment_info.json'
    with open(deployment_path, 'w') as f:
        json.dump(deployment_info, f, indent=2)
    
    context['task_instance'].xcom_push(key='deployed_model_path', value=production_path)
    
    return f"最佳模型 {best_model_name} 已部署到生產環境，準確率: {best_accuracy:.4f}"

# 創建 DAG
dag = DAG(
    'advanced_multi_model_example',
    default_args=default_args,
    description='展示 Airflow 多模型運行優勢的進階範例',
    schedule_interval=timedelta(days=1),
    catchup=False,
    tags=['multi-model', 'advanced', 'example'],
)

# 定義任務
start = DummyOperator(task_id='start', dag=dag)

prepare_data_task = PythonOperator(
    task_id='prepare_data',
    python_callable=prepare_data,
    dag=dag,
)

# 並行訓練多個模型
train_xgboost = PythonOperator(
    task_id='train_xgboost_model',
    python_callable=train_xgboost_model,
    dag=dag,
)

train_random_forest = PythonOperator(
    task_id='train_random_forest_model',
    python_callable=train_random_forest_model,
    dag=dag,
)

train_logistic_regression = PythonOperator(
    task_id='train_logistic_regression_model',
    python_callable=train_logistic_regression_model,
    dag=dag,
)

train_gradient_boosting = PythonOperator(
    task_id='train_gradient_boosting_model',
    python_callable=train_gradient_boosting_model,
    dag=dag,
)

# 共用 Operator
compare_models_task = PythonOperator(
    task_id='compare_models',
    python_callable=compare_models,
    dag=dag,
)

deploy_best_model_task = PythonOperator(
    task_id='deploy_best_model',
    python_callable=deploy_best_model,
    dag=dag,
)

end = DummyOperator(task_id='end', dag=dag)

# 設置任務依賴
start >> prepare_data_task

# 並行執行多個模型訓練
prepare_data_task >> [train_xgboost, train_random_forest, train_logistic_regression, train_gradient_boosting]

# 所有模型訓練完成後，比較結果
[train_xgboost, train_random_forest, train_logistic_regression, train_gradient_boosting] >> compare_models_task

# 部署最佳模型
compare_models_task >> deploy_best_model_task >> end


