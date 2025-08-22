#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配送預測 Airflow DAG - MySQL版本
使用MySQL資料庫和原始MySQL語法
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.email import EmailOperator
from airflow.operators.bash import BashOperator
from airflow.providers.mysql.operators.mysql import MySqlOperator
import sqlalchemy
from sqlalchemy import create_engine, text
import pandas as pd
import numpy as np
import mlflow
import mlflow.xgboost
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import category_encoders as ce
from xgboost import XGBClassifier
import warnings
import os
import json
import joblib
from datetime import datetime
import matplotlib.pyplot as plt
import seaborn as sns
from sql_queries_config_mysql import DATABASE_CONFIG, QUERY_CONFIG, MYSQL_CONN_ID

warnings.filterwarnings('ignore')

# 設置MLflow
mlflow.set_tracking_uri("sqlite:///mlruns.db")

# 默認參數
default_args = {
    'owner': 'data_team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email': ['admin@example.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

# 創建DAG
dag = DAG(
    'delivery_prediction_mysql',
    default_args=default_args,
    description='配送預測機器學習流程 - MySQL版本',
    schedule_interval='0 2 * * *',  # 每天凌晨2點執行
    catchup=False,
    tags=['ml', 'prediction', 'mysql'],
)

def extract_data_from_mysql(**context):
    """從MySQL資料庫提取數據"""
    execution_date = context['execution_date']
    try:
        print("🔍 開始從MySQL資料庫提取數據...")
        
        # 建立MySQL連接
        connection_string = f"mysql+pymysql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        engine = create_engine(connection_string)
        
        # 執行查詢
        sql_query = QUERY_CONFIG['main_data']['query']
        with engine.connect() as conn:
            df = pd.read_sql(text(sql_query), conn)
        
        print(f"✅ MySQL數據提取成功，共 {len(df)} 條記錄")
        
        # 數據質量檢查
        print(f"📊 數據質量檢查:")
        print(f"  - 總記錄數: {len(df)}")
        print(f"  - 列數: {len(df.columns)}")
        print(f"  - 缺失值統計:")
        for col in df.columns:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                print(f"    {col}: {missing_count} ({missing_count/len(df)*100:.1f}%)")
        
        # 保存數據
        data_dir = f"data/mysql_extract/{execution_date.strftime('%Y%m%d')}"
        os.makedirs(data_dir, exist_ok=True)
        data_path = f"{data_dir}/mysql_data.pkl"
        df.to_pickle(data_path)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='mysql_data_path', value=data_path)
        context['task_instance'].xcom_push(key='mysql_record_count', value=len(df))
        
        print(f"💾 數據已保存到: {data_path}")
        return data_path
        
    except Exception as e:
        print(f"❌ MySQL數據提取失敗: {e}")
        raise

def merge_data_sources(**context):
    """合併MySQL數據和Excel數據"""
    execution_date = context['execution_date']
    try:
        print("🔄 開始合併數據源...")
        
        # 獲取MySQL數據
        mysql_data_path = context['task_instance'].xcom_pull(task_ids='extract_data_from_mysql', key='mysql_data_path')
        mysql_df = pd.read_pickle(mysql_data_path)
        
        # 讀取Excel數據作為備用
        excel_path = "預測提貨/全數據_0731.xlsx"
        excel_df = pd.read_excel(excel_path)
        
        # 智能合併策略
        if len(mysql_df) > 1000:  # MySQL數據足夠多
            print(f"✅ 使用MySQL數據作為主要數據源 ({len(mysql_df)} 條記錄)")
            merged_df = mysql_df.copy()
        else:
            print(f"⚠️  MySQL數據不足，使用Excel數據作為主要數據源")
            # 過濾Excel數據到最近90天
            excel_df['pay_time'] = pd.to_datetime(excel_df['pay_time'])
            cutoff_date = datetime.now() - timedelta(days=90)
            excel_df = excel_df[excel_df['pay_time'] >= cutoff_date]
            merged_df = excel_df.copy()
        
        # 數據清理
        print("🧹 進行數據清理...")
        
        # 處理數值型欄位
        numeric_columns = ['box_count', 'total_price', 'insurance_value', 'declared_value', 'box_weight', 'box_volume_cbft']
        for col in numeric_columns:
            if col in merged_df.columns:
                merged_df[col] = pd.to_numeric(merged_df[col], errors='coerce')
                merged_df[col] = merged_df[col].fillna(merged_df[col].median())
        
        # 處理日期欄位
        date_columns = ['pay_time', 'online_time_local', 'online_date', 'pay_time_local']
        for col in date_columns:
            if col in merged_df.columns:
                merged_df[col] = pd.to_datetime(merged_df[col], errors='coerce')
        
        # 保存合併後的數據
        data_dir = f"data/merged/{execution_date.strftime('%Y%m%d')}"
        os.makedirs(data_dir, exist_ok=True)
        merged_data_path = f"{data_dir}/merged_data.pkl"
        merged_df.to_pickle(merged_data_path)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='merged_data_path', value=merged_data_path)
        context['task_instance'].xcom_push(key='merged_record_count', value=len(merged_df))
        
        print(f"✅ 數據合併完成，共 {len(merged_df)} 條記錄")
        print(f"💾 合併數據已保存到: {merged_data_path}")
        
        return merged_data_path
        
    except Exception as e:
        print(f"❌ 數據合併失敗: {e}")
        raise

