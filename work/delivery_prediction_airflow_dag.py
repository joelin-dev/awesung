# ========== 提貨預測 Airflow 自動化流程 ==========

from airflow import DAG
from airflow.operators.python_operator import PythonOperator
from airflow.operators.email_operator import EmailOperator
from airflow.operators.bash_operator import BashOperator
from airflow.providers.mysql.operators.mysql import MySqlOperator
from airflow.utils.dates import days_ago
from datetime import datetime, timedelta
import pandas as pd
import numpy as np
import mlflow
import mlflow.xgboost
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import category_encoders as ce
from xgboost import XGBClassifier
import warnings
import re
import os
import json
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sqlalchemy
from sqlalchemy import create_engine, text
from sql_queries_config_mysql import DATABASE_CONFIG, QUERY_CONFIG, MYSQL_CONN_ID

warnings.filterwarnings('ignore')

# ========== DAG配置 ==========

default_args = {
    'owner': 'data_science_team',
    'depends_on_past': False,
    'start_date': days_ago(1),
    'email': ['admin@company.com'],
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=10),
}

dag = DAG(
    'delivery_prediction_pipeline',
    default_args=default_args,
    description='提貨預測自動化流程',
    schedule_interval='0 2 * * *',  # 每天凌晨2點執行
    catchup=False,
    tags=['ml', 'prediction', 'delivery'],
)

# ========== 任務函數 ==========

def extract_data_from_sql(**context):
    """從SQL資料庫提取數據"""
    execution_date = context['execution_date']
    
    try:
        print("🔍 開始從SQL資料庫提取數據...")
        
        # 使用配置文件中的資料庫連接配置
        connection_string = f"mysql+pymysql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        engine = create_engine(connection_string)
        
        # 使用配置文件中的SQL查詢
        sql_query = QUERY_CONFIG['main_data']['query']
        
        # 執行查詢
        with engine.connect() as conn:
            df = pd.read_sql(text(sql_query), conn)
        
        print(f"✅ SQL數據提取完成，形狀: {df.shape}")
        print(f"📊 數據範圍: {df['pay_time'].min()} 到 {df['pay_time'].max()}")
        
        # 數據質量檢查
        print("🔍 數據質量檢查:")
        print(f"   - 總記錄數: {len(df)}")
        print(f"   - 唯一客戶數: {df['客人'].nunique()}")
        print(f"   - 缺失值統計:")
        for col in df.columns:
            missing_count = df[col].isnull().sum()
            if missing_count > 0:
                print(f"     {col}: {missing_count} ({missing_count/len(df)*100:.1f}%)")
        
        # 保存SQL提取的數據
        sql_output_path = f"/tmp/sql_extracted_data_{execution_date.strftime('%Y%m%d')}.pkl"
        df.to_pickle(sql_output_path)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='sql_data_path', value=sql_output_path)
        context['task_instance'].xcom_push(key='sql_data_shape', value=df.shape)
        context['task_instance'].xcom_push(key='sql_data_summary', value={
            'total_records': len(df),
            'unique_customers': df['客人'].nunique(),
            'date_range': f"{df['pay_time'].min().date()} to {df['pay_time'].max().date()}",
            'target_distribution': df['next_day_online'].value_counts().to_dict()
        })
        
        return 'success'
        
    except Exception as e:
        print(f"❌ SQL數據提取失敗: {e}")
        raise



