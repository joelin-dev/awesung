from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def simple_task():
    print("這是一個簡單的測試任務")
    return "任務完成"

def data_extraction_task():
    print("模擬資料提取")
    return "資料提取完成"

def data_preprocessing_task():
    print("模擬資料預處理")
    return "資料預處理完成"

def model_training_task():
    print("模擬模型訓練")
    return "模型訓練完成"

def prediction_task():
    print("模擬預測")
    return "預測完成"

def report_generation_task():
    print("模擬報告生成")
    return "報告生成完成"

# 創建 DAG
dag = DAG(
    'simple_delivery_prediction',
    default_args=default_args,
    description='簡化版送貨預測流程',
    schedule_interval=timedelta(days=1),
    catchup=False,
    tags=['delivery', 'prediction', 'test'],
)

# 定義任務
start = DummyOperator(task_id='start', dag=dag)

extract_data = PythonOperator(
    task_id='extract_data',
    python_callable=data_extraction_task,
    dag=dag,
)

preprocess_data = PythonOperator(
    task_id='preprocess_data',
    python_callable=data_preprocessing_task,
    dag=dag,
)

train_model = PythonOperator(
    task_id='train_model',
    python_callable=model_training_task,
    dag=dag,
)

make_predictions = PythonOperator(
    task_id='make_predictions',
    python_callable=prediction_task,
    dag=dag,
)

generate_report = PythonOperator(
    task_id='generate_report',
    python_callable=report_generation_task,
    dag=dag,
)

end = DummyOperator(task_id='end', dag=dag)

# 設置任務依賴
start >> extract_data >> preprocess_data >> train_model >> make_predictions >> generate_report >> end 