def preprocess_data(**context):
    """數據預處理"""
    execution_date = context['execution_date']
    try:
        print("🔧 開始數據預處理...")
        
        # 獲取合併後的數據
        merged_data_path = context['task_instance'].xcom_pull(task_ids='merge_data_sources', key='merged_data_path')
        df = pd.read_pickle(merged_data_path)
        
        # 特徵工程
        print("🏗️ 進行特徵工程...")
        
        # 時間特徵
        if 'pay_time' in df.columns:
            df['pay_hour'] = df['pay_time'].dt.hour
            df['pay_weekday'] = df['pay_time'].dt.weekday
            df['pay_month'] = df['pay_time'].dt.month
        
        # 地址清理
        if 'shipper_address1' in df.columns:
            df['shipper_address1_clean'] = df['shipper_address1'].str.replace(r'[^\w\s]', '', regex=True)
        
        # 保存預處理後的數據
        data_dir = f"data/preprocessed/{execution_date.strftime('%Y%m%d')}"
        os.makedirs(data_dir, exist_ok=True)
        preprocessed_data_path = f"{data_dir}/preprocessed_data.pkl"
        df.to_pickle(preprocessed_data_path)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='preprocessed_data_path', value=preprocessed_data_path)
        context['task_instance'].xcom_push(key='preprocessed_record_count', value=len(df))
        
        print(f"✅ 數據預處理完成，共 {len(df)} 條記錄")
        print(f"💾 預處理數據已保存到: {preprocessed_data_path}")
        
        return preprocessed_data_path
        
    except Exception as e:
        print(f"❌ 數據預處理失敗: {e}")
        raise

def train_model(**context):
    """訓練機器學習模型"""
    execution_date = context['execution_date']
    try:
        print("🤖 開始訓練機器學習模型...")
        
        # 獲取預處理後的數據
        preprocessed_data_path = context['task_instance'].xcom_pull(task_ids='preprocess_data', key='preprocessed_data_path')
        df = pd.read_pickle(preprocessed_data_path)
        
        # 準備特徵和目標變數
        if 'next_day_online' not in df.columns:
            print("❌ 目標變數 'next_day_online' 不存在")
            raise ValueError("目標變數缺失")
        
        # 特徵選擇
        categorical_features = [
            'shipper_address1_clean', 'shipper_state_or_province', '客人',
            'package_type', 'shipper_name'
        ]
        
        numeric_features = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
        ]
        
        # 過濾存在的特徵
        categorical_features = [col for col in categorical_features if col in df.columns]
        numeric_features = [col for col in numeric_features if col in df.columns]
        
        print(f"📊 使用特徵:")
        print(f"  分類特徵: {categorical_features}")
        print(f"  數值特徵: {numeric_features}")
        
        # 準備數據
        X = df[categorical_features + numeric_features].copy()
        y = df['next_day_online']
        
        # 處理缺失值
        X = X.fillna('Unknown')
        
        # 編碼分類特徵
        encoder = ce.TargetEncoder(cols=categorical_features)
        X_encoded = encoder.fit_transform(X, y)
        
        # 訓練模型
        model = XGBClassifier(random_state=42, n_estimators=100)
        
        # 交叉驗證
        kf = KFold(n_splits=5, shuffle=True, random_state=42)
        scores = []
        
        for fold, (train_idx, val_idx) in enumerate(kf.split(X_encoded), 1):
            X_train, X_val = X_encoded.iloc[train_idx], X_encoded.iloc[val_idx]
            y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
            
            model.fit(X_train, y_train)
            y_pred = model.predict(X_val)
            
            accuracy = accuracy_score(y_val, y_pred)
            scores.append(accuracy)
            
            print(f"  Fold {fold}: Accuracy = {accuracy:.4f}")
        
        print(f"📈 平均準確率: {np.mean(scores):.4f} (+/- {np.std(scores) * 2:.4f})")
        
        # 保存模型
        model_dir = f"models/{execution_date.strftime('%Y%m%d')}"
        os.makedirs(model_dir, exist_ok=True)
        model_path = f"{model_dir}/xgboost_model.pkl"
        encoder_path = f"{model_dir}/target_encoder.pkl"
        
        joblib.dump(model, model_path)
        joblib.dump(encoder, encoder_path)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='model_path', value=model_path)
        context['task_instance'].xcom_push(key='encoder_path', value=encoder_path)
        context['task_instance'].xcom_push(key='model_accuracy', value=np.mean(scores))
        
        print(f"✅ 模型訓練完成")
        print(f"💾 模型已保存到: {model_path}")
        
        return model_path
        
    except Exception as e:
        print(f"❌ 模型訓練失敗: {e}")
        raise

