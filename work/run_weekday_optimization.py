#!/usr/bin/env python3
"""
星期權重優化腳本 - 可直接運行版本
針對星期二和星期五預測偏差進行優化
"""

import pandas as pd
import numpy as np
import mlflow
import os
import re
from datetime import datetime, timedelta
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from xgboost import XGBClassifier
import category_encoders as ce
import warnings
warnings.filterwarnings('ignore')

def load_and_prepare_data():
    """
    加載和準備數據
    """
    print("📊 加載數據...")
    
    # 讀取數據
    df = pd.read_excel(r"預測提貨\全數據_0731.xlsx")
    print(f"✅ 數據讀取完成，形狀: {df.shape}")
    
    # 過濾近三天資料
    if 'pay_time' in df.columns:
        df['pay_time'] = pd.to_datetime(df['pay_time'])
        three_days_ago = datetime.now() - timedelta(days=3)
        df = df[df['pay_time'] < three_days_ago].copy()
        print(f"🕐 過濾後資料量: {len(df)} (移除近3天資料)")
    
    # 地址清理函數
    def clean_address(address):
        if pd.isna(address):
            return address
        address = str(address).lower()
        address = re.sub(r'\brd\b', 'road', address)
        address = re.sub(r'\bave\b', 'avenue', address)
        address = re.sub(r'\bste\b', 'suite', address)
        address = re.sub(r'\bst\b', 'street', address)
        address = re.sub(r'\bdr\b', 'drive', address)
        address = re.sub(r'[^\w\s]', '', address)
        address = re.sub(r'\s+', ' ', address).strip()
        parts = address.split()
        if len(parts) > 2:
            address = ' '.join(parts[:3])
        return address
    
    # 地址清理
    df['shipper_address1_clean'] = df['shipper_address1'].apply(clean_address)
    print("✅ 地址清理完成")
    
    # 時間處理
    df['pay_time_local'] = pd.to_datetime(df['pay_time_local'])
df['online_time_local'] = pd.to_datetime(df['online_time_local'])
    
    df_new = df.copy()
    df_new['pay_day_shift'] = df_new['pay_time_local'] - pd.Timedelta(hours=5)
    df_new['custom_day'] = df_new['pay_day_shift'].dt.date
    df_new['online_day'] = df_new['online_time_local'].dt.date
    df_new['online_date'] = df_new['custom_day'] + pd.Timedelta(days=1)
    df_new['next_day_online'] = (df_new['online_day'] == df_new['online_date']).astype(int)
    
    # 特徵工程
    df_new['pay_hour'] = df_new['pay_time_local'].dt.hour
    df_new['pay_weekday'] = df_new['pay_time_local'].dt.weekday
    
    # 選定特徵
    categorical_features = [
        'shipper_address1_clean', 'shipper_state_or_province', '客人',
        'package_type', 'shipper_name'
    ]
    
    numeric_features = [
        'box_count', 'total_price', 'insurance_value', 'declared_value',
        'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
    ]
    
    target_col = 'next_day_online'
    
    # 創建模型數據
    df_model = df_new[categorical_features + numeric_features + [target_col, 'trk', 'online_date']].copy()
    df_model = df_model.dropna(subset=[target_col])
    
    print(f"✅ 模型數據創建完成，形狀: {df_model.shape}")
    print(f"📊 客戶數量: {df_model['客人'].nunique()}")
    print(f"📊 目標變量分佈: {df_model[target_col].value_counts()}")
    print(f"📊 正樣本比例: {df_model[target_col].mean():.3f}")
    
    return df_model