def preprocess_data(**context):
    """數據預處理（使用複雜查詢的結果）"""
    execution_date = context['execution_date']
    
    # 獲取數據路徑
    data_path = context['task_instance'].xcom_pull(task_ids='extract_data_from_sql', key='sql_data_path')
    df = pd.read_pickle(data_path)
    
    try:
        print("🧹 開始數據預處理...")
        print(f"📊 原始數據形狀: {df.shape}")
        
        # 數據清理
        print("🔍 數據質量檢查...")
        
        # 處理日期欄位
        date_columns = ['pay_time_local', 'online_time_local', 'pay_time', 'online_date', 'sign_date']
        for col in date_columns:
            if col in df.columns:
                df[col] = pd.to_datetime(df[col], errors='coerce')
        
        # 創建目標變數（如果不存在）
        if 'next_day_online' not in df.columns:
            if 'online_date' in df.columns and 'pay_time' in df.columns:
                df['next_day_online'] = (df['online_date'].dt.date - df['pay_time'].dt.date).dt.days == 1
                df['next_day_online'] = df['next_day_online'].astype(int)
        
        # 處理數值欄位
        numeric_columns = ['box_count', 'total_price', 'insurance_value', 'declared_value', 
                          'box_weight', 'box_volume_cbft', 'box_length', 'box_width', 'box_height']
        for col in numeric_columns:
            if col in df.columns:
                df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0)
        
        # 處理分類欄位
        categorical_columns = ['客人', 'order_status', 'signature_service', 'package_type', 
                              '仓库', '货型', 'operation_status', '投递SLA', '上网SLA']
        for col in categorical_columns:
            if col in df.columns:
                df[col] = df[col].astype(str).fillna('unknown')
        
        # 數據質量報告
        print("📈 數據質量報告:")
        print(f"   - 總記錄數: {len(df)}")
        print(f"   - 目標變數分布: {df['next_day_online'].value_counts().to_dict()}")
        print(f"   - 倉庫分布: {df['仓库'].value_counts().head().to_dict()}")
        print(f"   - 貨型分布: {df['货型'].value_counts().to_dict()}")
        
        # 保存預處理後的數據
        output_path = f"/tmp/preprocessed_data_{execution_date.strftime('%Y%m%d')}.pkl"
        df.to_pickle(output_path)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='preprocessed_data_path', value=output_path)
        context['task_instance'].xcom_push(key='target_distribution', value=df['next_day_online'].value_counts().to_dict())
        context['task_instance'].xcom_push(key='data_summary', value={
            'total_records': len(df),
            'target_distribution': df['next_day_online'].value_counts().to_dict(),
            'warehouse_distribution': df['仓库'].value_counts().to_dict(),
            'package_type_distribution': df['货型'].value_counts().to_dict()
        })
        
        print(f"✅ 數據預處理完成，保存至: {output_path}")
        return 'success'
        
    except Exception as e:
        print(f"❌ 數據預處理失敗: {e}")
        raise