def generate_predictions(**context):
    """生成預測結果"""
    execution_date = context['execution_date']
    try:
        print("🔮 開始生成預測結果...")
        
        # 獲取模型和數據
        model_path = context['task_instance'].xcom_pull(task_ids='train_model', key='model_path')
        encoder_path = context['task_instance'].xcom_pull(task_ids='train_model', key='encoder_path')
        preprocessed_data_path = context['task_instance'].xcom_pull(task_ids='preprocess_data', key='preprocessed_data_path')
        
        model = joblib.load(model_path)
        encoder = joblib.load(encoder_path)
        df = pd.read_pickle(preprocessed_data_path)
        
        # 準備特徵
        categorical_features = [
            'shipper_address1_clean', 'shipper_state_or_province', '客人',
            'package_type', 'shipper_name'
        ]
        
        numeric_features = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
        ]
        
        categorical_features = [col for col in categorical_features if col in df.columns]
        numeric_features = [col for col in numeric_features if col in df.columns]
        
        X = df[categorical_features + numeric_features].copy()
        X = X.fillna('Unknown')
        
        # 編碼特徵
        X_encoded = encoder.transform(X)
        
        # 生成預測
        predictions = model.predict(X_encoded)
        probabilities = model.predict_proba(X_encoded)[:, 1]
        
        # 添加預測結果到數據框
        df['predicted_next_day'] = predictions
        df['prediction_probability'] = probabilities
        
        # 保存預測結果
        predictions_dir = f"predictions/{execution_date.strftime('%Y%m%d')}"
        os.makedirs(predictions_dir, exist_ok=True)
        predictions_path = f"{predictions_dir}/predictions.pkl"
        excel_path = f"{predictions_dir}/predictions.xlsx"
        
        df.to_pickle(predictions_path)
        df.to_excel(excel_path, index=False)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='predictions_path', value=predictions_path)
        context['task_instance'].xcom_push(key='predictions_excel_path', value=excel_path)
        
        print(f"✅ 預測完成，共 {len(df)} 條記錄")
        print(f"💾 預測結果已保存到: {predictions_path}")
        print(f"📊 Excel報告已保存到: {excel_path}")
        
        return predictions_path
        
    except Exception as e:
        print(f"❌ 預測生成失敗: {e}")
        raise

def generate_reports(**context):
    """生成報告"""
    execution_date = context['execution_date']
    try:
        print("📊 開始生成報告...")
        
        # 獲取預測結果
        predictions_path = context['task_instance'].xcom_pull(task_ids='generate_predictions', key='predictions_path')
        df = pd.read_pickle(predictions_path)
        
        # 創建報告目錄
        reports_dir = f"reports/{execution_date.strftime('%Y%m%d')}"
        os.makedirs(reports_dir, exist_ok=True)
        
        # 1. 模型性能報告
        if 'next_day_online' in df.columns:
            from sklearn.metrics import classification_report, confusion_matrix
            
            y_true = df['next_day_online']
            y_pred = df['predicted_next_day']
            
            # 分類報告
            report = classification_report(y_true, y_pred, output_dict=True)
            report_path = f"{reports_dir}/classification_report.json"
            with open(report_path, 'w') as f:
                json.dump(report, f, indent=2)
            
            # 混淆矩陣
            cm = confusion_matrix(y_true, y_pred)
            plt.figure(figsize=(8, 6))
            sns.heatmap(cm, annot=True, fmt='d', cmap='Blues')
            plt.title('Confusion Matrix')
            plt.ylabel('True Label')
            plt.xlabel('Predicted Label')
            cm_path = f"{reports_dir}/confusion_matrix.png"
            plt.savefig(cm_path, dpi=300, bbox_inches='tight')
            plt.close()
        
        # 2. 預測分布圖
        plt.figure(figsize=(12, 8))
        
        plt.subplot(2, 2, 1)
        df['prediction_probability'].hist(bins=50, alpha=0.7)
        plt.title('Prediction Probability Distribution')
        plt.xlabel('Probability')
        plt.ylabel('Count')
        
        plt.subplot(2, 2, 2)
        df['predicted_next_day'].value_counts().plot(kind='bar')
        plt.title('Prediction Distribution')
        plt.xlabel('Predicted Class')
        plt.ylabel('Count')
        
        plt.subplot(2, 2, 3)
        if 'pay_hour' in df.columns:
            df.groupby('pay_hour')['prediction_probability'].mean().plot(kind='line')
            plt.title('Average Prediction Probability by Hour')
            plt.xlabel('Hour')
            plt.ylabel('Average Probability')
        
        plt.subplot(2, 2, 4)
        if '客人' in df.columns:
            top_customers = df['客人'].value_counts().head(10)
            top_customers.plot(kind='bar')
            plt.title('Top 10 Customers by Order Count')
            plt.xlabel('Customer')
            plt.ylabel('Order Count')
            plt.xticks(rotation=45)
        
        plt.tight_layout()
        plots_path = f"{reports_dir}/prediction_analysis.png"
        plt.savefig(plots_path, dpi=300, bbox_inches='tight')
        plt.close()
        
        # 3. 統計摘要
        summary = {
            'total_records': len(df),
            'prediction_summary': df['predicted_next_day'].value_counts().to_dict(),
            'probability_stats': {
                'mean': df['prediction_probability'].mean(),
                'std': df['prediction_probability'].std(),
                'min': df['prediction_probability'].min(),
                'max': df['prediction_probability'].max()
            }
        }
        
        summary_path = f"{reports_dir}/summary.json"
        with open(summary_path, 'w') as f:
            json.dump(summary, f, indent=2)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='reports_dir', value=reports_dir)
        context['task_instance'].xcom_push(key='summary_path', value=summary_path)
        
        print(f"✅ 報告生成完成")
        print(f"📁 報告目錄: {reports_dir}")
        
        return reports_dir
        
    except Exception as e:
        print(f"❌ 報告生成失敗: {e}")
        raise

