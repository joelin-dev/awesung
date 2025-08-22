# ========== 星期權重調整實驗（Notebook版本） ==========

import pandas as pd
import numpy as np
import mlflow
import mlflow.xgboost
import mlflow.sklearn
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
import category_encoders as ce
import warnings
warnings.filterwarnings('ignore')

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
    
    # 創建星期權重 - 針對星期二和星期五的過高預測進行調整
    avg_rate = weekday_stats['actual_pickup_rate'].mean()
    weekday_weights = {}
    
    for _, row in weekday_stats.iterrows():
        weekday = row['weekday']
        actual_rate = row['actual_pickup_rate']
        
        if weekday == 5:  # 星期六
            weight = 0.1  # 給予很低權重，因為預測為0是正確的
        elif weekday == 1:  # 星期二
            weight = 1.8  # 增加權重，讓模型更重視星期二的正確預測
        elif weekday == 4:  # 星期五
            weight = 2.0  # 增加更多權重，讓模型更重視星期五的正確預測
        else:
            # 其他星期正常權重
            if actual_rate == 0:
                weight = 0.5
            else:
                normalized_weight = 1.0 + 1.5 * (actual_rate / avg_rate)
                weight = max(0.5, min(2.5, normalized_weight))
        
        weekday_weights[weekday] = weight
    
    print("\n星期權重分配:")
    for weekday, weight in weekday_weights.items():
        print(f"  {weekday_names[weekday]}: {weight:.2f}")
    
    return weekday_weights, weekday_stats

