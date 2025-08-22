import pandas as pd
import numpy as np
import mlflow
import mlflow.xgboost
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
import category_encoders as ce
from xgboost import XGBClassifier
from datetime import datetime
import warnings
import re
warnings.filterwarnings('ignore')

def run_mlflow_experiments(df_model):
    """運行所有 MLflow 實驗"""
    experiment_name = "delivery_prediction_experiments"
    mlflow.set_experiment(experiment_name)
    
    # 自動計算客戶權重（基於訂單量）
    customer_counts = df_model['客人'].value_counts()
    total_orders = len(df_model)
    
    # 計算權重：訂單量越多，權重越高（但設上限避免過度偏向）
    customer_weights = {}
    customer_mapping = {}  # 客戶名稱到編號的映射
    
    for i, (customer, count) in enumerate(customer_counts.items()):
        customer_id = f"customer_{i+1:03d}"  # 例如: customer_001, customer_002
        customer_mapping[customer] = customer_id
        
        # 權重計算：基於訂單量比例，但設上限為5.0
        weight = min(5.0, max(1.0, (count / total_orders) * 20))
        customer_weights[customer_id] = weight
    
    print(f"📊 客戶權重自動計算結果:")
    for customer, customer_id in customer_mapping.items():
        weight = customer_weights[customer_id]
        print(f"  {customer_id}: {customer} (權重: {weight:.2f}, 訂單量: {customer_counts[customer]})")
    
    # 實驗 1: 基準模型
    with mlflow.start_run(run_name="baseline_model"):
        print("🚀 開始實驗: 基準模型")
        
        # 記錄參數
        mlflow.log_param("model_type", "XGBoost")
        mlflow.log_param("customer_weighting", "none")
        mlflow.log_param("customer_order_features", "none")
        
        # 記錄客戶映射表（清理後的客戶名稱）
        for customer, customer_id in customer_mapping.items():
            # 清理客戶名稱：移除特殊字符，保留基本信息
            cleaned_customer = re.sub(r'[^\w\s]', '', customer)  # 移除特殊符號
            cleaned_customer = re.sub(r'\s+', '_', cleaned_customer)  # 空格替換為下劃線
            cleaned_customer = re.sub(r'_+', '_', cleaned_customer)  # 連續下劃線替換為單個
            cleaned_customer = cleaned_customer.strip('_')  # 移除開頭和結尾的下劃線
            
            # 如果清理後為空，使用原始名稱的拼音或編號
            if not cleaned_customer:
                cleaned_customer = f"customer_{customer_id.split('_')[-1]}"
            
            # 限制長度，避免標籤值過長
            if len(cleaned_customer) > 50:
                cleaned_customer = cleaned_customer[:47] + "..."
            
            mlflow.set_tag(f"customer_mapping_{customer_id}", cleaned_customer)
        
        # 基準特徵
        categorical_features = [
            'shipper_address1_clean', 'shipper_state_or_province', '客人',
            'package_type', 'shipper_name'
        ]
        
        numeric_features = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
        ]
        
        # 運行交叉驗證
        oof_preds, oof_proba = run_cross_validation(df_model, categorical_features, numeric_features)
        
        # 記錄指標
        log_metrics(df_model['next_day_online'], oof_preds, oof_proba, "overall_")
        log_customer_metrics(df_model, oof_preds, list(customer_mapping.keys()))
        
        print("✅ 基準模型實驗完成")
    
    # 實驗 2: 客戶權重優化
    with mlflow.start_run(run_name="customer_weighting"):
        print("🚀 開始實驗: 客戶權重優化")
        
        # 記錄參數
        mlflow.log_param("model_type", "XGBoost")
        mlflow.log_param("customer_weighting", "enabled")
        mlflow.log_param("customer_order_features", "none")
        mlflow.log_param("weight_calculation_method", "order_count_based")
        
        # 記錄客戶權重（使用編號）
        for customer_id, weight in customer_weights.items():
            mlflow.log_param(f"weight_{customer_id}", weight)
        
        # 記錄客戶映射表（清理後的客戶名稱）
        for customer, customer_id in customer_mapping.items():
            # 清理客戶名稱：移除特殊字符，保留基本信息
            cleaned_customer = re.sub(r'[^\w\s]', '', customer)  # 移除特殊符號
            cleaned_customer = re.sub(r'\s+', '_', cleaned_customer)  # 空格替換為下劃線
            cleaned_customer = re.sub(r'_+', '_', cleaned_customer)  # 連續下劃線替換為單個
            cleaned_customer = cleaned_customer.strip('_')  # 移除開頭和結尾的下劃線
            
            # 如果清理後為空，使用原始名稱的拼音或編號
            if not cleaned_customer:
                cleaned_customer = f"customer_{customer_id.split('_')[-1]}"
            
            # 限制長度，避免標籤值過長
            if len(cleaned_customer) > 50:
                cleaned_customer = cleaned_customer[:47] + "..."
            
            mlflow.set_tag(f"customer_mapping_{customer_id}", cleaned_customer)
        
        # 添加樣本權重（需要將客戶名稱轉換為編號）
        df_model_weighted = df_model.copy()
        df_model_weighted['customer_id'] = df_model_weighted['客人'].map(customer_mapping)
        df_model_weighted['sample_weight'] = df_model_weighted['customer_id'].map(customer_weights).fillna(1.0)
        
        # 基準特徵
        categorical_features = [
            'shipper_address1_clean', 'shipper_state_or_province', '客人',
            'package_type', 'shipper_name'
        ]
        
        numeric_features = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
        ]
        
        # 運行交叉驗證（帶權重）
        oof_preds, oof_proba = run_cross_validation_with_weights(
            df_model_weighted, categorical_features, numeric_features
        )
        
        # 記錄指標
        log_metrics(df_model['next_day_online'], oof_preds, oof_proba, "overall_")
        log_customer_metrics(df_model, oof_preds, list(customer_mapping.keys()))
        
        print("✅ 客戶權重優化實驗完成")
    
    # 實驗 3: 客戶訂單量特徵
    with mlflow.start_run(run_name="customer_order_features"):
        print("🚀 開始實驗: 客戶訂單量特徵")
        
        # 記錄參數
        mlflow.log_param("model_type", "XGBoost")
        mlflow.log_param("customer_weighting", "none")
        mlflow.log_param("customer_order_features", "enabled")
        
        # 記錄客戶映射表（清理後的客戶名稱）
        for customer, customer_id in customer_mapping.items():
            # 清理客戶名稱：移除特殊字符，保留基本信息
            cleaned_customer = re.sub(r'[^\w\s]', '', customer)  # 移除特殊符號
            cleaned_customer = re.sub(r'\s+', '_', cleaned_customer)  # 空格替換為下劃線
            cleaned_customer = re.sub(r'_+', '_', cleaned_customer)  # 連續下劃線替換為單個
            cleaned_customer = cleaned_customer.strip('_')  # 移除開頭和結尾的下劃線
            
            # 如果清理後為空，使用原始名稱的拼音或編號
            if not cleaned_customer:
                cleaned_customer = f"customer_{customer_id.split('_')[-1]}"
            
            # 限制長度，避免標籤值過長
            if len(cleaned_customer) > 50:
                cleaned_customer = cleaned_customer[:47] + "..."
            
            mlflow.set_tag(f"customer_mapping_{customer_id}", cleaned_customer)
        
        # 添加客戶訂單量特徵
        df_model_enhanced = add_customer_order_features(df_model)
        
        # 基準特徵 + 客戶特徵
        categorical_features = [
            'shipper_address1_clean', 'shipper_state_or_province', '客人',
            'package_type', 'shipper_name'
        ]
        
        numeric_features = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday',
            'customer_total_orders', 'customer_daily_orders', 'customer_weekly_orders'
        ]
        
        # 運行交叉驗證
        oof_preds, oof_proba = run_cross_validation(df_model_enhanced, categorical_features, numeric_features)
        
        # 記錄指標
        log_metrics(df_model['next_day_online'], oof_preds, oof_proba, "overall_")
        log_customer_metrics(df_model_enhanced, oof_preds, list(customer_mapping.keys()))
        
        print("✅ 客戶訂單量特徵實驗完成")
    
    # 實驗 4: 組合優化
    with mlflow.start_run(run_name="combined_optimization"):
        print("🚀 開始實驗: 組合優化")
        
        # 記錄參數
        mlflow.log_param("model_type", "XGBoost")
        mlflow.log_param("customer_weighting", "enabled")
        mlflow.log_param("customer_order_features", "enabled")
        mlflow.log_param("weight_calculation_method", "order_count_based")
        
        # 記錄客戶權重（使用編號）
        for customer_id, weight in customer_weights.items():
            mlflow.log_param(f"weight_{customer_id}", weight)
        
        # 記錄客戶映射表（清理後的客戶名稱）
        for customer, customer_id in customer_mapping.items():
            # 清理客戶名稱：移除特殊字符，保留基本信息
            cleaned_customer = re.sub(r'[^\w\s]', '', customer)  # 移除特殊符號
            cleaned_customer = re.sub(r'\s+', '_', cleaned_customer)  # 空格替換為下劃線
            cleaned_customer = re.sub(r'_+', '_', cleaned_customer)  # 連續下劃線替換為單個
            cleaned_customer = cleaned_customer.strip('_')  # 移除開頭和結尾的下劃線
            
            # 如果清理後為空，使用原始名稱的拼音或編號
            if not cleaned_customer:
                cleaned_customer = f"customer_{customer_id.split('_')[-1]}"
            
            # 限制長度，避免標籤值過長
            if len(cleaned_customer) > 50:
                cleaned_customer = cleaned_customer[:47] + "..."
            
            mlflow.set_tag(f"customer_mapping_{customer_id}", cleaned_customer)
        
        # 添加客戶訂單量特徵
        df_model_enhanced = add_customer_order_features(df_model)
        
        # 添加樣本權重
        df_model_enhanced['customer_id'] = df_model_enhanced['客人'].map(customer_mapping)
        df_model_enhanced['sample_weight'] = df_model_enhanced['customer_id'].map(customer_weights).fillna(1.0)
        
        # 基準特徵 + 客戶特徵
        categorical_features = [
            'shipper_address1_clean', 'shipper_state_or_province', '客人',
            'package_type', 'shipper_name'
        ]
        
        numeric_features = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday',
            'customer_total_orders', 'customer_daily_orders', 'customer_weekly_orders'
        ]
        
        # 運行交叉驗證（帶權重）
        oof_preds, oof_proba = run_cross_validation_with_weights(
            df_model_enhanced, categorical_features, numeric_features
        )
        
        # 記錄指標
        log_metrics(df_model['next_day_online'], oof_preds, oof_proba, "overall_")
        log_customer_metrics(df_model_enhanced, oof_preds, list(customer_mapping.keys()))
        
        print("✅ 組合優化實驗完成")

