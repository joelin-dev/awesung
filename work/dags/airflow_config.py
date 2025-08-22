# ========== Airflow 配置文件 ==========

import os
from datetime import timedelta

# ========== 基本配置 ==========

# Airflow 主目錄
AIRFLOW_HOME = os.getenv('AIRFLOW_HOME', '/opt/airflow')

# 數據庫配置
DATABASE_CONFIG = {
    'host': 'localhost',
    'port': 5432,
    'database': 'airflow',
    'username': 'airflow',
    'password': 'airflow'
}

# ========== 數據路徑配置 ==========

DATA_PATHS = {
    'raw_data': '預測提貨/全數據_0731.xlsx',
    'processed_data': '/tmp/processed_data_{date}.pkl',
    'preprocessed_data': '/tmp/preprocessed_data_{date}.pkl',
    'model_path': '/tmp/model_{date}.pkl',
    'predictions_path': '/tmp/predictions_{date}.xlsx',
    'reports_dir': 'reports/{date}',
    'mlruns_dir': 'c:/awesung/work/mlruns'
}

# ========== 模型配置 ==========

MODEL_CONFIG = {
    'model_type': 'XGBClassifier',
    'hyperparameters': {
        'n_estimators': 100,
        'max_depth': 5,
        'learning_rate': 0.1,
        'subsample': 0.8,
        'colsample_bytree': 0.8,
        'use_label_encoder': False,
        'eval_metric': 'logloss',
        'random_state': 42
    },
    'cross_validation': {
        'n_splits': 5,
        'shuffle': True,
        'random_state': 42
    },
    'feature_engineering': {
        'categorical_features': [
            'shipper_address1_clean', 'shipper_state_or_province', '客人',
            'package_type', 'shipper_name'
        ],
        'numeric_features': [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
        ],
        'target_encoding_cols': ['客人', 'shipper_name', 'shipper_address1_clean'],
        'onehot_cols': ['shipper_state_or_province', 'package_type']
    }
}

# ========== 通知配置 ==========

NOTIFICATION_CONFIG = {
    'email': {
        'smtp_host': 'smtp.gmail.com',
        'smtp_port': 587,
        'smtp_user': 'your-email@gmail.com',
        'smtp_password': 'your-app-password',
        'recipients': ['admin@company.com', 'data-team@company.com'],
        'sender': 'airflow@company.com'
    },
    'slack': {
        'webhook_url': 'https://hooks.slack.com/services/YOUR/WEBHOOK/URL',
        'channel': '#data-alerts'
    },
    'performance_thresholds': {
        'min_accuracy': 0.7,
        'min_roc_auc': 0.6,
        'min_precision': 0.6,
        'min_recall': 0.5
    }
}

# ========== 調度配置 ==========

SCHEDULE_CONFIG = {
    'daily_training': '0 2 * * *',  # 每天凌晨2點
    'weekly_retraining': '0 3 * * 0',  # 每週日凌晨3點
    'monthly_evaluation': '0 4 1 * *',  # 每月1號凌晨4點
    'data_validation': '0 */6 * * *',  # 每6小時檢查一次數據
}

# ========== 報告配置 ==========

REPORT_CONFIG = {
    'charts': {
        'figure_size': (12, 8),
        'dpi': 300,
        'style': 'seaborn-v0_8'
    },
    'export_formats': ['xlsx', 'csv', 'json'],
    'retention_days': 30,  # 報告保留天數
    'backup_enabled': True,
    'backup_path': 'backups/reports'
}

# ========== 錯誤處理配置 ==========

ERROR_HANDLING_CONFIG = {
    'max_retries': 3,
    'retry_delay': timedelta(minutes=10),
    'retry_exponential_backoff': True,
    'retry_multiplier': 2,
    'max_retry_delay': timedelta(hours=1),
    'email_on_failure': True,
    'email_on_retry': False,
    'log_level': 'INFO'
}

# ========== 環境變數配置 ==========

ENVIRONMENT_VARS = {
    'PYTHONPATH': f'{AIRFLOW_HOME}/dags',
    'MLFLOW_TRACKING_URI': f'file:///{DATA_PATHS["mlruns_dir"]}',
    'PANDAS_MODE': 'warn',
    'NUMPY_MODE': 'warn'
}

# ========== 客戶權重配置 ==========

CUSTOMER_WEIGHTS = {
    'COSTWAY': 3.0,
    '艾威克斯': 2.5,
    'BG棒谷': 2.0,
    'XINCHENG FUTURE': 1.8,
    'Linkw': 1.5,
    'default': 1.0
}

# ========== 數據質量檢查配置 ==========

DATA_QUALITY_CONFIG = {
    'required_columns': [
        'pay_time', 'online_date', '客人', 'shipper_name',
        'box_count', 'total_price', 'shipper_address1'
    ],
    'date_range_check': {
        'min_days': 30,
        'max_days': 365
    },
    'missing_data_threshold': 0.1,  # 允許10%的缺失數據
    'outlier_threshold': 3.0,  # 標準差倍數
    'duplicate_check': True
}

# ========== 模型監控配置 ==========

MODEL_MONITORING_CONFIG = {
    'drift_detection': {
        'enabled': True,
        'window_size': 30,  # 天
        'threshold': 0.1
    },
    'performance_tracking': {
        'metrics': ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc'],
        'baseline': {
            'accuracy': 0.75,
            'precision': 0.70,
            'recall': 0.65,
            'f1_score': 0.67,
            'roc_auc': 0.75
        }
    },
    'alerting': {
        'performance_degradation': 0.05,  # 性能下降5%觸發警報
        'data_drift': 0.1,  # 數據漂移10%觸發警報
        'model_age_days': 7  # 模型超過7天觸發重新訓練警報
    }
}

# ========== 工具函數 ==========

def get_data_path(path_type, date_str):
    """獲取格式化的數據路徑"""
    return DATA_PATHS[path_type].format(date=date_str)

def get_model_config():
    """獲取模型配置"""
    return MODEL_CONFIG

def get_notification_config():
    """獲取通知配置"""
    return NOTIFICATION_CONFIG

def get_customer_weight(customer_name):
    """獲取客戶權重"""
    return CUSTOMER_WEIGHTS.get(customer_name, CUSTOMER_WEIGHTS['default'])

def validate_data_quality(df):
    """驗證數據質量"""
    issues = []
    
    # 檢查必需欄位
    missing_columns = [col for col in DATA_QUALITY_CONFIG['required_columns'] if col not in df.columns]
    if missing_columns:
        issues.append(f"缺少必需欄位: {missing_columns}")
    
    # 檢查數據量
    if len(df) < 100:
        issues.append(f"數據量過少: {len(df)} 筆")
    
    # 檢查缺失值
    missing_ratio = df.isnull().sum().sum() / (len(df) * len(df.columns))
    if missing_ratio > DATA_QUALITY_CONFIG['missing_data_threshold']:
        issues.append(f"缺失值比例過高: {missing_ratio:.2%}")
    
    return issues

def check_performance_thresholds(metrics):
    """檢查性能閾值"""
    violations = []
    thresholds = NOTIFICATION_CONFIG['performance_thresholds']
    
    for metric, threshold in thresholds.items():
        if metric in metrics and metrics[metric] < threshold:
            violations.append(f"{metric}: {metrics[metric]:.3f} < {threshold}")
    
    return violations 