# ========== 客戶歷史行為特徵工程 ==========

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

def create_customer_historical_features(df_model):
    """
    創建客戶歷史行為特徵
    """
    print("📊 開始創建客戶歷史行為特徵...")
    
    # 確保時間欄位正確
    if 'pay_time_local' not in df_model.columns:
        print("❌ 找不到 pay_time_local 欄位，請先處理時間數據")
        return df_model
    
    # 創建時間索引
    df_enhanced = df_model.copy()
    df_enhanced['pay_time_local'] = pd.to_datetime(df_enhanced['pay_time_local'])
    df_enhanced = df_enhanced.sort_values(['客人', 'pay_time_local'])
    
    print(f"📊 數據範圍: {df_enhanced['pay_time_local'].min()} 到 {df_enhanced['pay_time_local'].max()}")
    print(f"📊 客戶數量: {df_enhanced['客人'].nunique()}")
    
    # 1. 客戶過去30天提貨率
    print("\n🔧 計算客戶過去30天提貨率...")
    df_enhanced['customer_30d_pickup_rate'] = 0.0
    
    for customer in df_enhanced['客人'].unique():
        customer_data = df_enhanced[df_enhanced['客人'] == customer].copy()
        
        for idx, row in customer_data.iterrows():
            current_date = row['pay_time_local']
            past_30d_start = current_date - timedelta(days=30)
            
            # 獲取過去30天的數據
            past_30d_data = customer_data[
                (customer_data['pay_time_local'] >= past_30d_start) & 
                (customer_data['pay_time_local'] < current_date)
            ]
            
            if len(past_30d_data) > 0:
                pickup_rate = past_30d_data['next_day_online'].mean()
                df_enhanced.loc[idx, 'customer_30d_pickup_rate'] = pickup_rate
            else:
                # 如果沒有歷史數據，使用全局平均
                df_enhanced.loc[idx, 'customer_30d_pickup_rate'] = df_enhanced['next_day_online'].mean()
    
    # 2. 客戶過去7天提貨率
    print("🔧 計算客戶過去7天提貨率...")
    df_enhanced['customer_7d_pickup_rate'] = 0.0
    
    for customer in df_enhanced['客人'].unique():
        customer_data = df_enhanced[df_enhanced['客人'] == customer].copy()
        
        for idx, row in customer_data.iterrows():
            current_date = row['pay_time_local']
            past_7d_start = current_date - timedelta(days=7)
            
            # 獲取過去7天的數據
            past_7d_data = customer_data[
                (customer_data['pay_time_local'] >= past_7d_start) & 
                (customer_data['pay_time_local'] < current_date)
            ]
            
            if len(past_7d_data) > 0:
                pickup_rate = past_7d_data['next_day_online'].mean()
                df_enhanced.loc[idx, 'customer_7d_pickup_rate'] = pickup_rate
            else:
                # 如果沒有歷史數據，使用30天平均
                df_enhanced.loc[idx, 'customer_7d_pickup_rate'] = df_enhanced.loc[idx, 'customer_30d_pickup_rate']
    
    # 3. 客戶歷史訂單總數
    print("🔧 計算客戶歷史訂單總數...")
    df_enhanced['customer_total_orders'] = df_enhanced.groupby('客人').cumcount() + 1
    
    # 4. 客戶過去30天訂單數量
    print("🔧 計算客戶過去30天訂單數量...")
    df_enhanced['customer_30d_order_count'] = 0
    
    for customer in df_enhanced['客人'].unique():
        customer_data = df_enhanced[df_enhanced['客人'] == customer].copy()
        
        for idx, row in customer_data.iterrows():
            current_date = row['pay_time_local']
            past_30d_start = current_date - timedelta(days=30)
            
            # 獲取過去30天的訂單數量
            past_30d_count = len(customer_data[
                (customer_data['pay_time_local'] >= past_30d_start) & 
                (customer_data['pay_time_local'] < current_date)
            ])
            
            df_enhanced.loc[idx, 'customer_30d_order_count'] = past_30d_count
    
    # 5. 客戶平均訂單間隔（天）
    print("🔧 計算客戶平均訂單間隔...")
    df_enhanced['customer_avg_order_interval'] = 0.0
    
    for customer in df_enhanced['客人'].unique():
        customer_data = df_enhanced[df_enhanced['客人'] == customer].copy()
        
        if len(customer_data) > 1:
            # 計算訂單間隔
            customer_data = customer_data.sort_values('pay_time_local')
            intervals = customer_data['pay_time_local'].diff().dt.days.dropna()
            
            if len(intervals) > 0:
                avg_interval = intervals.mean()
                df_enhanced.loc[customer_data.index, 'customer_avg_order_interval'] = avg_interval
        else:
            # 單個訂單，使用全局平均
            global_avg_interval = df_enhanced.groupby('客人')['pay_time_local'].diff().dt.days.mean()
            df_enhanced.loc[customer_data.index, 'customer_avg_order_interval'] = global_avg_interval
    
    # 6. 客戶提貨率趨勢（30天 vs 7天）
    print("🔧 計算客戶提貨率趨勢...")
    df_enhanced['customer_pickup_trend'] = df_enhanced['customer_7d_pickup_rate'] - df_enhanced['customer_30d_pickup_rate']
    
    # 7. 客戶活躍度指標
    print("🔧 計算客戶活躍度指標...")
    df_enhanced['customer_activity_score'] = (
        df_enhanced['customer_30d_order_count'] * 0.4 + 
        df_enhanced['customer_30d_pickup_rate'] * 0.6
    )
    
    # 8. 客戶可靠性指標
    print("🔧 計算客戶可靠性指標...")
    df_enhanced['customer_reliability_score'] = (
        df_enhanced['customer_30d_pickup_rate'] * 0.7 + 
        (1 - df_enhanced['customer_pickup_trend'].abs()) * 0.3
    )
    
    # 特徵統計
    print("\n📊 新增特徵統計:")
    new_features = [
        'customer_30d_pickup_rate', 'customer_7d_pickup_rate', 
        'customer_total_orders', 'customer_30d_order_count',
        'customer_avg_order_interval', 'customer_pickup_trend',
        'customer_activity_score', 'customer_reliability_score'
    ]
    
    for feature in new_features:
        if feature in df_enhanced.columns:
            print(f"  {feature}:")
            print(f"    範圍: {df_enhanced[feature].min():.4f} - {df_enhanced[feature].max():.4f}")
            print(f"    平均: {df_enhanced[feature].mean():.4f}")
            print(f"    缺失值: {df_enhanced[feature].isnull().sum()}")
    
    # 處理缺失值
    print("\n🔧 處理缺失值...")
    for feature in new_features:
        if feature in df_enhanced.columns:
            if df_enhanced[feature].isnull().sum() > 0:
                # 用中位數填充
                median_val = df_enhanced[feature].median()
                df_enhanced[feature] = df_enhanced[feature].fillna(median_val)
                print(f"  {feature}: 用中位數 {median_val:.4f} 填充")
    
    print(f"\n✅ 客戶歷史行為特徵創建完成！")
    print(f"📊 新增特徵數量: {len(new_features)}")
    print(f"📊 最終數據形狀: {df_enhanced.shape}")
    
    return df_enhanced