def run_weekday_adjusted_experiments(df_model):
    """
    星期權重調整實驗（模仿您現有的實驗結構）
    """
    print("🚀 開始星期權重調整實驗...")
    
    # 1. 數據清理（模仿您的流程）
    print("🧹 開始數據清理...")
    df_clean = df_model.copy()
    
    print(f"📊 清理前數據形狀: {df_clean.shape}")
    print("📊 清理前 NaN 值統計:")
    print(df_clean.isnull().sum())
    
    # 處理關鍵欄位的 NaN 值
    print("\n🔧 處理關鍵欄位 NaN 值...")
    
    # 數值欄位用中位數填充
    numeric_cols = ['box_count', 'total_price', 'insurance_value', 'declared_value', 
                   'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday']
    
    for col in numeric_cols:
        if col in df_clean.columns:
            median_val = df_clean[col].median()
            df_clean[col] = df_clean[col].fillna(median_val)
            print(f"  {col}: 使用中位數 {median_val:.2f} 填充")
    
    # 分類欄位用 'unknown' 填充
    categorical_cols = ['shipper_state_or_province', 'package_type', 'shipper_name']
    for col in categorical_cols:
        if col in df_clean.columns:
            df_clean[col] = df_clean[col].fillna('unknown')
            print(f"  {col}: 使用 'unknown' 填充")
    
    # 處理客人欄位
    df_clean['客人'] = df_clean['客人'].fillna('unknown_customer')
    
    # 移除目標變量的缺失值
    df_clean = df_clean.dropna(subset=['next_day_online'])
    
    print(f"✅ 清理後數據形狀: {df_clean.shape}")
    
    # 2. 客戶權重計算（模仿您的權重系統）
    print("\n📊 計算客戶權重...")
    customer_counts = df_clean['客人'].value_counts()
    max_orders = customer_counts.max()
    min_orders = customer_counts.min()
    
    print(f"📊 訂單統計: 最小={min_orders}, 最大={max_orders}")
    
    # 權重計算：確保所有權重都是正數
    customer_weights = {}
    for customer, count in customer_counts.items():
        if min_orders == max_orders:
            weight = 1.0
        else:
            normalized_ratio = (count - min_orders) / (max_orders - min_orders)
            weight = 1.0 + normalized_ratio * 4.0
        
        weight = max(weight, 0.1)  # 最小權重為 0.1
        customer_weights[customer] = weight
    
    # 檢查權重分佈
    print(f"\n📊 客戶權重檢查:")
    print(f"  最小權重: {min(customer_weights.values()):.4f}")
    print(f"  最大權重: {max(customer_weights.values()):.4f}")
    print(f"  平均權重: {np.mean(list(customer_weights.values())):.4f}")
    
    # 3. 星期權重計算
    print("\n📅 計算星期權重...")
    weekday_weights, weekday_stats = create_weekday_weights(df_clean)
    
    # 4. 創建綜合權重（客戶權重 × 星期權重）
    df_model_weighted = df_clean.copy()
    df_model_weighted['customer_weight'] = df_model_weighted['客人'].map(customer_weights).fillna(1.0)
    df_model_weighted['weekday_weight'] = df_model_weighted['pay_weekday'].map(weekday_weights).fillna(1.0)
    df_model_weighted['combined_weight'] = df_model_weighted['customer_weight'] * df_model_weighted['weekday_weight']
    
    print(f"✅ 綜合權重計算完成")
    print(f"  客戶權重範圍: {df_model_weighted['customer_weight'].min():.2f} - {df_model_weighted['customer_weight'].max():.2f}")
    print(f"  星期權重範圍: {df_model_weighted['weekday_weight'].min():.2f} - {df_model_weighted['weekday_weight'].max():.2f}")
    print(f"  綜合權重範圍: {df_model_weighted['combined_weight'].min():.2f} - {df_model_weighted['combined_weight'].max():.2f}")
    
    # 5. 特徵工程（模仿您的特徵工程）
    print("\n🔧 特徵工程...")
    
    # 要進行 OneHotEncoding 的類別變數（類別數少）
    onehot_cols = ['shipper_state_or_province', 'package_type']
    
    # 要進行 TargetEncoding 的類別變數（類別數多）
    target_enc_cols = ['客人', 'shipper_name', 'shipper_address1_clean']
    
    # 數值變數
    numeric_features = [
        'box_count', 'total_price', 'insurance_value', 'declared_value',
        'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
    ]
    
    # 準備特徵和目標
    X = df_model_weighted[onehot_cols + target_enc_cols + numeric_features]
    y = df_model_weighted['next_day_online']
    sample_weights = df_model_weighted['combined_weight']
    
    print(f"✅ 特徵工程完成，特徵數量: {len(onehot_cols + target_enc_cols + numeric_features)}")
    print(f"📊 數據形狀: X={X.shape}, y={y.shape}")
    print(f"📊 目標變量分佈: {y.value_counts()}")
    print(f"📊 正樣本比例: {y.mean():.3f}")
    
    # 6. 模型配置（模仿您的實驗結構）
    experiments = [
        {
            'name': 'XGBoost_Weekday_Adjusted',
            'model': XGBClassifier(
                n_estimators=100, max_depth=6, learning_rate=0.1,
                subsample=0.8, colsample_bytree=0.8, random_state=42
            ),
            'description': 'XGBoost (星期權重調整版)',
            'use_weights': True,
            'mlflow_logger': mlflow.xgboost.log_model
        },
        {
            'name': 'XGBoost_Customer_Only',
            'model': XGBClassifier(
                n_estimators=100, max_depth=6, learning_rate=0.1,
                subsample=0.8, colsample_bytree=0.8, random_state=42
            ),
            'description': 'XGBoost (僅客戶權重)',
            'use_weights': False,
            'mlflow_logger': mlflow.xgboost.log_model
        },
        {
            'name': 'GradientBoosting_Weekday_Adjusted',
            'model': GradientBoostingClassifier(
                n_estimators=100, max_depth=6, learning_rate=0.1,
                subsample=0.8, random_state=42
            ),
            'description': 'GradientBoosting (星期權重調整版)',
            'use_weights': True,
            'mlflow_logger': mlflow.sklearn.log_model
        }
    ]
    
    # 7. 運行實驗（模仿您的MLflow實驗結構）
    results = []
    best_model = None
    best_score = 0
    best_exp_name = None
    
    for exp in experiments:
        print(f"\n🔬 運行實驗: {exp['description']}")
        
        try:
            with mlflow.start_run(run_name=exp['name']):
                # 記錄實驗參數（模仿您的記錄方式）
                mlflow.log_param("experiment_name", exp['name'])
                mlflow.log_param("description", exp['description'])
                mlflow.log_param("use_weekday_weights", exp['use_weights'])
                mlflow.log_param("model_type", type(exp['model']).__name__)
                
                # 記錄客戶信息
                mlflow.log_param("total_customers", len(customer_weights))
                mlflow.log_param("total_orders", len(df_model_weighted))
                mlflow.log_param("positive_ratio", y.mean())
                
                # 記錄權重信息
                if exp['use_weights']:
                    mlflow.log_param("min_combined_weight", sample_weights.min())
                    mlflow.log_param("max_combined_weight", sample_weights.max())
                    mlflow.log_param("avg_combined_weight", sample_weights.mean())
                else:
                    mlflow.log_param("min_customer_weight", df_model_weighted['customer_weight'].min())
                    mlflow.log_param("max_customer_weight", df_model_weighted['customer_weight'].max())
                    mlflow.log_param("avg_customer_weight", df_model_weighted['customer_weight'].mean())
                
                # 記錄特徵信息
                mlflow.log_param("feature_count", len(onehot_cols + target_enc_cols + numeric_features))
                mlflow.log_param("numeric_features", len(numeric_features))
                mlflow.log_param("categorical_features", len(onehot_cols + target_enc_cols))
                
                # 記錄模型參數
                if hasattr(exp['model'], 'n_estimators'):
                    mlflow.log_param("n_estimators", exp['model'].n_estimators)
                if hasattr(exp['model'], 'max_depth'):
                    mlflow.log_param("max_depth", exp['model'].max_depth)
                if hasattr(exp['model'], 'learning_rate'):
                    mlflow.log_param("learning_rate", exp['model'].learning_rate)
                
                # 訓練模型
                model = exp['model']
                
                # 5折交叉驗證（模仿您的驗證流程）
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
                        print(f"  Fold {fold} 綜合權重檢查: 最小={w_train.min():.4f}, 最大={w_train.max():.4f}")
                    else:
                        w_train = df_model_weighted['customer_weight'].iloc[train_idx]
                        print(f"  Fold {fold} 客戶權重檢查: 最小={w_train.min():.4f}, 最大={w_train.max():.4f}")
                    
                    if w_train.min() <= 0:
                        print(f"❌ Fold {fold} 發現非正權重，跳過此實驗")
                        continue
                    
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
                    
                    # 訓練模型（有無權重的區別）
                    model.fit(X_train_final, y_train, sample_weight=w_train)
                    
                    # 保存 OOF 預測
                    y_pred = model.predict(X_val_final)
                    y_pred_proba = model.predict_proba(X_val_final)[:, 1]
                    
                    oof_preds[val_idx] = y_pred
                    oof_pred_proba[val_idx] = y_pred_proba
                    
                    cv_scores['accuracy'].append(accuracy_score(y_val, y_pred))
                    cv_scores['precision'].append(precision_score(y_val, y_pred, zero_division=0))
                    cv_scores['recall'].append(recall_score(y_val, y_pred, zero_division=0))
                    cv_scores['f1'].append(f1_score(y_val, y_pred, zero_division=0))
                    cv_scores['roc_auc'].append(roc_auc_score(y_val, y_pred_proba))
                    
                    print(f"  Fold {fold}: Accuracy={cv_scores['accuracy'][-1]:.4f}, F1={cv_scores['f1'][-1]:.4f}")
                
                # 檢查是否有足夠的折數
                if len(cv_scores['accuracy']) < 3:
                    print(f"❌ 實驗 {exp['name']} 折數不足，跳過")
                    continue
                
                # 記錄平均指標（模仿您的記錄方式）
                for metric, scores in cv_scores.items():
                    mean_score = np.mean(scores)
                    std_score = np.std(scores)
                    mlflow.log_metric(f"cv_{metric}_mean", mean_score)
                    mlflow.log_metric(f"cv_{metric}_std", std_score)
                    mlflow.log_metric(f"cv_{metric}_min", min(scores))
                    mlflow.log_metric(f"cv_{metric}_max", max(scores))
                
                # 記錄模型（模仿您的記錄方式）
                try:
                    exp['mlflow_logger'](model, "model")
                except Exception as e:
                    print(f"⚠️ 模型記錄失敗: {e}")
                
                # 保存結果
                result = {
                    'run_name': exp['name'],
                    'description': exp['description'],
                    'model_class': type(exp['model']).__name__,
                    'use_weekday_weights': exp['use_weights'],
                    'overall_accuracy': np.mean(cv_scores['accuracy']),
                    'overall_precision': np.mean(cv_scores['precision']),
                    'overall_recall': np.mean(cv_scores['recall']),
                    'overall_f1_score': np.mean(cv_scores['f1']),
                    'overall_roc_auc': np.mean(cv_scores['roc_auc'])
                }
                results.append(result)
                
                # 保存最佳模型的預測結果
                current_score = np.mean(cv_scores['f1'])
                if current_score > best_score:
                    best_score = current_score
                    best_model = model
                    best_exp_name = exp['name']
                    # 將預測結果保存到 df_model
                    df_model[f'y_pred_{exp["name"]}'] = oof_preds
                    df_model[f'y_pred_proba_{exp["name"]}'] = oof_pred_proba
                    print(f"🏆 新的最佳模型: {exp['description']} (F1: {current_score:.4f})")
                
                print(f"✅ {exp['description']} 完成")
                
        except Exception as e:
            print(f"❌ 實驗 {exp['name']} 失敗: {e}")
            continue
    
    # 8. 創建結果 DataFrame（模仿您的結果展示）
    if results:
        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('overall_f1_score', ascending=False)
        
        print(f"\n🎯 星期權重調整實驗完成！")
        print(f"📊 結果比較:")
        print(results_df[['description', 'model_class', 'use_weekday_weights', 
                         'overall_accuracy', 'overall_f1_score', 'overall_roc_auc']])
        
        # 顯示預測結果已保存
        print(f"\n💾 預測結果已保存到 df_model:")
        pred_columns = [col for col in df_model.columns if col.startswith('y_pred_')]
        for col in pred_columns:
            print(f"  - {col}: {df_model[col].sum()} 個正樣本預測")
        
        print(f"\n🥇 最佳模型: {best_exp_name} (F1: {best_score:.4f})")
        print(f"📊 最佳模型預測結果: df_model['y_pred_{best_exp_name}']")
        
    else:
        results_df = pd.DataFrame()
        print("❌ 沒有成功的實驗")
    
    return results_df, customer_weights, weekday_weights, df_model, weekday_stats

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
        
        # 標記星期六的特殊情況
        weekday_performance['is_saturday'] = weekday_performance['weekday'] == '週六'
        weekday_performance['bias_comment'] = weekday_performance.apply(
            lambda row: "✅ 正確預測" if row['is_saturday'] and row['actual_rate'] < 0.01 else 
                       f"偏差: {row['bias']:.3f}", axis=1
        )
        
        print(weekday_performance[['weekday', 'actual_rate', 'predicted_rate', 'bias_comment']].to_string(index=False))