def create_weekday_weights(df_model):
    """
    根據實際提貨率創建星期權重
    """
    print("📊 分析各星期提貨率...")
    
    # 計算各星期的實際提貨率
    weekday_stats = df_model.groupby('pay_weekday').agg({
        'next_day_online': ['count', 'sum']
    }).reset_index()
    
    weekday_stats.columns = ['weekday', 'total_orders', 'actual_pickups']
    weekday_stats['actual_pickup_rate'] = weekday_stats['actual_pickups'] / weekday_stats['total_orders']
    
    # 星期映射
    weekday_names = {0: '週一', 1: '週二', 2: '週三', 3: '週四', 4: '週五', 5: '週六', 6: '週日'}
    weekday_stats['weekday_name'] = weekday_stats['weekday'].map(weekday_names)
    
    print("各星期提貨率分析:")
    for _, row in weekday_stats.iterrows():
        print(f"  {row['weekday_name']}: {row['actual_pickup_rate']:.4f} ({row['actual_pickups']}/{row['total_orders']})")
    
    # 創建星期權重
    # 基於實際提貨率，提貨率低的星期給予較低權重
    avg_rate = weekday_stats['actual_pickup_rate'].mean()
    weekday_weights = {}
    
    for _, row in weekday_stats.iterrows():
        weekday = row['weekday']
        actual_rate = row['actual_pickup_rate']
        
        # 權重計算：實際提貨率越高，權重越高
        if actual_rate == 0:
            weight = 0.1  # 星期六特殊處理
        else:
            # 標準化權重：1.0 - 3.0
            normalized_weight = 1.0 + 2.0 * (actual_rate / avg_rate)
            weight = max(0.5, min(3.0, normalized_weight))
        
        weekday_weights[weekday] = weight
    
    print("\n星期權重分配:")
    for weekday, weight in weekday_weights.items():
        print(f"  {weekday_names[weekday]}: {weight:.2f}")
    
    return weekday_weights, weekday_stats