def analyze_customer_features(df_enhanced):
    """
    分析客戶特徵的效果
    """
    print("\n📊 分析客戶特徵效果...")
    
    # 計算特徵與目標的相關性
    target = 'next_day_online'
    customer_features = [
        'customer_30d_pickup_rate', 'customer_7d_pickup_rate', 
        'customer_total_orders', 'customer_30d_order_count',
        'customer_avg_order_interval', 'customer_pickup_trend',
        'customer_activity_score', 'customer_reliability_score'
    ]
    
    correlations = {}
    for feature in customer_features:
        if feature in df_enhanced.columns:
            corr = df_enhanced[feature].corr(df_enhanced[target])
            correlations[feature] = corr
    
    print("特徵與目標變量相關性:")
    for feature, corr in sorted(correlations.items(), key=lambda x: abs(x[1]), reverse=True):
        print(f"  {feature}: {corr:.4f}")
    
    # 分析高價值客戶
    print("\n📊 高價值客戶分析:")
    high_value_customers = df_enhanced.groupby('客人').agg({
        'customer_30d_pickup_rate': 'mean',
        'customer_30d_order_count': 'mean',
        'customer_reliability_score': 'mean',
        'next_day_online': 'mean'
    }).sort_values('customer_reliability_score', ascending=False)
    
    print("前10個最可靠客戶:")
    print(high_value_customers.head(10))
    
    return correlations, high_value_customers

def update_experiment_with_customer_features(df_enhanced):
    """
    更新實驗配置以包含客戶歷史特徵
    """
    print("\n🔧 更新實驗配置...")
    
    # 更新數值特徵列表
    original_numeric_features = [
        'box_count', 'total_price', 'insurance_value', 'declared_value',
        'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
    ]
    
    new_customer_features = [
        'customer_30d_pickup_rate', 'customer_7d_pickup_rate', 
        'customer_total_orders', 'customer_30d_order_count',
        'customer_avg_order_interval', 'customer_pickup_trend',
        'customer_activity_score', 'customer_reliability_score'
    ]
    
    updated_numeric_features = original_numeric_features + new_customer_features
    
    print(f"📊 原始數值特徵: {len(original_numeric_features)} 個")
    print(f"📊 新增客戶特徵: {len(new_customer_features)} 個")
    print(f"📊 更新後總特徵: {len(updated_numeric_features)} 個")
    
    print("\n更新後的特徵列表:")
    for i, feature in enumerate(updated_numeric_features, 1):
        print(f"  {i:2d}. {feature}")
    
    return updated_numeric_features

# ========== 使用示例 ==========
if __name__ == "__main__":
    # 假設您已經有 df_model
    print("🎯 客戶歷史行為特徵工程")
    print("="*50)
    
    # 創建客戶歷史特徵
    df_enhanced = create_customer_historical_features(df_model)
    
    # 分析特徵效果
    correlations, high_value_customers = analyze_customer_features(df_enhanced)
    
    # 更新實驗配置
    updated_numeric_features = update_experiment_with_customer_features(df_enhanced)
    
    print(f"\n✅ 客戶歷史行為特徵工程完成！")
    print(f"📊 您可以在實驗中使用更新後的特徵列表") 