# ========== 執行實驗 ==========
print("🎯 執行星期權重調整實驗...")
results_df, customer_weights, weekday_weights, df_model_with_predictions, weekday_stats = run_weekday_adjusted_experiments(df_model)

# ========== 結果分析 ==========
if len(results_df) > 0:
    print(f"\n📈 詳細指標比較:")
    detailed_metrics = results_df[['description', 'use_weekday_weights', 'overall_precision', 'overall_recall', 
                                  'overall_f1_score', 'overall_roc_auc']]
    print(detailed_metrics.to_string(index=False))
    
    # 分析星期性能
    analyze_weekday_performance(df_model_with_predictions, weekday_stats)
    
    # 保存結果
    results_df.to_excel('預測提貨/星期權重調整_MLflow結果.xlsx', index=False)
    df_model_with_predictions.to_excel('預測提貨/星期權重調整_預測結果.xlsx', index=False)
    
    print(f"\n✅ 星期權重調整實驗完成！結果已保存到 Excel 檔案")
    print(f"📊 您可以在 MLflow UI 中查看詳細的實驗記錄")
    
    # 顯示權重總結
    print(f"\n📊 權重調整總結:")
    weekday_names = {0: '週一', 1: '週二', 2: '週三', 3: '週四', 4: '週五', 5: '週六', 6: '週日'}
    for weekday, weight in weekday_weights.items():
        print(f"  {weekday_names[weekday]}: {weight:.2f}") 