def send_notification(**context):
    """發送通知"""
    execution_date = context['execution_date']
    try:
        print("📧 準備發送通知...")
        
        # 獲取執行結果
        mysql_count = context['task_instance'].xcom_pull(task_ids='extract_data_from_mysql', key='mysql_record_count', default=0)
        merged_count = context['task_instance'].xcom_pull(task_ids='merge_data_sources', key='merged_record_count', default=0)
        model_accuracy = context['task_instance'].xcom_pull(task_ids='train_model', key='model_accuracy', default=0)
        
        # 構建通知內容
        notification_content = f"""
配送預測模型訓練完成！

📊 執行摘要:
- 執行時間: {execution_date}
- MySQL數據記錄數: {mysql_count}
- 合併後記錄數: {merged_count}
- 模型準確率: {model_accuracy:.4f}

✅ 所有任務執行成功！
        """
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='notification_content', value=notification_content)
        
        print("✅ 通知準備完成")
        return notification_content
        
    except Exception as e:
        print(f"❌ 通知準備失敗: {e}")
        raise

# 定義任務
task_extract_data_from_mysql = PythonOperator(
    task_id='extract_data_from_mysql',
    python_callable=extract_data_from_mysql,
    dag=dag,
)

task_merge_data_sources = PythonOperator(
    task_id='merge_data_sources',
    python_callable=merge_data_sources,
    dag=dag,
)

task_preprocess_data = PythonOperator(
    task_id='preprocess_data',
    python_callable=preprocess_data,
    dag=dag,
)

task_train_model = PythonOperator(
    task_id='train_model',
    python_callable=train_model,
    dag=dag,
)

task_generate_predictions = PythonOperator(
    task_id='generate_predictions',
    python_callable=generate_predictions,
    dag=dag,
)

task_generate_reports = PythonOperator(
    task_id='generate_reports',
    python_callable=generate_reports,
    dag=dag,
)

task_send_notification = PythonOperator(
    task_id='send_notification',
    python_callable=send_notification,
    dag=dag,
)

# MySQL統計任務
task_customer_stats_mysql = MySqlOperator(
    task_id='customer_stats_mysql',
    mysql_conn_id=MYSQL_CONN_ID,
    sql=QUERY_CONFIG['customer_stats']['query'],
    dag=dag,
)

task_address_stats_mysql = MySqlOperator(
    task_id='address_stats_mysql',
    mysql_conn_id=MYSQL_CONN_ID,
    sql=QUERY_CONFIG['address_stats']['query'],
    dag=dag,
)

task_data_quality_mysql = MySqlOperator(
    task_id='data_quality_mysql',
    mysql_conn_id=MYSQL_CONN_ID,
    sql=QUERY_CONFIG['data_quality']['query'],
    dag=dag,
)

# 設置任務依賴
task_extract_data_from_mysql >> task_merge_data_sources >> task_preprocess_data >> task_train_model >> task_generate_predictions >> task_generate_reports >> task_send_notification

# MySQL統計任務並行執行
task_customer_stats_mysql >> task_address_stats_mysql >> task_data_quality_mysql 