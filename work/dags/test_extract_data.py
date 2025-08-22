from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator
import pandas as pd
import numpy as np
import os
import json
from sqlalchemy import create_engine
import pymysql

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def load_sql_query(file_path):
    """讀取外部 SQL 查詢文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            # 讀取 SQL 並將 % 轉義為 %% 以避免 Python 格式化問題
            sql_content = file.read()
            # 將單個 % 轉義為 %%, 但保持 %% 不變
            sql_content = sql_content.replace('%', '%%')
            return sql_content
    except Exception as e:
        print(f"❌ 讀取 SQL 文件失敗: {str(e)}")
        return None

def extract_data_from_mysql(**context):
    """從 MySQL 資料庫提取資料"""
    try:
        # 資料庫連接配置
        db_config = {
            'host': 'rm-wz94hmxo9919c7rc3ko.mysql.rds.aliyuncs.com',
            'port': 3306,
            'user': 'awedata',
            'password': 'A8#b2D!f9K&l',
            'database': 'alpaca'
        }
        
        print("🔗 開始連接資料庫...")
        print(f"📍 主機: {db_config['host']}")
        print(f"🎯 資料庫: {db_config['database']}")
        
        # 創建資料庫連接
        connection_string = f"mysql+pymysql://{db_config['user']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['database']}"
        engine = create_engine(connection_string)
        
        # 測試連接
        with engine.connect() as conn:
            result = conn.execute("SELECT 1 as test")
            print("✅ 資料庫連接成功")
        
        # 讀取外部 SQL 查詢
        sql_file_path = '/opt/airflow/sql_queries/delivery_analysis_query.sql'
        query = load_sql_query(sql_file_path)
        
        if query is None:
            print("⚠️ 無法讀取外部 SQL 文件，使用簡化查詢")
            # 回退到簡化查詢
            query = """
            SELECT 
                t1.id,
                t1.pay_time,
                xtr.online_date,
                xtr.sign_date,
                t1.customer_no,
                t3.server_no AS trk,
                t1.box_count,
                t1.total_price,
                CASE t1.status
                    WHEN 13 THEN 1
                    ELSE 0
                END AS 妥投,
                TIMESTAMPDIFF(HOUR, t1.pay_time, xtr.online_date) AS online_hours,
                TIMESTAMPDIFF(HOUR, t1.pay_time, xtr.sign_date) AS sign_hours
            FROM alpaca.ord_order t1
            LEFT JOIN alpaca.ord_order_box t3 ON t1.id = t3.order_id
            LEFT JOIN tms_xmiles.tk_track_record xtr ON xtr.track_no = t3.server_no
            WHERE (UPPER(t1.server_no) LIKE 'XM%' OR UPPER(t1.server_no) LIKE 'FA%')
            AND t1.pay_time >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            LIMIT 100
            """
        else:
            print("✅ 成功讀取外部 SQL 查詢文件")
            # 檢查是否已有 LIMIT，如果沒有則添加
            if 'LIMIT' not in query.upper() and 'limit' not in query.lower():
                # 去掉可能的尾隨分號，然後添加 LIMIT
                query = query.rstrip().rstrip(';')
                query += " LIMIT 1000"  # 增加到 1000 筆
        
        print(f"📋 執行 SQL 查詢...")
        print(f"📏 查詢長度: {len(query)} 字符")
        
        # 開始計時
        start_time = datetime.now()
        
        # 執行查詢
        df = pd.read_sql(query, engine)
        
        # 結束計時
        end_time = datetime.now()
        execution_time = (end_time - start_time).total_seconds()
        
        # 保存原始資料
        output_path = '/opt/airflow/reports/raw_data.csv'
        df.to_csv(output_path, index=False)
        
        # 顯示資料概覽
        print(f"✅ 查詢執行成功")
        print(f"⏱️ 執行時間: {execution_time:.2f} 秒")
        print(f"📊 提取資料量: {len(df)} 筆")
        print(f"📁 資料已保存到: {output_path}")
        print(f"🔍 資料欄位 ({len(df.columns)} 個): {list(df.columns)}")
        
        # 顯示資料樣本
        if len(df) > 0:
            print(f"📋 資料前 3 筆預覽:")
            print(df.head(3).to_string())
            
            print(f"📈 數值欄位統計:")
            numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
            if numeric_cols:
                print(df[numeric_cols].describe())
            
            print(f"📅 時間欄位統計:")
            time_cols = ['pay_time', 'online_date', 'sign_date']
            for col in time_cols:
                if col in df.columns:
                    print(f"  {col}: {df[col].dtype}")
                    if not df[col].isna().all():
                        print(f"    最早: {df[col].min()}")
                        print(f"    最晚: {df[col].max()}")
                        print(f"    空值: {df[col].isna().sum()}")
        
        # 保存資料概要
        data_summary = {
            'execution_time_seconds': execution_time,
            'record_count': len(df),
            'column_count': len(df.columns),
            'columns': list(df.columns),
            'data_types': df.dtypes.astype(str).to_dict(),
            'null_counts': df.isnull().sum().to_dict(),
            'query_length': len(query),
            'query_source': 'external_file' if load_sql_query(sql_file_path) else 'fallback'
        }
        
        summary_path = '/opt/airflow/reports/extraction_summary.json'
        with open(summary_path, 'w', encoding='utf-8') as f:
            json.dump(data_summary, f, indent=2, ensure_ascii=False, default=str)
        
        print(f"📄 資料概要已保存到: {summary_path}")
        
        # 將資料傳遞給下一個任務
        context['task_instance'].xcom_push(key='raw_data_path', value=output_path)
        context['task_instance'].xcom_push(key='data_count', value=len(df))
        context['task_instance'].xcom_push(key='data_columns', value=list(df.columns))
        context['task_instance'].xcom_push(key='execution_time', value=execution_time)
        context['task_instance'].xcom_push(key='data_summary', value=data_summary)
        
        return f"✅ 成功提取 {len(df)} 筆資料，包含 {len(df.columns)} 個欄位，執行時間 {execution_time:.2f} 秒"
        
    except Exception as e:
        print(f"❌ 資料提取失敗: {str(e)}")
        print(f"🔍 錯誤類型: {type(e).__name__}")
        
        # 嘗試創建模擬資料作為回退
        print("🔄 創建模擬資料作為回退...")
        
        try:
            # 創建模擬資料
            np.random.seed(42)
            n_records = 50
            
            df = pd.DataFrame({
                'trk': [f'XM{i:06d}' for i in range(1, n_records + 1)],
                'pay_time': pd.date_range(start='2024-01-01', periods=n_records, freq='H'),
                'online_date': pd.date_range(start='2024-01-02', periods=n_records, freq='H'),
                'sign_date': pd.date_range(start='2024-01-04', periods=n_records, freq='H'),
                'customer_no': [f'CUST-{i:04d}' for i in np.random.randint(1, 100, n_records)],
                'box_count': np.random.randint(1, 5, n_records),
                'total_price': np.random.uniform(10, 1000, n_records),
                '妥投': np.random.choice([0, 1], n_records, p=[0.3, 0.7]),
                'online_hours': np.random.uniform(12, 72, n_records),
                'sign_hours': np.random.uniform(48, 168, n_records),
            })
            
            # 保存模擬資料
            output_path = '/opt/airflow/reports/simulated_data.csv'
            df.to_csv(output_path, index=False)
            
            print(f"✅ 成功創建模擬資料 {len(df)} 筆")
            print(f"📁 資料已保存到: {output_path}")
            
            context['task_instance'].xcom_push(key='raw_data_path', value=output_path)
            context['task_instance'].xcom_push(key='data_count', value=len(df))
            context['task_instance'].xcom_push(key='data_columns', value=list(df.columns))
            context['task_instance'].xcom_push(key='is_simulated', value=True)
            
            return f"⚠️ 資料庫提取失敗，使用模擬資料 {len(df)} 筆"
            
        except Exception as sim_error:
            print(f"❌ 模擬資料創建也失敗: {str(sim_error)}")
            raise e  # 拋出原始錯誤

def show_extraction_results(**context):
    """顯示資料提取結果"""
    try:
        data_count = context['task_instance'].xcom_pull(key='data_count')
        data_columns = context['task_instance'].xcom_pull(key='data_columns')
        execution_time = context['task_instance'].xcom_pull(key='execution_time')
        is_simulated = context['task_instance'].xcom_pull(key='is_simulated')
        
        print("=" * 50)
        print("📊 資料提取結果總結")
        print("=" * 50)
        
        if is_simulated:
            print("⚠️ 使用模擬資料（資料庫連接失敗）")
        else:
            print("✅ 成功從資料庫提取真實資料")
            
        print(f"📈 資料筆數: {data_count}")
        print(f"📋 欄位數量: {len(data_columns) if data_columns else 0}")
        
        if execution_time:
            print(f"⏱️ 執行時間: {execution_time:.2f} 秒")
            
        if data_columns:
            print(f"🔍 欄位列表:")
            for i, col in enumerate(data_columns, 1):
                print(f"  {i:2d}. {col}")
                
        print("=" * 50)
        print("🎯 測試完成！您可以檢查 /opt/airflow/reports/ 目錄中的文件")
        
        return f"資料提取測試完成：{data_count} 筆資料，{len(data_columns) if data_columns else 0} 個欄位"
        
    except Exception as e:
        print(f"❌ 結果顯示失敗: {str(e)}")
        return "結果顯示失敗"

# 創建 DAG
dag = DAG(
    'test_extract_data',
    default_args=default_args,
    description='測試資料提取功能',
    schedule_interval=None,  # 手動觸發
    catchup=False,
    tags=['test', 'extract', 'data'],
)

# 定義任務
start = DummyOperator(task_id='start', dag=dag)

extract_data = PythonOperator(
    task_id='extract_data',
    python_callable=extract_data_from_mysql,
    dag=dag,
)

show_results = PythonOperator(
    task_id='show_results',
    python_callable=show_extraction_results,
    dag=dag,
)

end = DummyOperator(task_id='end', dag=dag)

# 設置任務依賴
start >> extract_data >> show_results >> end