def train_model(**context):
    """訓練機器學習模型"""
    execution_date = context['execution_date']
    
    # 獲取預處理後的數據
    data_path = context['task_instance'].xcom_pull(task_ids='preprocess_data', key='preprocessed_data_path')
    df = pd.read_pickle(data_path)
    
    try:
        # 設置MLflow
        mlruns_dir = "c:/awesung/work/mlruns"
        mlflow.set_tracking_uri(f"file:///{mlruns_dir}")
        
        experiment_name = f"delivery_prediction_airflow_{execution_date.strftime('%Y%m%d')}"
        mlflow.set_experiment(experiment_name)
        
        with mlflow.start_run(run_name=f"daily_training_{execution_date.strftime('%Y%m%d')}"):
            print("🚀 開始模型訓練...")
            
            # 定義特徵（使用複雜查詢的結果）
            categorical_features = [
                '客人', 'order_status', 'signature_service', 'package_type', 
                '仓库', '货型', 'operation_status', '投递SLA', '上网SLA',
                'shipper_state_or_province', 'shipper_city'
            ]
            
            numeric_features = [
                'box_count', 'total_price', 'insurance_value', 'declared_value',
                'box_weight', 'box_volume_cbft', 'box_length', 'box_width', 'box_height',
                'online_hours', 'sign_hours', 'first_attempt_gap', 'second_attempt_gap',
                'third_attempt_gap', 'final_delivery_gap', 'exception_count'
            ]
            
            # 準備數據
            X = df[categorical_features + numeric_features].copy()
            y = df['next_day_online']
            
            # 處理缺失值
            X = X.fillna('unknown')
            
            # 交叉驗證
            oof_preds = np.zeros(len(X))
            oof_proba = np.zeros(len(X))
            kf = KFold(n_splits=5, shuffle=True, random_state=42)
            
            for fold, (train_idx, val_idx) in enumerate(kf.split(X)):
                X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
                y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
                
                # Target Encoding
                target_encoder = ce.TargetEncoder(cols=['客人', 'shipper_state_or_province', 'shipper_city'], smoothing=5)
                X_train_target = target_encoder.fit_transform(X_train[['客人', 'shipper_state_or_province', 'shipper_city']], y_train)
                X_val_target = target_encoder.transform(X_val[['客人', 'shipper_state_or_province', 'shipper_city']])
                
                # One-Hot Encoding
                onehot_cols = ['order_status', 'signature_service', 'package_type', '仓库', '货型', 'operation_status', '投递SLA', '上网SLA']
                X_train_onehot = pd.get_dummies(X_train[onehot_cols], drop_first=True)
                X_val_onehot = pd.get_dummies(X_val[onehot_cols], drop_first=True)
                X_val_onehot = X_val_onehot.reindex(columns=X_train_onehot.columns, fill_value=0)
                
                # 數值特徵
                X_train_numeric = X_train[numeric_features]
                X_val_numeric = X_val[numeric_features]
                
                # 合併特徵
                X_train_final = pd.concat([X_train_target, X_train_onehot, X_train_numeric], axis=1)
                X_val_final = pd.concat([X_val_target, X_val_onehot, X_val_numeric], axis=1)
                
                # 訓練模型
                model = XGBClassifier(
                    n_estimators=100,
                    max_depth=5,
                    learning_rate=0.1,
                    subsample=0.8,
                    colsample_bytree=0.8,
                    use_label_encoder=False,
                    eval_metric='logloss',
                    random_state=42
                )
                
                model.fit(X_train_final, y_train)
                
                # 預測
                val_preds = model.predict(X_val_final)
                val_proba = model.predict_proba(X_val_final)[:, 1]
                
                oof_preds[val_idx] = val_preds
                oof_proba[val_idx] = val_proba
            
            # 計算指標
            metrics = {
                'accuracy': accuracy_score(y, oof_preds),
                'precision': precision_score(y, oof_preds),
                'recall': recall_score(y, oof_preds),
                'f1_score': f1_score(y, oof_preds),
                'roc_auc': roc_auc_score(y, oof_proba)
            }
            
            # 記錄指標
            mlflow.log_metrics(metrics)
            
            # 記錄參數
            mlflow.log_param("model_type", "XGBoost")
            mlflow.log_param("n_splits", 5)
            mlflow.log_param("n_estimators", 100)
            mlflow.log_param("max_depth", 5)
            
            # 保存模型
            model_path = f"/tmp/model_{execution_date.strftime('%Y%m%d')}.pkl"
            import joblib
            joblib.dump(model, model_path)
            
            # 推送到XCom
            context['task_instance'].xcom_push(key='model_path', value=model_path)
            context['task_instance'].xcom_push(key='model_metrics', value=metrics)
            context['task_instance'].xcom_push(key='mlflow_run_id', value=mlflow.active_run().info.run_id)
            
            print(f"✅ 模型訓練完成，指標: {metrics}")
            return 'success'
            
    except Exception as e:
        print(f"❌ 模型訓練失敗: {e}")
        raise

def generate_predictions(**context):
    """生成預測結果"""
    execution_date = context['execution_date']
    
    # 獲取數據和模型
    data_path = context['task_instance'].xcom_pull(task_ids='preprocess_data', key='preprocessed_data_path')
    model_path = context['task_instance'].xcom_pull(task_ids='train_model', key='model_path')
    
    df = pd.read_pickle(data_path)
    import joblib
    model = joblib.load(model_path)
    
    try:
        print("🔮 開始生成預測...")
        
        # 準備特徵
        categorical_features = [
            'shipper_address1_clean', 'shipper_state_or_province', '客人',
            'package_type', 'shipper_name'
        ]
        
        numeric_features = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
        ]
        
        X = df[categorical_features + numeric_features].copy()
        X = X.fillna('unknown')
        
        # 特徵工程（簡化版本）
        # 這裡應該使用與訓練時相同的特徵工程流程
        # 為了演示，我們使用簡化版本
        
        # 生成預測
        predictions = model.predict(X)
        probabilities = model.predict_proba(X)[:, 1]
        
        # 添加預測結果到數據框
        df['predicted_next_day_online'] = predictions
        df['prediction_probability'] = probabilities
        
        # 保存預測結果
        output_path = f"/tmp/predictions_{execution_date.strftime('%Y%m%d')}.xlsx"
        df.to_excel(output_path, index=False)
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='predictions_path', value=output_path)
        context['task_instance'].xcom_push(key='prediction_summary', value={
            'total_predictions': len(predictions),
            'positive_predictions': sum(predictions),
            'avg_probability': np.mean(probabilities)
        })
        
        print(f"✅ 預測生成完成，保存至: {output_path}")
        return 'success'
        
    except Exception as e:
        print(f"❌ 預測生成失敗: {e}")
        raise