def run_weekday_optimized_experiment(df_model, weekday_weights):
    """
    運行星期權重優化實驗
    """
    print("\n🚀 開始星期權重優化實驗...")
    
    # 數據清理
    df_clean = df_model.copy()
    
    # 處理NaN值
    numeric_cols = ['box_count', 'total_price', 'insurance_value', 'declared_value', 
                   'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday']
    
    for col in numeric_cols:
        if col in df_clean.columns:
            median_val = df_clean[col].median()
            df_clean[col] = df_clean[col].fillna(median_val)
    
    categorical_cols = ['shipper_state_or_province', 'package_type', 'shipper_name']
    for col in categorical_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].fillna('unknown')
    
    df_clean['客人'] = df_clean['客人'].fillna('unknown_customer')
    df_clean = df_clean.dropna(subset=['next_day_online'])
    
    # 客戶權重計算
    customer_counts = df_clean['客人'].value_counts()
    max_orders = customer_counts.max()
    min_orders = customer_counts.min()
    
    customer_weights = {}
    for customer, count in customer_counts.items():
        if min_orders == max_orders:
            weight = 1.0
        else:
            normalized_ratio = (count - min_orders) / (max_orders - min_orders)
            weight = 1.0 + normalized_ratio * 4.0
        weight = max(weight, 0.1)
        customer_weights[customer] = weight
    
    # 創建綜合權重（客戶權重 × 星期權重）
    df_clean['customer_weight'] = df_clean['客人'].map(customer_weights).fillna(1.0)
    df_clean['weekday_weight'] = df_clean['pay_weekday'].map(weekday_weights).fillna(1.0)
    df_clean['combined_weight'] = df_clean['customer_weight'] * df_clean['weekday_weight']
    
    print(f"✅ 綜合權重計算完成")
    print(f"  客戶權重範圍: {df_clean['customer_weight'].min():.2f} - {df_clean['customer_weight'].max():.2f}")
    print(f"  星期權重範圍: {df_clean['weekday_weight'].min():.2f} - {df_clean['weekday_weight'].max():.2f}")
    print(f"  綜合權重範圍: {df_clean['combined_weight'].min():.2f} - {df_clean['combined_weight'].max():.2f}")
    
    # 特徵工程
    onehot_cols = ['shipper_state_or_province', 'package_type']
    target_enc_cols = ['客人', 'shipper_name', 'shipper_address1_clean']
    numeric_features = [
        'box_count', 'total_price', 'insurance_value', 'declared_value',
        'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
    ]
    
    X = df_clean[onehot_cols + target_enc_cols + numeric_features]
    y = df_clean['next_day_online']
    sample_weights = df_clean['combined_weight']
    
    # 運行實驗
    experiments = [
        {
            'name': 'weekday_optimized',
            'description': '星期權重優化模型',
            'use_weights': True
        },
        {
            'name': 'customer_only_weights',
            'description': '僅客戶權重模型',
            'use_weights': False
        }
    ]
    
    results = []
    
    for exp in experiments:
        print(f"\n🔬 運行實驗: {exp['description']}")
        
        try:
            with mlflow.start_run(run_name=exp['name']):
                # 記錄實驗參數
                mlflow.log_param("experiment_name", exp['name'])
                mlflow.log_param("description", exp['description'])
                mlflow.log_param("use_weekday_weights", exp['use_weights'])
                
                # 記錄權重信息
                if exp['use_weights']:
                    mlflow.log_param("min_combined_weight", sample_weights.min())
                    mlflow.log_param("max_combined_weight", sample_weights.max())
                    mlflow.log_param("avg_combined_weight", sample_weights.mean())
                
                # 訓練模型
                model = XGBClassifier(
                    n_estimators=150, max_depth=7, learning_rate=0.05,
                    subsample=0.8, colsample_bytree=0.8, random_state=42
                )
                
                # 5折交叉驗證
                kf = KFold(n_splits=5, shuffle=True, random_state=42)
                cv_scores = {'accuracy': [], 'precision': [], 'recall': [], 'f1': [], 'roc_auc': []}
                
                # 用於保存 OOF 預測
                oof_preds = np.zeros(len(X))
                oof_pred_proba = np.zeros(len(X))
                
                for fold, (train_idx, val_idx) in enumerate(kf.split(X), 1):
                    X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
                    y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
                    
                    # 根據實驗設置決定是否使用權重
                    if exp['use_weights']:
                        w_train = sample_weights.iloc[train_idx]
                    else:
                        w_train = df_clean['customer_weight'].iloc[train_idx]
                    
                    # Target Encoding
                    target_encoder = ce.TargetEncoder(cols=target_enc_cols, smoothing=5)
                    X_train_target = target_encoder.fit_transform(X_train[target_enc_cols], y_train)
                    X_val_target = target_encoder.transform(X_val[target_enc_cols])
                    
                    # One-Hot Encoding
                    X_train_onehot = pd.get_dummies(X_train[onehot_cols], drop_first=True)
                    X_val_onehot = pd.get_dummies(X_val[onehot_cols], drop_first=True)
                    X_val_onehot = X_val_onehot.reindex(columns=X_train_onehot.columns, fill_value=0)
                    
                    # Numeric features
                    X_train_numeric = X_train[numeric_features]
                    X_val_numeric = X_val[numeric_features]
                    
                    # 合併成最終資料
                    X_train_final = pd.concat([X_train_target, X_train_onehot, X_train_numeric], axis=1)
                    X_val_final = pd.concat([X_val_target, X_val_onehot, X_val_numeric], axis=1)
                    
                    # 訓練模型
                    model.fit(X_train_final, y_train, sample_weight=w_train)
                    
                    # 預測
                    y_pred = model.predict(X_val_final)
                    y_pred_proba = model.predict_proba(X_val_final)[:, 1]
                    
                    oof_preds[val_idx] = y_pred
                    oof_pred_proba[val_idx] = y_pred_proba
                    
                    # 計算指標
                    cv_scores['accuracy'].append(accuracy_score(y_val, y_pred))
                    cv_scores['precision'].append(precision_score(y_val, y_pred, zero_division=0))
                    cv_scores['recall'].append(recall_score(y_val, y_pred, zero_division=0))
                    cv_scores['f1'].append(f1_score(y_val, y_pred, zero_division=0))
                    cv_scores['roc_auc'].append(roc_auc_score(y_val, y_pred_proba))
                    
                    print(f"  Fold {fold}: Accuracy={cv_scores['accuracy'][-1]:.4f}, F1={cv_scores['f1'][-1]:.4f}")
                
                # 記錄指標
                for metric, scores in cv_scores.items():
                    mean_score = np.mean(scores)
                    std_score = np.std(scores)
                    mlflow.log_metric(f"cv_{metric}_mean", mean_score)
                    mlflow.log_metric(f"cv_{metric}_std", std_score)
                
                # 記錄模型
                try:
                    mlflow.xgboost.log_model(model, "model")
                except Exception as e:
                    print(f"⚠️ 模型記錄失敗: {e}")
                
                # 保存結果
                result = {
                    'run_name': exp['name'],
                    'description': exp['description'],
                    'use_weekday_weights': exp['use_weights'],
                    'overall_accuracy': np.mean(cv_scores['accuracy']),
                    'overall_precision': np.mean(cv_scores['precision']),
                    'overall_recall': np.mean(cv_scores['recall']),
                    'overall_f1_score': np.mean(cv_scores['f1']),
                    'overall_roc_auc': np.mean(cv_scores['roc_auc'])
                }
                results.append(result)
                
                # 保存預測結果
                df_clean[f'y_pred_{exp["name"]}'] = oof_preds
                df_clean[f'y_pred_proba_{exp["name"]}'] = oof_pred_proba
                
                print(f"✅ {exp['description']} 完成")
                
        except Exception as e:
            print(f"❌ 實驗 {exp['name']} 失敗: {e}")
            continue
    
    return results, df_clean, weekday_stats

