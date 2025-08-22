#!/usr/bin/env python3
"""
星期六特殊處理腳本
將星期六的預測視為正確，專注優化其他星期的預測
"""

import pandas as pd
import numpy as np
import mlflow
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from xgboost import XGBClassifier
import category_encoders as ce

def create_saturday_adjusted_weights(df_model):
    """
    創建星期六調整權重
    """
    print("📊 分析星期六特殊情況...")
    
    # 分析各星期的提貨率
    weekday_stats = df_model.groupby('pay_weekday').agg({
        'next_day_online': ['count', 'sum']
    }).reset_index()
    
    weekday_stats.columns = ['weekday', 'total_orders', 'actual_pickups']
    weekday_stats['actual_pickup_rate'] = weekday_stats['actual_pickups'] / weekday_stats['total_orders']
    
    weekday_names = {0: '週一', 1: '週二', 2: '週三', 3: '週四', 4: '週五', 5: '週六', 6: '週日'}
    weekday_stats['weekday_name'] = weekday_stats['weekday'].map(weekday_names)
    
    print("各星期提貨率分析:")
    for _, row in weekday_stats.iterrows():
        print(f"  {row['weekday_name']}: {row['actual_pickup_rate']:.4f} ({row['actual_pickups']}/{row['total_orders']})")
    
    # 創建調整權重
    # 星期六給予特殊權重，其他星期根據偏差程度調整
    saturday_rate = weekday_stats[weekday_stats['weekday'] == 5]['actual_pickup_rate'].iloc[0]
    
    # 計算其他星期的平均提貨率（排除星期六）
    other_weekdays = weekday_stats[weekday_stats['weekday'] != 5]
    avg_other_rate = other_weekdays['actual_pickup_rate'].mean()
    
    print(f"\n📊 權重調整策略:")
    print(f"  星期六提貨率: {saturday_rate:.4f}")
    print(f"  其他星期平均提貨率: {avg_other_rate:.4f}")
    
    # 創建權重
    weekday_weights = {}
    
    for _, row in weekday_stats.iterrows():
        weekday = row['weekday']
        actual_rate = row['actual_pickup_rate']
        
        if weekday == 5:  # 星期六
            # 星期六給予較低權重，因為預測為0是正確的
            weight = 0.5
        else:
            # 其他星期根據與平均值的偏差調整權重
            rate_ratio = actual_rate / avg_other_rate
            if rate_ratio > 1.2:  # 提貨率較高的星期
                weight = 1.5
            elif rate_ratio < 0.8:  # 提貨率較低的星期
                weight = 1.2
            else:
                weight = 1.0
        
        weekday_weights[weekday] = weight
    
    print("\n星期權重分配:")
    for weekday, weight in weekday_weights.items():
        print(f"  {weekday_names[weekday]}: {weight:.2f}")
    
    return weekday_weights, weekday_stats

def create_custom_loss_function(df_model):
    """
    創建自定義損失函數，對星期六的預測給予特殊處理
    """
    print("\n🎯 創建自定義評估指標...")
    
    def saturday_adjusted_metrics(y_true, y_pred, sample_weight=None):
        """
        星期六調整的評估指標
        """
        # 創建星期六標識
        is_saturday = (df_model['pay_weekday'] == 5).values
        
        # 星期六的預測：如果實際為0，預測為0算正確
        saturday_correct = np.logical_or(
            np.logical_and(is_saturday, y_true == 0),  # 星期六實際為0
            np.logical_and(is_saturday, y_true == y_pred)  # 星期六預測正確
        )
        
        # 非星期六的預測：正常計算
        non_saturday_correct = np.logical_and(~is_saturday, y_true == y_pred)
        
        # 綜合正確預測
        all_correct = np.logical_or(saturday_correct, non_saturday_correct)
        
        # 計算調整後的準確率
        adjusted_accuracy = np.mean(all_correct)
        
        return {
            'adjusted_accuracy': adjusted_accuracy,
            'saturday_accuracy': np.mean(saturday_correct[is_saturday]) if np.any(is_saturday) else 1.0,
            'non_saturday_accuracy': np.mean(non_saturday_correct[~is_saturday]) if np.any(~is_saturday) else 1.0
        }
    
    return saturday_adjusted_metrics