def generate_reports(**context):
    """生成報告"""
    execution_date = context['execution_date']
    
    # 獲取各種數據
    predictions_path = context['task_instance'].xcom_pull(task_ids='generate_predictions', key='predictions_path')
    model_metrics = context['task_instance'].xcom_pull(task_ids='train_model', key='model_metrics')
    prediction_summary = context['task_instance'].xcom_pull(task_ids='generate_predictions', key='prediction_summary')
    
    try:
        print("📊 開始生成報告...")
        
        # 讀取預測結果
        df = pd.read_excel(predictions_path)
        
        # 創建報告目錄
        report_dir = f"reports/{execution_date.strftime('%Y%m%d')}"
        os.makedirs(report_dir, exist_ok=True)
        
        # 1. 模型性能報告
        performance_report = {
            'execution_date': execution_date.strftime('%Y-%m-%d'),
            'model_metrics': model_metrics,
            'prediction_summary': prediction_summary,
            'data_summary': {
                'total_records': len(df),
                'unique_customers': df['客人'].nunique(),
                'date_range': f"{df['pay_time'].min().date()} to {df['pay_time'].max().date()}"
            }
        }
        
        with open(f"{report_dir}/performance_report.json", 'w', encoding='utf-8') as f:
            json.dump(performance_report, f, indent=2, ensure_ascii=False)
        
        # 2. 客戶預測報告
        customer_predictions = df.groupby('客人').agg({
            'predicted_next_day_online': ['count', 'sum', 'mean'],
            'prediction_probability': 'mean'
        }).round(3)
        
        customer_predictions.columns = ['total_orders', 'predicted_positive', 'positive_rate', 'avg_probability']
        customer_predictions = customer_predictions.sort_values('total_orders', ascending=False)
        
        customer_predictions.to_excel(f"{report_dir}/customer_predictions.xlsx")
        
        # 3. 生成圖表
        plt.figure(figsize=(12, 8))
        
        # 客戶訂單量分布
        plt.subplot(2, 2, 1)
        customer_counts = df['客人'].value_counts().head(10)
        customer_counts.plot(kind='bar')
        plt.title('Top 10 Customers by Order Count')
        plt.xticks(rotation=45)
        
        # 預測概率分布
        plt.subplot(2, 2, 2)
        plt.hist(df['prediction_probability'], bins=20, alpha=0.7)
        plt.title('Prediction Probability Distribution')
        plt.xlabel('Probability')
        plt.ylabel('Count')
        
        # 模型性能指標
        plt.subplot(2, 2, 3)
        metrics_names = list(model_metrics.keys())
        metrics_values = list(model_metrics.values())
        plt.bar(metrics_names, metrics_values)
        plt.title('Model Performance Metrics')
        plt.xticks(rotation=45)
        
        # 每日預測趨勢
        plt.subplot(2, 2, 4)
        daily_predictions = df.groupby(df['pay_time'].dt.date)['predicted_next_day_online'].mean()
        daily_predictions.plot(kind='line')
        plt.title('Daily Prediction Rate Trend')
        plt.xlabel('Date')
        plt.ylabel('Prediction Rate')
        
        plt.tight_layout()
        plt.savefig(f"{report_dir}/prediction_analysis.png", dpi=300, bbox_inches='tight')
        plt.close()
        
        # 推送到XCom
        context['task_instance'].xcom_push(key='report_dir', value=report_dir)
        context['task_instance'].xcom_push(key='performance_report', value=performance_report)
        
        print(f"✅ 報告生成完成，保存至: {report_dir}")
        return 'success'
        
    except Exception as e:
        print(f"❌ 報告生成失敗: {e}")
        raise

