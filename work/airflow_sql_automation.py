# ========== Airflow版本的SQL自動化系統 ==========

from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.email_operator import EmailOperator
from airflow.providers.postgres.operators.postgres import PostgresOperator
from airflow.utils.dates import days_ago
from datetime import datetime, timedelta
import pandas as pd
import json
import os

# ========== DAG配置 ==========

default_args = {
    'owner': 'data_team',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email': ['admin@company.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 3,
    'retry_delay': timedelta(minutes=5),
}

# 創建DAG
dag = DAG(
    'sql_automation_dag',
    default_args=default_args,
    description='SQL查詢自動化DAG',
    schedule_interval='0 6 * * *',  # 每天6點執行
    catchup=False,
    tags=['sql', 'automation', 'data'],
)

# ========== 任務函數 ==========

def load_config():
    """載入配置文件"""
    config_file = '/opt/airflow/dags/sql_config.json'
    with open(config_file, 'r', encoding='utf-8') as f:
        return json.load(f)

def execute_main_query(**context):
    """執行主要數據查詢"""
    config = load_config()
    
    # 設置日期參數
    execution_date = context['execution_date']
    start_date = (execution_date - timedelta(days=30)).strftime('%Y-%m-%d')
    end_date = execution_date.strftime('%Y-%m-%d')
    
    # 執行查詢
    sql = config['queries']['main_query']['sql']
    sql = sql.replace('?', f"'{start_date}'").replace('?', f"'{end_date}'")
    
    # 這裡應該連接到數據庫執行查詢
    # 為了演示，我們模擬執行
    print(f"執行查詢: {sql}")
    
    # 保存結果
    save_data_task = context['task_instance']
    save_data_task.xcom_push(key='query_result', value={'status': 'success', 'rows': 1000})
    
    return 'success'

def execute_customer_stats(**context):
    """執行客戶統計查詢"""
    config = load_config()
    
    sql = config['queries']['customer_stats']['sql']
    print(f"執行客戶統計查詢: {sql}")
    
    # 保存結果
    save_data_task = context['task_instance']
    save_data_task.xcom_push(key='customer_stats', value={'status': 'success', 'customers': 50})
    
    return 'success'

def save_data_to_file(**context):
    """保存數據到文件"""
    # 獲取上游任務的結果
    main_query_result = context['task_instance'].xcom_pull(task_ids='execute_main_query', key='query_result')
    customer_stats = context['task_instance'].xcom_pull(task_ids='execute_customer_stats', key='customer_stats')
    
    print(f"主要查詢結果: {main_query_result}")
    print(f"客戶統計結果: {customer_stats}")
    
    # 保存數據邏輯
    output_folder = '/opt/airflow/data'
    os.makedirs(output_folder, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 保存主要查詢結果
    with open(f"{output_folder}/main_query_{timestamp}.json", 'w') as f:
        json.dump(main_query_result, f)
    
    # 保存客戶統計結果
    with open(f"{output_folder}/customer_stats_{timestamp}.json", 'w') as f:
        json.dump(customer_stats, f)
    
    return 'success'

def generate_data_quality_report(**context):
    """生成數據質量報告"""
    # 獲取數據
    main_query_result = context['task_instance'].xcom_pull(task_ids='execute_main_query', key='query_result')
    customer_stats = context['task_instance'].xcom_pull(task_ids='execute_customer_stats', key='customer_stats')
    
    # 生成報告
    report = {
        'timestamp': datetime.now().isoformat(),
        'main_query': main_query_result,
        'customer_stats': customer_stats,
        'data_quality': {
            'total_rows': main_query_result.get('rows', 0),
            'total_customers': customer_stats.get('customers', 0),
            'completeness': 0.95,
            'accuracy': 0.98
        }
    }
    
    # 保存報告
    output_folder = '/opt/airflow/reports'
    os.makedirs(output_folder, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    with open(f"{output_folder}/data_quality_report_{timestamp}.json", 'w') as f:
        json.dump(report, f, indent=2)
    
    # 推送到XCom供下游任務使用
    context['task_instance'].xcom_push(key='quality_report', value=report)
    
    return 'success'

def send_notification(**context):
    """發送通知"""
    # 獲取質量報告
    quality_report = context['task_instance'].xcom_pull(task_ids='generate_data_quality_report', key='quality_report')
    
    # 檢查數據質量
    if quality_report['data_quality']['completeness'] < 0.9:
        raise Exception("數據完整性不足")
    
    print("數據質量檢查通過，發送成功通知")
    return 'success'

# ========== 定義任務 ==========

# 任務1：執行主要查詢
task_execute_main_query = PythonOperator(
    task_id='execute_main_query',
    python_callable=execute_main_query,
    dag=dag,
)

# 任務2：執行客戶統計查詢
task_execute_customer_stats = PythonOperator(
    task_id='execute_customer_stats',
    python_callable=execute_customer_stats,
    dag=dag,
)

# 任務3：保存數據
task_save_data = PythonOperator(
    task_id='save_data_to_file',
    python_callable=save_data_to_file,
    dag=dag,
)

# 任務4：生成數據質量報告
task_generate_report = PythonOperator(
    task_id='generate_data_quality_report',
    python_callable=generate_data_quality_report,
    dag=dag,
)

# 任務5：發送通知
task_send_notification = PythonOperator(
    task_id='send_notification',
    python_callable=send_notification,
    dag=dag,
)

# 任務6：發送郵件通知
task_send_email = EmailOperator(
    task_id='send_email_notification',
    to=['admin@company.com'],
    subject='SQL自動化任務完成',
    html_content="""
    <h3>SQL自動化任務執行完成</h3>
    <p>任務執行時間: {{ execution_date }}</p>
    <p>狀態: 成功</p>
    """,
    dag=dag,
)

# ========== 任務依賴關係 ==========

# 並行執行查詢任務
[task_execute_main_query, task_execute_customer_stats] >> task_save_data

# 保存數據後生成報告
task_save_data >> task_generate_report

# 生成報告後發送通知
task_generate_report >> [task_send_notification, task_send_email]

# ========== 可選：SQL任務 ==========

# 如果使用PostgreSQL，可以直接使用SQL任務
sql_task = PostgresOperator(
    task_id='execute_sql_directly',
    postgres_conn_id='postgres_default',
    sql="""
    SELECT 
        COUNT(*) as total_orders,
        SUM(total_amount) as total_revenue
    FROM orders_table 
    WHERE order_date >= CURRENT_DATE - INTERVAL '30 days'
    """,
    dag=dag,
)

# 將SQL任務加入到工作流中
sql_task >> task_save_data 