def add_customer_order_features(df_model):
    """
    添加客戶訂單量相關特徵
    """
    df_enhanced = df_model.copy()
    
    # 計算客戶總訂單量
    customer_order_counts = df_enhanced.groupby('客人')['trk'].count().reset_index()
    customer_order_counts.columns = ['客人', 'customer_total_orders']
    
    # 客戶分層
    def categorize_customer(orders):
        if orders >= 1000:
            return 'VIP'
        elif orders >= 500:
            return 'Premium'
        elif orders >= 100:
            return 'Regular'
        else:
            return 'Small'
    
    customer_order_counts['customer_tier'] = customer_order_counts['customer_total_orders'].apply(categorize_customer)
    
    # 計算每日和每週訂單量
    df_enhanced['customer_daily_orders'] = df_enhanced.groupby(['客人', 'online_date'])['trk'].transform('count')
    
    # 如果沒有 week 欄位，從 online_date 創建
    if 'week' not in df_enhanced.columns:
        df_enhanced['week'] = pd.to_datetime(df_enhanced['online_date']).dt.to_period('W').astype(str)
    
    df_enhanced['customer_weekly_orders'] = df_enhanced.groupby(['客人', 'week'])['trk'].transform('count')
    
    # 合併特徵
    df_enhanced = df_enhanced.merge(customer_order_counts, on='客人', how='left')
    
    return df_enhanced