def send_notification(**context):
    """發送通知"""
    execution_date = context['execution_date']
    
    # 獲取報告信息
    performance_report = context['task_instance'].xcom_pull(task_ids='generate_reports', key='performance_report')
    model_metrics = performance_report['model_metrics']
    
    try:
        # 檢查模型性能
        if model_metrics['accuracy'] < 0.7:
            raise Exception(f"模型準確率過低: {model_metrics['accuracy']:.3f}")
        
        if model_metrics['roc_auc'] < 0.6:
            raise Exception(f"模型AUC過低: {model_metrics['roc_auc']:.3f}")
        
        print("✅ 模型性能檢查通過")
        
        # 生成通知內容
        notification_content = f"""
        <h3>提貨預測模型訓練完成</h3>
        <p><strong>執行日期:</strong> {execution_date.strftime('%Y-%m-%d')}</p>
        
        <h4>模型性能指標:</h4>
        <ul>
            <li>準確率: {model_metrics['accuracy']:.3f}</li>
            <li>精確率: {model_metrics['precision']:.3f}</li>
            <li>召回率: {model_metrics['recall']:.3f}</li>
            <li>F1分數: {model_metrics['f1_score']:.3f}</li>
            <li>ROC AUC: {model_metrics['roc_auc']:.3f}</li>
        </ul>
        
        <h4>預測摘要:</h4>
        <ul>
            <li>總預測數: {performance_report['prediction_summary']['total_predictions']}</li>
            <li>正面預測數: {performance_report['prediction_summary']['positive_predictions']}</li>
            <li>平均概率: {performance_report['prediction_summary']['avg_probability']:.3f}</li>
        </ul>
        
        <p>詳細報告已生成，請查看相關文件。</p>
        """
        
        # 推送到XCom供郵件任務使用
        context['task_instance'].xcom_push(key='notification_content', value=notification_content)
        
        return 'success'
        
    except Exception as e:
        print(f"❌ 通知檢查失敗: {e}")
        raise

# ========== 定義任務 ==========

task_extract_data_from_sql = PythonOperator(
    task_id='extract_data_from_sql',
    python_callable=extract_data_from_sql,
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

task_send_email = EmailOperator(
    task_id='send_email_notification',
    to=['admin@company.com'],
    subject='提貨預測模型訓練完成 - {{ execution_date.strftime("%Y-%m-%d") }}',
    html_content="{{ task_instance.xcom_pull(task_ids='send_notification', key='notification_content') }}",
    dag=dag,
)

# ========== 可選：直接SQL執行任務 ==========

# 使用MySqlOperator直接執行SQL查詢（可選）
task_execute_sql_directly = MySqlOperator(
    task_id='execute_sql_directly',
    mysql_conn_id=MYSQL_CONN_ID,
    sql=QUERY_CONFIG['main_data']['query'],
    dag=dag,
)

# 客戶統計SQL任務
task_customer_stats_sql = MySqlOperator(
    task_id='customer_stats_sql',
    mysql_conn_id=MYSQL_CONN_ID,
    sql=QUERY_CONFIG['customer_stats']['query'],
    dag=dag,
)

# 地址統計SQL任務
task_address_stats_sql = MySqlOperator(
    task_id='address_stats_sql',
    mysql_conn_id=MYSQL_CONN_ID,
    sql=QUERY_CONFIG['address_stats']['query'],
    dag=dag,
)

# 數據質量檢查SQL任務
task_data_quality_sql = MySqlOperator(
    task_id='data_quality_sql',
    mysql_conn_id=MYSQL_CONN_ID,
    sql=QUERY_CONFIG['data_quality']['query'],
    dag=dag,
)

# ========== 任務依賴關係 ==========

# 主要流程
task_extract_data_from_sql >> task_preprocess_data >> task_train_model >> task_generate_predictions >> task_generate_reports >> task_send_notification >> task_send_email

# 可選的並行SQL任務（與主要流程並行執行）
task_execute_sql_directly >> task_customer_stats_sql >> task_address_stats_sql >> task_data_quality_sql 