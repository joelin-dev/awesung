import pandas as pd
import numpy as np
import mlflow
import mlflow.xgboost
from xgboost import XGBClassifier
from sklearn.model_selection import KFold, train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import LabelEncoder
import category_encoders as ce
import warnings
warnings.filterwarnings('ignore')

def safe_mlflow_experiments(df_model):
    """
    完全安全的 MLflow 實驗版本
    使用數字 ID 避免所有特殊字符問題
    """
    print("🚀 開始安全 MLflow 實驗...")
    
    # 1. 處理 NaN 值
    df_model_clean = df_model.copy()
    df_model_clean['客人'] = df_model_clean['客人'].fillna('unknown_customer')
    
    # 2. 創建客戶 ID 映射
    unique_customers = df_model_clean['客人'].unique()
    customer_id_map = {customer: f"customer_{i:03d}" for i, customer in enumerate(unique_customers, 1)}
    
    # 3. 創建帶權重的數據
    df_model_weighted = df_model_clean.copy()
    df_model_weighted['customer_id'] = df_model_weighted['客人'].map(customer_id_map)
    
    # 計算客戶權重（基於訂單量）
    customer_counts = df_model_weighted['客人'].value_counts()
    max_orders = customer_counts.max()
    customer_weights = {}
    
    for customer in unique_customers:
        order_count = customer_counts[customer]
        # 權重範圍：1.0 到 5.0
        weight = 1.0 + (order_count / max_orders) * 4.0
        customer_weights[customer] = min(weight, 5.0)
    
    print(f"📊 處理了 {df_model['客人'].isna().sum()} 個 NaN 值")
    
    # 應用權重
    df_model_weighted['sample_weight'] = df_model_weighted['客人'].map(customer_weights)
    
    print(f"✅ 客戶映射完成，共 {len(unique_customers)} 個客戶")
    print(f"📊 權重範圍: {min(customer_weights.values()):.2f} - {max(customer_weights.values()):.2f}")
    
    # 3. 特徵工程
    print("🔧 特徵工程...")
    
    # 數值特徵
    numeric_features = ['box_count', 'total_price', 'insurance_value', 'declared_value', 
                       'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday', 'next_day_online']
    
    # 分類特徵
    categorical_features = ['shipper_state_or_province', 'package_type', 'customer_id']
    
    # 處理分類特徵
    df_model_weighted_encoded = df_model_weighted.copy()
    
    # 對少數分類特徵進行 One-Hot 編碼
    for feature in ['shipper_state_or_province', 'package_type']:
        if df_model_weighted[feature].nunique() < 50:
            dummies = pd.get_dummies(df_model_weighted[feature], prefix=feature)
            df_model_weighted_encoded = pd.concat([df_model_weighted_encoded, dummies], axis=1)
    
    # 對客戶 ID 進行 Label 編碼
    le_customer = LabelEncoder()
    df_model_weighted_encoded['customer_id_encoded'] = le_customer.fit_transform(df_model_weighted_encoded['customer_id'])
    
    # 準備特徵和目標
    feature_columns = numeric_features + [col for col in df_model_weighted_encoded.columns if col.startswith(('shipper_state_or_province_', 'package_type_'))] + ['customer_id_encoded']
    X = df_model_weighted_encoded[feature_columns]
    y = (df_model_weighted_encoded['next_day_online'] == 0).astype(int)  # 0表示當天上網
    sample_weights = df_model_weighted_encoded['sample_weight']
    
    print(f"✅ 特徵工程完成，特徵數量: {len(feature_columns)}")
    
    # 4. 運行實驗
    experiments = [
        {
            'name': 'base_model',
            'params': {'n_estimators': 100, 'max_depth': 6, 'learning_rate': 0.1},
            'description': '基礎模型'
        },
        {
            'name': 'high_weights',
            'params': {'n_estimators': 150, 'max_depth': 8, 'learning_rate': 0.05},
            'description': '高權重優化'
        },
        {
            'name': 'balanced_model',
            'params': {'n_estimators': 200, 'max_depth': 7, 'learning_rate': 0.08, 'subsample': 0.8},
            'description': '平衡模型'
        },
        {
            'name': 'optimized_model',
            'params': {'n_estimators': 300, 'max_depth': 9, 'learning_rate': 0.03, 'subsample': 0.9, 'colsample_bytree': 0.8},
            'description': '優化模型'
        }
    ]
    
    results = []
    
    for exp in experiments:
        print(f"\n🔬 運行實驗: {exp['description']}")
        
        with mlflow.start_run(run_name=exp['name']):
            # 記錄實驗參數
            mlflow.log_param("experiment_name", exp['name'])
            mlflow.log_param("description", exp['description'])
            mlflow.log_param("n_estimators", exp['params']['n_estimators'])
            mlflow.log_param("max_depth", exp['params']['max_depth'])
            mlflow.log_param("learning_rate", exp['params']['learning_rate'])
            
            # 記錄客戶信息（使用安全的數字 ID）
            mlflow.log_param("total_customers", len(unique_customers))
            mlflow.log_param("total_orders", len(df_model_weighted))
            
            # 記錄權重信息
            mlflow.log_param("min_weight", min(customer_weights.values()))
            mlflow.log_param("max_weight", max(customer_weights.values()))
            mlflow.log_param("avg_weight", np.mean(list(customer_weights.values())))
            
            # 記錄特徵信息
            mlflow.log_param("feature_count", len(feature_columns))
            mlflow.log_param("numeric_features", len(numeric_features))
            mlflow.log_param("categorical_features", len(categorical_features))
            
            # 訓練模型
            model = XGBClassifier(**exp['params'], random_state=42)
            
            # 5折交叉驗證
            kf = KFold(n_splits=5, shuffle=True, random_state=42)
            cv_scores = {'accuracy': [], 'precision': [], 'recall': [], 'f1': [], 'roc_auc': []}
            
            for fold, (train_idx, val_idx) in enumerate(kf.split(X), 1):
                X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
                y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
                w_train = sample_weights.iloc[train_idx]
                
                model.fit(X_train, y_train, sample_weight=w_train)
                y_pred = model.predict(X_val)
                y_pred_proba = model.predict_proba(X_val)[:, 1]
                
                cv_scores['accuracy'].append(accuracy_score(y_val, y_pred))
                cv_scores['precision'].append(precision_score(y_val, y_pred, zero_division=0))
                cv_scores['recall'].append(recall_score(y_val, y_pred, zero_division=0))
                cv_scores['f1'].append(f1_score(y_val, y_pred, zero_division=0))
                cv_scores['roc_auc'].append(roc_auc_score(y_val, y_pred_proba))
                
                print(f"  Fold {fold}: Accuracy={cv_scores['accuracy'][-1]:.4f}, F1={cv_scores['f1'][-1]:.4f}")
            
            # 記錄平均指標
            for metric, scores in cv_scores.items():
                mean_score = np.mean(scores)
                std_score = np.std(scores)
                mlflow.log_metric(f"cv_{metric}_mean", mean_score)
                mlflow.log_metric(f"cv_{metric}_std", std_score)
                mlflow.log_metric(f"cv_{metric}_min", min(scores))
                mlflow.log_metric(f"cv_{metric}_max", max(scores))
            
            # 記錄模型
            mlflow.xgboost.log_model(model, "model")
            
            # 保存結果
            result = {
                'run_name': exp['name'],
                'description': exp['description'],
                'overall_accuracy': np.mean(cv_scores['accuracy']),
                'overall_precision': np.mean(cv_scores['precision']),
                'overall_recall': np.mean(cv_scores['recall']),
                'overall_f1_score': np.mean(cv_scores['f1']),
                'overall_roc_auc': np.mean(cv_scores['roc_auc'])
            }
            results.append(result)
            
            print(f"✅ {exp['description']} 完成")
    
    # 5. 創建結果 DataFrame
    results_df = pd.DataFrame(results)
    results_df = results_df.sort_values('overall_f1_score', ascending=False)
    
    print(f"\n🏆 實驗完成！最佳模型: {results_df.iloc[0]['description']}")
    print(f"📊 最佳 F1 分數: {results_df.iloc[0]['overall_f1_score']:.4f}")
    
    return results_df

def compare_safe_experiments():
    """
    比較安全實驗結果
    """
    try:
        # 讀取最新的實驗結果
        client = mlflow.tracking.MlflowClient()
        experiment = client.get_experiment_by_name("delivery_prediction_experiments")
        
        if experiment is None:
            print("❌ 沒有找到實驗結果")
            return None
        
        runs = client.search_runs(
            experiment_ids=[experiment.experiment_id],
            order_by=["metrics.cv_f1_mean DESC"]
        )
        
        results = []
        for run in runs:
            data = run.data
            results.append({
                'run_name': data.params.get('experiment_name', 'unknown'),
                'description': data.params.get('description', 'unknown'),
                'overall_accuracy': data.metrics.get('cv_accuracy_mean', 0),
                'overall_precision': data.metrics.get('cv_precision_mean', 0),
                'overall_recall': data.metrics.get('cv_recall_mean', 0),
                'overall_f1_score': data.metrics.get('cv_f1_mean', 0),
                'overall_roc_auc': data.metrics.get('cv_roc_auc_mean', 0)
            })
        
        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('overall_f1_score', ascending=False)
        
        return results_df
        
    except Exception as e:
        print(f"❌ 比較實驗時出錯: {e}")
        return None 