import pandas as pd
import numpy as np
import mlflow
import mlflow.xgboost
from sklearn.model_selection import KFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import OneHotEncoder
import category_encoders as ce
from xgboost import XGBClassifier
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import warnings
import re
warnings.filterwarnings('ignore')

class PickupPredictionExperiment:
    def __init__(self, experiment_name="pickup_prediction_optimization"):
        """
        初始化實驗追蹤系統
        """
        self.experiment_name = experiment_name
        mlflow.set_experiment(experiment_name)
        
    def log_metrics(self, y_true, y_pred, y_pred_proba=None, prefix=""):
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
    
    def log_customer_specific_metrics(self, df_model, y_pred, important_customers):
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
    
    def run_baseline_experiment(self, df_model, run_name="baseline_model"):
        """
        運行基準模型實驗
        """
        with mlflow.start_run(run_name=run_name):
            print(f"🚀 開始實驗: {run_name}")
            
            # 記錄實驗參數
            mlflow.log_param("model_type", "XGBoost")
            mlflow.log_param("feature_engineering", "baseline")
            mlflow.log_param("customer_weighting", "none")
            mlflow.log_param("customer_order_features", "none")
            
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
            oof_preds, oof_proba = self._run_cross_validation(
                df_model, categorical_features, numeric_features
            )
            
            # 記錄指標
            self.log_metrics(df_model['next_day_online'], oof_preds, oof_proba, "overall_")
            
            # 記錄重要客戶指標
            important_customers = ['COSTWAY', '艾威克斯', 'BG棒谷']
            self.log_customer_specific_metrics(df_model, oof_preds, important_customers)
            
            # 記錄特徵數量
            mlflow.log_param("total_features", len(categorical_features) + len(numeric_features))
            
            print(f"✅ 實驗完成: {run_name}")
            
    def run_customer_weighting_experiment(self, df_model, customer_weights, run_name="customer_weighting"):
        """
        運行客戶權重實驗
        """
        with mlflow.start_run(run_name=run_name):
            print(f"🚀 開始實驗: {run_name}")
            
            # 記錄實驗參數
            mlflow.log_param("model_type", "XGBoost")
            mlflow.log_param("feature_engineering", "baseline")
            mlflow.log_param("customer_weighting", "enabled")
            mlflow.log_param("customer_order_features", "none")
            
            # 記錄權重配置
            for customer, weight in customer_weights.items():
                # 中文客戶名稱英文轉譯
                translation_map = {
                    '艾威克斯': 'Aiwikesi',
                    'BG棒谷': 'BG_Banggu',
                    '棒谷': 'Banggu'
                }
                
                if customer in translation_map:
                    translated_name = translation_map[customer]
                else:
                    # 對於非中文名稱，使用原來的清理方法
                    cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', customer)
                    cleaned = re.sub(r'_+', '_', cleaned)
                    cleaned = cleaned.strip('_')
                    if not cleaned:
                        cleaned = 'unknown_customer'
                    translated_name = cleaned
                
                mlflow.log_param(f"weight_{translated_name}", weight)
                # 同時記錄原始客戶名稱到標籤中
                mlflow.set_tag(f"customer_{translated_name}", customer)
            
            # 基準特徵
            categorical_features = [
                'shipper_address1_clean', 'shipper_state_or_province', '客人',
                'package_type', 'shipper_name'
            ]
            
            numeric_features = [
                'box_count', 'total_price', 'insurance_value', 'declared_value',
                'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
            ]
            
            # 添加樣本權重
            df_model['sample_weight'] = df_model['客人'].map(customer_weights).fillna(1.0)
            
            # 運行交叉驗證（帶權重）
            oof_preds, oof_proba = self._run_cross_validation_with_weights(
                df_model, categorical_features, numeric_features
            )
            
            # 記錄指標
            self.log_metrics(df_model['next_day_online'], oof_preds, oof_proba, "overall_")
            
            # 記錄重要客戶指標
            important_customers = list(customer_weights.keys())
            self.log_customer_specific_metrics(df_model, oof_preds, important_customers)
            
            print(f"✅ 實驗完成: {run_name}")
    
    def run_customer_order_features_experiment(self, df_model, run_name="customer_order_features"):
        """
        運行客戶訂單量特徵實驗
        """
        with mlflow.start_run(run_name=run_name):
            print(f"🚀 開始實驗: {run_name}")
            
            # 記錄實驗參數
            mlflow.log_param("model_type", "XGBoost")
            mlflow.log_param("feature_engineering", "enhanced")
            mlflow.log_param("customer_weighting", "none")
            mlflow.log_param("customer_order_features", "enabled")
            
            # 計算客戶訂單量特徵
            df_model_enhanced = self._add_customer_order_features(df_model)
            
            # 增強特徵
            categorical_features = [
                'shipper_address1_clean', 'shipper_state_or_province', '客人',
                'package_type', 'shipper_name', 'customer_tier'
            ]
            
            numeric_features = [
                'box_count', 'total_price', 'insurance_value', 'declared_value',
                'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday',
                'customer_total_orders', 'customer_daily_orders', 'customer_weekly_orders'
            ]
            
            # 運行交叉驗證
            oof_preds, oof_proba = self._run_cross_validation(
                df_model_enhanced, categorical_features, numeric_features
            )
            
            # 記錄指標
            self.log_metrics(df_model_enhanced['next_day_online'], oof_preds, oof_proba, "overall_")
            
            # 記錄重要客戶指標
            important_customers = ['COSTWAY', '艾威克斯', 'BG棒谷']
            self.log_customer_specific_metrics(df_model_enhanced, oof_preds, important_customers)
            
            # 記錄特徵數量
            mlflow.log_param("total_features", len(categorical_features) + len(numeric_features))
            
            print(f"✅ 實驗完成: {run_name}")
    
    def run_combined_experiment(self, df_model, customer_weights, run_name="combined_optimization"):
        """
        運行組合優化實驗（權重 + 特徵）
        """
        with mlflow.start_run(run_name=run_name):
            print(f"🚀 開始實驗: {run_name}")
            
            # 記錄實驗參數
            mlflow.log_param("model_type", "XGBoost")
            mlflow.log_param("feature_engineering", "enhanced")
            mlflow.log_param("customer_weighting", "enabled")
            mlflow.log_param("customer_order_features", "enabled")
            
            # 記錄權重配置
            for customer, weight in customer_weights.items():
                # 中文客戶名稱英文轉譯
                translation_map = {
                    '艾威克斯': 'Aiwikesi',
                    'BG棒谷': 'BG_Banggu',
                    '棒谷': 'Banggu'
                }
                
                if customer in translation_map:
                    translated_name = translation_map[customer]
                else:
                    # 對於非中文名稱，使用原來的清理方法
                    cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', customer)
                    cleaned = re.sub(r'_+', '_', cleaned)
                    cleaned = cleaned.strip('_')
                    if not cleaned:
                        cleaned = 'unknown_customer'
                    translated_name = cleaned
                
                mlflow.log_param(f"weight_{translated_name}", weight)
                # 同時記錄原始客戶名稱到標籤中
                mlflow.set_tag(f"customer_{translated_name}", customer)
            
            # 計算客戶訂單量特徵
            df_model_enhanced = self._add_customer_order_features(df_model)
            
            # 添加樣本權重
            df_model_enhanced['sample_weight'] = df_model_enhanced['客人'].map(customer_weights).fillna(1.0)
            
            # 增強特徵
            categorical_features = [
                'shipper_address1_clean', 'shipper_state_or_province', '客人',
                'package_type', 'shipper_name', 'customer_tier'
            ]
            
            numeric_features = [
                'box_count', 'total_price', 'insurance_value', 'declared_value',
                'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday',
                'customer_total_orders', 'customer_daily_orders', 'customer_weekly_orders'
            ]
            
            # 運行交叉驗證（帶權重）
            oof_preds, oof_proba = self._run_cross_validation_with_weights(
                df_model_enhanced, categorical_features, numeric_features
            )
            
            # 記錄指標
            self.log_metrics(df_model_enhanced['next_day_online'], oof_preds, oof_proba, "overall_")
            
            # 記錄重要客戶指標
            important_customers = list(customer_weights.keys())
            self.log_customer_specific_metrics(df_model_enhanced, oof_preds, important_customers)
            
            # 記錄特徵數量
            mlflow.log_param("total_features", len(categorical_features) + len(numeric_features))
            
            print(f"✅ 實驗完成: {run_name}")
    
    def _add_customer_order_features(self, df_model):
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
        df_enhanced['customer_weekly_orders'] = df_enhanced.groupby(['客人', 'week'])['trk'].transform('count')
        
        # 合併特徵
        df_enhanced = df_enhanced.merge(customer_order_counts, on='客人', how='left')
        
        return df_enhanced
    
    def _run_cross_validation(self, df_model, categorical_features, numeric_features):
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
    
    def _run_cross_validation_with_weights(self, df_model, categorical_features, numeric_features):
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
    
    def compare_experiments(self):
        """
        比較所有實驗結果
        """
        # 獲取實驗結果
        experiment = mlflow.get_experiment_by_name(self.experiment_name)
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
    # 初始化實驗追蹤
    experiment_tracker = PickupPredictionExperiment()
    
    # 假設您已經有 df_model 資料
    # df_model = pd.read_excel("your_data.xlsx")
    
    # 定義客戶權重
    customer_weights = {
        'COSTWAY': 3.0,
        '艾威克斯': 2.5,
        'BG棒谷': 2.0,
        'XINCHENG FUTURE (HK)CO..LIMITED': 1.8,
        'Linkw': 1.5
    }
    
    # 運行所有實驗
    print("🔬 開始 ML 實驗追蹤...")
    
    # 1. 基準模型
    experiment_tracker.run_baseline_experiment(df_model, "baseline_model")
    
    # 2. 客戶權重優化
    experiment_tracker.run_customer_weighting_experiment(df_model, customer_weights, "customer_weighting")
    
    # 3. 客戶訂單量特徵
    experiment_tracker.run_customer_order_features_experiment(df_model, "customer_order_features")
    
    # 4. 組合優化
    experiment_tracker.run_combined_experiment(df_model, customer_weights, "combined_optimization")
    
    # 比較實驗結果
    comparison_results = experiment_tracker.compare_experiments()
    
    print("🎉 所有實驗完成！請查看 MLflow UI 和比較結果檔案。") 