def run_cross_validation(df_model, categorical_features, numeric_features):
    """
    運行標準交叉驗證
    """
    X = df_model[categorical_features + numeric_features]
    y = df_model['next_day_online']
    
    oof_preds = np.zeros(len(X))
    oof_proba = np.zeros(len(X))
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    for fold, (train_idx, val_idx) in enumerate(kf.split(X)):
        X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
        y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
        
        # Target Encoding
        target_encoder = ce.TargetEncoder(cols=['客人', 'shipper_name', 'shipper_address1_clean'], smoothing=5)
        X_train_target = target_encoder.fit_transform(X_train[['客人', 'shipper_name', 'shipper_address1_clean']], y_train)
        X_val_target = target_encoder.transform(X_val[['客人', 'shipper_name', 'shipper_address1_clean']])
        
        # One-Hot Encoding
        onehot_cols = ['shipper_state_or_province', 'package_type']
        if 'customer_tier' in categorical_features:
            onehot_cols.append('customer_tier')
            
        X_train_onehot = pd.get_dummies(X_train[onehot_cols], drop_first=True)
        X_val_onehot = pd.get_dummies(X_val[onehot_cols], drop_first=True)
        X_val_onehot = X_val_onehot.reindex(columns=X_train_onehot.columns, fill_value=0)
        
        # Numeric features
        X_train_numeric = X_train[numeric_features]
        X_val_numeric = X_val[numeric_features]
        
        # 合併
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
        y_pred_val = model.predict(X_val_final)
        y_proba_val = model.predict_proba(X_val_final)[:, 1]
        
        oof_preds[val_idx] = y_pred_val
        oof_proba[val_idx] = y_proba_val
    
    return oof_preds, oof_proba

