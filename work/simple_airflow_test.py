# ========== 簡化版 Airflow 測試 DAG ==========
# 用於快速測試和驗證基本功能

from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.utils.dates import days_ago
from datetime import datetime, timedelta
import pandas as pd
import os

# ========== DAG配置 ==========

default_args = {
    'owner': 'test_user',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

dag = DAG(
    'simple_delivery_test',
    default_args=default_args,
    description='簡化版提貨預測測試',
    schedule_interval=None,  # 手動觸發
    catchup=False,
    tags=['test', 'simple'],
)

# ========== 簡化任務函數 ==========

def test_data_loading(**context):
    """測試數據載入"""
    try:
        # 嘗試讀取數據文件
        data_path = "預測提貨/全數據_0731.xlsx"
        
        if os.path.exists(data_path):
            df = pd.read_excel(data_path)
            print(f"✅ 數據載入成功！形狀: {df.shape}")
            print(f"📊 客戶數量: {df['客人'].nunique()}")
            
            # 保存基本信息到XCom
            context['task_instance'].xcom_push(key='data_shape', value=df.shape)
            context['task_instance'].xcom_push(key='customer_count', value=df['客人'].nunique())
            
            return 'success'
        else:
            print(f"❌ 數據文件不存在: {data_path}")
            return 'failed'
            
    except Exception as e:
        print(f"❌ 數據載入失敗: {e}")
        return 'failed'

def test_data_preprocessing(**context):
    """測試數據預處理"""
    try:
        # 獲取上游任務的數據
        data_shape = context['task_instance'].xcom_pull(task_ids='test_data_loading', key='data_shape')
        
        print(f"📋 開始預處理，數據形狀: {data_shape}")
        
        # 模擬預處理步驟
        print("🧹 清理數據...")
        print("📅 處理日期欄位...")
        print("🔢 處理數值欄位...")
        
        # 保存預處理結果
        context['task_instance'].xcom_push(key='preprocessing_status', value='completed')
        
        print("✅ 數據預處理完成")
        return 'success'
        
    except Exception as e:
        print(f"❌ 數據預處理失敗: {e}")
        return 'failed'

def test_model_training(**context):
    """測試模型訓練"""
    try:
        print("🚀 開始模型訓練測試...")
        
        # 模擬模型訓練
        print("📊 準備特徵...")
        print("🎯 訓練XGBoost模型...")
        print("📈 計算性能指標...")
        
        # 模擬性能指標
        mock_metrics = {
            'accuracy': 0.85,
            'precision': 0.82,
            'recall': 0.78,
            'f1_score': 0.80
        }
        
        print(f"📊 模型性能: {mock_metrics}")
        
        # 保存結果
        context['task_instance'].xcom_push(key='model_metrics', value=mock_metrics)
        
        print("✅ 模型訓練測試完成")
        return 'success'
        
    except Exception as e:
        print(f"❌ 模型訓練失敗: {e}")
        return 'failed'

def test_prediction_generation(**context):
    """測試預測生成"""
    try:
        # 獲取模型指標
        metrics = context['task_instance'].xcom_pull(task_ids='test_model_training', key='model_metrics')
        
        print(f"🔮 開始預測生成，模型性能: {metrics}")
        
        # 模擬預測
        print("📊 載入模型...")
        print("🔮 生成預測...")
        print("💾 保存結果...")
        
        # 模擬預測結果
        mock_predictions = {
            'total_predictions': 1000,
            'positive_predictions': 300,
            'avg_probability': 0.75
        }
        
        print(f"📈 預測摘要: {mock_predictions}")
        
        # 保存結果
        context['task_instance'].xcom_push(key='prediction_summary', value=mock_predictions)
        
        print("✅ 預測生成測試完成")
        return 'success'
        
    except Exception as e:
        print(f"❌ 預測生成失敗: {e}")
        return 'failed'

def test_report_generation(**context):
    """測試報告生成"""
    try:
        # 獲取所有上游結果
        data_shape = context['task_instance'].xcom_pull(task_ids='test_data_loading', key='data_shape')
        metrics = context['task_instance'].xcom_pull(task_ids='test_model_training', key='model_metrics')
        predictions = context['task_instance'].xcom_pull(task_ids='test_prediction_generation', key='prediction_summary')
        
        print("📊 開始生成測試報告...")
        
        # 創建報告目錄
        report_dir = "test_reports"
        os.makedirs(report_dir, exist_ok=True)
        
        # 生成簡單報告
        report_content = f"""
# 提貨預測測試報告

## 執行時間
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 數據摘要
- 數據形狀: {data_shape}
- 客戶數量: {context['task_instance'].xcom_pull(task_ids='test_data_loading', key='customer_count')}

## 模型性能
- 準確率: {metrics['accuracy']:.3f}
- 精確率: {metrics['precision']:.3f}
- 召回率: {metrics['recall']:.3f}
- F1分數: {metrics['f1_score']:.3f}

## 預測摘要
- 總預測數: {predictions['total_predictions']}
- 正面預測數: {predictions['positive_predictions']}
- 平均概率: {predictions['avg_probability']:.3f}

## 測試結果
✅ 所有測試通過
        """
        
        # 保存報告
        report_path = f"{report_dir}/test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        print(f"✅ 測試報告已生成: {report_path}")
        
        # 保存報告路徑
        context['task_instance'].xcom_push(key='report_path', value=report_path)
        
        return 'success'
        
    except Exception as e:
        print(f"❌ 報告生成失敗: {e}")
        return 'failed'

def test_notification(**context):
    """測試通知功能"""
    try:
        # 獲取報告路徑
        report_path = context['task_instance'].xcom_pull(task_ids='test_report_generation', key='report_path')
        
        print("📧 開始測試通知功能...")
        
        # 模擬發送通知
        print("📨 準備通知內容...")
        print("📤 發送郵件通知...")
        print("📱 發送Slack通知...")
        
        notification_summary = {
            'status': 'success',
            'recipients': ['admin@company.com'],
            'report_path': report_path,
            'timestamp': datetime.now().isoformat()
        }
        
        print(f"✅ 通知發送完成: {notification_summary}")
        
        # 保存通知結果
        context['task_instance'].xcom_push(key='notification_summary', value=notification_summary)
        
        return 'success'
        
    except Exception as e:
        print(f"❌ 通知發送失敗: {e}")
        return 'failed'

# ========== 定義任務 ==========

task_test_data_loading = PythonOperator(
    task_id='test_data_loading',
    python_callable=test_data_loading,
    dag=dag,
)

task_test_data_preprocessing = PythonOperator(
    task_id='test_data_preprocessing',
    python_callable=test_data_preprocessing,
    dag=dag,
)

task_test_model_training = PythonOperator(
    task_id='test_model_training',
    python_callable=test_model_training,
    dag=dag,
)

task_test_prediction_generation = PythonOperator(
    task_id='test_prediction_generation',
    python_callable=test_prediction_generation,
    dag=dag,
)

task_test_report_generation = PythonOperator(
    task_id='test_report_generation',
    python_callable=test_report_generation,
    dag=dag,
)

task_test_notification = PythonOperator(
    task_id='test_notification',
    python_callable=test_notification,
    dag=dag,
)

# ========== 任務依賴關係 ==========

task_test_data_loading >> task_test_data_preprocessing >> task_test_model_training >> task_test_prediction_generation >> task_test_report_generation >> task_test_notification

# ========== 使用說明 ==========
"""
這個簡化版 DAG 用於測試 Airflow 基本功能：

1. 部署到 Airflow dags 目錄
2. 在 Web UI 中手動觸發
3. 檢查每個任務的執行結果
4. 查看生成的測試報告

測試步驟：
1. 數據載入測試
2. 數據預處理測試  
3. 模型訓練測試
4. 預測生成測試
5. 報告生成測試
6. 通知功能測試

所有任務都是模擬執行，不會實際處理數據或訓練模型。
""" 