def run_saturday_optimized_experiment(df_model):
    """
    運行星期六優化實驗
    """
    print("\n🚀 開始星期六優化實驗...")
    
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
    
    # 創建星期六調整權重
    weekday_weights, weekday_stats = create_saturday_adjusted_weights(df_clean)
    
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
    
    # 創建綜合權重
    df_clean['customer_weight'] = df_clean['客人'].map(customer_weights).fillna(1.0)
    df_clean['weekday_weight'] = df_clean['pay_weekday'].map(weekday_weights).fillna(1.0)
    df_clean['combined_weight'] = df_clean['customer_weight'] * df_clean['weekday_weight']
    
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
    
    # 創建自定義評估指標
    custom_metrics = create_custom_loss_function(df_clean)
    
    # 運行實驗
    experiments = [
        {
            'name': 'saturday_optimized',
            'description': '星期六優化模型',
            'use_weights': True
        },
        {
            'name': 'standard_model',
            'description': '標準模型',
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
                mlflow.log_param("saturday_optimized", exp['use_weights'])
                
                # 訓練模型
                model = XGBClassifier(
                    n_estimators=150, max_depth=7, learning_rate=0.05,
                    subsample=0.8, colsample_bytree=0.8, random_state=42
                )
                
                # 5折交叉驗證
                kf = KFold(n_splits=5, shuffle=True, random_state=42)
                cv_scores = {
                    'accuracy': [], 'precision': [], 'recall': [], 'f1': [], 'roc_auc': [],
                    'adjusted_accuracy': [], 'saturday_accuracy': [], 'non_saturday_accuracy': []
                }
                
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
                        w_train = None
                    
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
                    if w_train is not None:
                        model.fit(X_train_final, y_train, sample_weight=w_train)
                    else:
                        model.fit(X_train_final, y_train)
                    
                    # 預測
                    y_pred = model.predict(X_val_final)
                    y_pred_proba = model.predict_proba(X_val_final)[:, 1]
                    
                    oof_preds[val_idx] = y_pred
                    oof_pred_proba[val_idx] = y_pred_proba
                    
                    # 標準指標
                    cv_scores['accuracy'].append(accuracy_score(y_val, y_pred))
                    cv_scores['precision'].append(precision_score(y_val, y_pred, zero_division=0))
                    cv_scores['recall'].append(recall_score(y_val, y_pred, zero_division=0))
                    cv_scores['f1'].append(f1_score(y_val, y_pred, zero_division=0))
                    cv_scores['roc_auc'].append(roc_auc_score(y_val, y_pred_proba))
                    
                    # 自定義指標
                    fold_df = df_clean.iloc[val_idx].copy()
                    fold_df['y_pred'] = y_pred
                    fold_df['y_true'] = y_val
                    
                    custom_metrics_result = custom_metrics(y_val, y_pred)
                    cv_scores['adjusted_accuracy'].append(custom_metrics_result['adjusted_accuracy'])
                    cv_scores['saturday_accuracy'].append(custom_metrics_result['saturday_accuracy'])
                    cv_scores['non_saturday_accuracy'].append(custom_metrics_result['non_saturday_accuracy'])
                    
                    print(f"  Fold {fold}: Adjusted_Acc={custom_metrics_result['adjusted_accuracy']:.4f}, "
                          f"Saturday_Acc={custom_metrics_result['saturday_accuracy']:.4f}, "
                          f"NonSat_Acc={custom_metrics_result['non_saturday_accuracy']:.4f}")
                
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
                    'saturday_optimized': exp['use_weights'],
                    'overall_accuracy': np.mean(cv_scores['accuracy']),
                    'overall_f1_score': np.mean(cv_scores['f1']),
                    'overall_roc_auc': np.mean(cv_scores['roc_auc']),
                    'adjusted_accuracy': np.mean(cv_scores['adjusted_accuracy']),
                    'saturday_accuracy': np.mean(cv_scores['saturday_accuracy']),
                    'non_saturday_accuracy': np.mean(cv_scores['non_saturday_accuracy'])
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

def analyze_saturday_performance(df_model_with_predictions):
    """
    分析星期六特殊處理的效果
    """
    print("\n📊 分析星期六特殊處理效果...")
    
    # 分析各星期的預測性能
    weekday_names = {0: '週一', 1: '週二', 2: '週三', 3: '週四', 4: '週五', 5: '週六', 6: '週日'}
    df_model_with_predictions['weekday_name'] = df_model_with_predictions['pay_weekday'].map(weekday_names)
    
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
        
        # 標記星期六的特殊情況
        weekday_performance['is_saturday'] = weekday_performance['weekday'] == '週六'
        weekday_performance['bias_comment'] = weekday_performance.apply(
            lambda row: "✅ 正確預測" if row['is_saturday'] and row['actual_rate'] < 0.01 else 
                       f"偏差: {row['bias']:.3f}", axis=1
        )
        
        print(weekday_performance[['weekday', 'actual_rate', 'predicted_rate', 'bias_comment']].to_string(index=False))

def main():
    """
    主函數
    """
    print("🎯 星期六特殊處理優化實驗")
    print("="*50)
    
    # 假設您已經有 df_model 數據
    print("請確保 df_model 數據已準備好")
    
    # 運行星期六優化實驗
    results, df_model_with_predictions, weekday_stats = run_saturday_optimized_experiment(df_model)
    
    # 分析星期六性能
    analyze_saturday_performance(df_model_with_predictions)
    
    # 保存結果
    if results:
        results_df = pd.DataFrame(results)
        results_df.to_excel('預測提貨/星期六優化結果.xlsx', index=False)
        df_model_with_predictions.to_excel('預測提貨/星期六優化預測結果.xlsx', index=False)
        
        print(f"\n✅ 星期六優化完成！")
        print(f"📊 結果比較:")
        print(results_df[['description', 'saturday_optimized', 'adjusted_accuracy', 'saturday_accuracy', 'non_saturday_accuracy']])
    
    return results, df_model_with_predictions, weekday_stats

if __name__ == "__main__":
    main() 