def analyze_weekday_performance(df_model_with_predictions, weekday_stats):
    """
    分析各星期的預測性能
    """
    print("\n📊 分析各星期預測性能...")
    
    # 合併星期統計信息
    weekday_names = {0: '週一', 1: '週二', 2: '週三', 3: '週四', 4: '週五', 5: '週六', 6: '週日'}
    df_model_with_predictions['weekday_name'] = df_model_with_predictions['pay_weekday'].map(weekday_names)
    
    # 分析每個模型的星期性能
    pred_columns = [col for col in df_model_with_predictions.columns if col.startswith('y_pred_')]
    
    for pred_col in pred_columns:
        model_name = pred_col.replace('y_pred_', '')
        print(f"\n🔍 {model_name} 模型各星期性能:")
        
        weekday_performance = df_model_with_predictions.groupby('weekday_name').agg({
            'next_day_online': ['count', 'sum'],
            pred_col: 'sum'
        }).reset_index()
        
        weekday_performance.columns = ['weekday', 'total_orders', 'actual_pickups', 'predicted_pickups']
        weekday_performance['actual_rate'] = weekday_performance['actual_pickups'] / weekday_performance['total_orders']
        weekday_performance['predicted_rate'] = weekday_performance['predicted_pickups'] / weekday_performance['total_orders']
        weekday_performance['bias'] = weekday_performance['predicted_rate'] - weekday_performance['actual_rate']
        
        print(weekday_performance[['weekday', 'actual_rate', 'predicted_rate', 'bias']].to_string(index=False))

def main():
    """
    主函數
    """
    print("🎯 星期權重優化實驗")
    print("="*50)
    
    # 設置MLflow
    mlruns_dir = "c:/awesung/work/mlruns"
    if not os.path.exists(mlruns_dir):
        os.makedirs(mlruns_dir)
    mlflow.set_tracking_uri(f"file:///{mlruns_dir}")
    mlflow.set_experiment("weekday_optimization")
    
    # 加載數據
    df_model = load_and_prepare_data()
    
    # 創建星期權重
    weekday_weights, weekday_stats = create_weekday_weights(df_model)
    
    # 運行優化實驗
    results, df_model_with_predictions, weekday_stats = run_weekday_optimized_experiment(df_model, weekday_weights)
    
    # 分析星期性能
    analyze_weekday_performance(df_model_with_predictions, weekday_stats)
    
    # 保存結果
    if results:
        results_df = pd.DataFrame(results)
        results_df.to_excel('預測提貨/星期權重優化結果.xlsx', index=False)
        df_model_with_predictions.to_excel('預測提貨/星期權重優化預測結果.xlsx', index=False)
        
        print(f"\n✅ 星期權重優化完成！")
        print(f"📊 結果比較:")
        print(results_df[['description', 'use_weekday_weights', 'overall_f1_score', 'overall_accuracy']])
    
    return results, df_model_with_predictions, weekday_stats

if __name__ == "__main__":
    main() 