def run_cross_validation_with_weights(df_model, categorical_features, numeric_features):
    """
    運行帶權重的交叉驗證
    """
    X = df_model[categorical_features + numeric_features]
    y = df_model['next_day_online']
    sample_weights = df_model['sample_weight']
    
    oof_preds = np.zeros(len(X))
    oof_proba = np.zeros(len(X))
    kf = KFold(n_splits=5, shuffle=True, random_state=42)
    
    for fold, (train_idx, val_idx) in enumerate(kf.split(X)):
        X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
        y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
        weights_train = sample_weights.iloc[train_idx]
        
        # Target Encoding
        target_encoder = ce.TargetEncoder(cols=['客人', 'shipper_name', 'shipper_address1_clean'], smoothing=5)
        X_train_target = target_encoder.fit_transform(X_train[['客人', 'shipper_name', 'shipper_address1_clean']], y_train)
        X_val_target = target_encoder.transform(X_val[['客人', 'shipper_name', 'shipper_address1_clean']])
        
        # One-Hot Encoding
        onehot_cols = ['shipper_state_or_province', 'package_type']
        if 'customer_tier' in categorical_features:
            onehot_cols.append('customer_tier')
            
        X_train_onehot = pd.get_dummies(X_train[onehot_cols], drop_first=True)
        X_val_onehot = pd.get_dummies(X_val[onehot_cols], drop_first=True)
        X_val_onehot = X_val_onehot.reindex(columns=X_train_onehot.columns, fill_value=0)
        
        # Numeric features
        X_train_numeric = X_train[numeric_features]
        X_val_numeric = X_val[numeric_features]
        
        # 合併
        X_train_final = pd.concat([X_train_target, X_train_onehot, X_train_numeric], axis=1)
        X_val_final = pd.concat([X_val_target, X_val_onehot, X_val_numeric], axis=1)
        
        # 訓練模型（帶權重）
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
        
        model.fit(X_train_final, y_train, sample_weight=weights_train)
        
        # 預測
        y_pred_val = model.predict(X_val_final)
        y_proba_val = model.predict_proba(X_val_final)[:, 1]
        
        oof_preds[val_idx] = y_pred_val
        oof_proba[val_idx] = y_proba_val
    
    return oof_preds, oof_proba

def log_metrics(y_true, y_pred, y_pred_proba=None, prefix=""):
    """
    記錄各種評估指標
    """
    metrics = {
        f"{prefix}accuracy": accuracy_score(y_true, y_pred),
        f"{prefix}precision": precision_score(y_true, y_pred),
        f"{prefix}recall": recall_score(y_true, y_pred),
        f"{prefix}f1_score": f1_score(y_true, y_pred)
    }
    
    if y_pred_proba is not None:
        metrics[f"{prefix}roc_auc"] = roc_auc_score(y_true, y_pred_proba)
        
    mlflow.log_metrics(metrics)
    return metrics

def log_customer_metrics(df_model, y_pred, important_customers):
    """
    記錄重要客戶的特定指標
    """
    df_model['y_pred'] = y_pred
    df_model['correct'] = (df_model['next_day_online'] == df_model['y_pred']).astype(int)
    
    # 重要客戶準確率
    important_mask = df_model['客人'].isin(important_customers)
    important_acc = df_model[important_mask]['correct'].mean()
    general_acc = df_model[~important_mask]['correct'].mean()
    
    mlflow.log_metrics({
        "important_customers_accuracy": important_acc,
        "general_customers_accuracy": general_acc,
        "accuracy_gap": important_acc - general_acc
    })
    
    return {
        "important_customers_accuracy": important_acc,
        "general_customers_accuracy": general_acc,
        "accuracy_gap": important_acc - general_acc
    }

def compare_experiments():
    """
    比較所有實驗結果
    """
    experiment_name = "delivery_prediction_experiments"
    experiment = mlflow.get_experiment_by_name(experiment_name)
    runs = mlflow.search_runs(experiment_ids=[experiment.experiment_id])
    
    # 提取關鍵指標
    comparison_data = []
    for _, run in runs.iterrows():
        comparison_data.append({
            'run_name': run['tags.mlflow.runName'],
            'overall_accuracy': run['metrics.overall_accuracy'],
            'important_customers_accuracy': run['metrics.important_customers_accuracy'],
            'general_customers_accuracy': run['metrics.general_customers_accuracy'],
            'accuracy_gap': run['metrics.accuracy_gap'],
            'overall_f1_score': run['metrics.overall_f1_score'],
            'overall_roc_auc': run['metrics.overall_roc_auc']
        })
    
    comparison_df = pd.DataFrame(comparison_data)
    
    # 保存比較結果
    comparison_df.to_excel(f'experiment_comparison_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx', index=False)
    
    print("📊 實驗比較結果:")
    print(comparison_df)
    
    return comparison_df

# 使用示例
if __name__ == "__main__":
    print("🔬 開始 ML 實驗追蹤...")
    
    # 假設您已經有 df_model 資料
    # 請在這裡載入您的資料
    # df_model = pd.read_excel("your_data.xlsx")
    
    # 運行所有實驗
    # run_mlflow_experiments(df_model)
    
    # 比較實驗結果
    # comparison_results = compare_experiments()
    
    print("🎉 實驗追蹤系統準備完成！")
    print("請在您的 notebook 中執行 run_mlflow_experiments(df_model) 來開始實驗。") 