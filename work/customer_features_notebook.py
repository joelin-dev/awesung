# ========== 客戶歷史行為特徵（Notebook版本） ==========

# 在您的notebook中，在現有實驗之前添加這個cell

print("🎯 添加客戶歷史行為特徵")
print("="*50)

# 確保時間欄位正確
if 'pay_time_local' not in df_model.columns:
    print("❌ 找不到 pay_time_local 欄位，請先處理時間數據")
else:
    # 創建時間索引
    df_model['pay_time_local'] = pd.to_datetime(df_model['pay_time_local'])
    df_model = df_model.sort_values(['客人', 'pay_time_local'])
    
    print(f"📊 數據範圍: {df_model['pay_time_local'].min()} 到 {df_model['pay_time_local'].max()}")
    print(f"📊 客戶數量: {df_model['客人'].nunique()}")
    
    # 1. 客戶過去30天提貨率
    print("\n🔧 計算客戶過去30天提貨率...")
    df_model['customer_30d_pickup_rate'] = 0.0
    
    for customer in df_model['客人'].unique():
        customer_data = df_model[df_model['客人'] == customer].copy()
        
        for idx, row in customer_data.iterrows():
            current_date = row['pay_time_local']
            past_30d_start = current_date - pd.Timedelta(days=30)
            
            # 獲取過去30天的數據
            past_30d_data = customer_data[
                (customer_data['pay_time_local'] >= past_30d_start) & 
                (customer_data['pay_time_local'] < current_date)
            ]
            
            if len(past_30d_data) > 0:
                pickup_rate = past_30d_data['next_day_online'].mean()
                df_model.loc[idx, 'customer_30d_pickup_rate'] = pickup_rate
            else:
                # 如果沒有歷史數據，使用全局平均
                df_model.loc[idx, 'customer_30d_pickup_rate'] = df_model['next_day_online'].mean()
    
    # 2. 客戶過去7天提貨率
    print("🔧 計算客戶過去7天提貨率...")
    df_model['customer_7d_pickup_rate'] = 0.0
    
    for customer in df_model['客人'].unique():
        customer_data = df_model[df_model['客人'] == customer].copy()
        
        for idx, row in customer_data.iterrows():
            current_date = row['pay_time_local']
            past_7d_start = current_date - pd.Timedelta(days=7)
            
            # 獲取過去7天的數據
            past_7d_data = customer_data[
                (customer_data['pay_time_local'] >= past_7d_start) & 
                (customer_data['pay_time_local'] < current_date)
            ]
            
            if len(past_7d_data) > 0:
                pickup_rate = past_7d_data['next_day_online'].mean()
                df_model.loc[idx, 'customer_7d_pickup_rate'] = pickup_rate
            else:
                # 如果沒有歷史數據，使用30天平均
                df_model.loc[idx, 'customer_7d_pickup_rate'] = df_model.loc[idx, 'customer_30d_pickup_rate']
    
    # 3. 客戶歷史訂單總數
    print("🔧 計算客戶歷史訂單總數...")
    df_model['customer_total_orders'] = df_model.groupby('客人').cumcount() + 1
    
    # 4. 客戶過去30天訂單數量
    print("🔧 計算客戶過去30天訂單數量...")
    df_model['customer_30d_order_count'] = 0
    
    for customer in df_model['客人'].unique():
        customer_data = df_model[df_model['客人'] == customer].copy()
        
        for idx, row in customer_data.iterrows():
            current_date = row['pay_time_local']
            past_30d_start = current_date - pd.Timedelta(days=30)
            
            # 獲取過去30天的訂單數量
            past_30d_count = len(customer_data[
                (customer_data['pay_time_local'] >= past_30d_start) & 
                (customer_data['pay_time_local'] < current_date)
            ])
            
            df_model.loc[idx, 'customer_30d_order_count'] = past_30d_count
    
    # 5. 客戶平均訂單間隔（天）
    print("🔧 計算客戶平均訂單間隔...")
    df_model['customer_avg_order_interval'] = 0.0
    
    for customer in df_model['客人'].unique():
        customer_data = df_model[df_model['客人'] == customer].copy()
        
        if len(customer_data) > 1:
            # 計算訂單間隔
            customer_data = customer_data.sort_values('pay_time_local')
            intervals = customer_data['pay_time_local'].diff().dt.days.dropna()
            
            if len(intervals) > 0:
                avg_interval = intervals.mean()
                df_model.loc[customer_data.index, 'customer_avg_order_interval'] = avg_interval
        else:
            # 單個訂單，使用全局平均
            global_avg_interval = df_model.groupby('客人')['pay_time_local'].diff().dt.days.mean()
            df_model.loc[customer_data.index, 'customer_avg_order_interval'] = global_avg_interval
    
    # 6. 客戶提貨率趨勢（30天 vs 7天）
    print("🔧 計算客戶提貨率趨勢...")
    df_model['customer_pickup_trend'] = df_model['customer_7d_pickup_rate'] - df_model['customer_30d_pickup_rate']
    
    # 7. 客戶活躍度指標
    print("🔧 計算客戶活躍度指標...")
    df_model['customer_activity_score'] = (
        df_model['customer_30d_order_count'] * 0.4 + 
        df_model['customer_30d_pickup_rate'] * 0.6
    )
    
    # 8. 客戶可靠性指標
    print("🔧 計算客戶可靠性指標...")
    df_model['customer_reliability_score'] = (
        df_model['customer_30d_pickup_rate'] * 0.7 + 
        (1 - df_model['customer_pickup_trend'].abs()) * 0.3
    )
    
    # 處理缺失值
    print("\n🔧 處理缺失值...")
    customer_features = [
        'customer_30d_pickup_rate', 'customer_7d_pickup_rate', 
        'customer_total_orders', 'customer_30d_order_count',
        'customer_avg_order_interval', 'customer_pickup_trend',
        'customer_activity_score', 'customer_reliability_score'
    ]
    
    for feature in customer_features:
        if df_model[feature].isnull().sum() > 0:
            median_val = df_model[feature].median()
            df_model[feature] = df_model[feature].fillna(median_val)
            print(f"  {feature}: 用中位數 {median_val:.4f} 填充")
    
    # 特徵統計
    print("\n📊 新增特徵統計:")
    for feature in customer_features:
        print(f"  {feature}:")
        print(f"    範圍: {df_model[feature].min():.4f} - {df_model[feature].max():.4f}")
        print(f"    平均: {df_model[feature].mean():.4f}")
    
    # 分析特徵與目標的相關性
    print("\n📊 特徵與目標變量相關性:")
    correlations = {}
    for feature in customer_features:
        corr = df_model[feature].corr(df_model['next_day_online'])
        correlations[feature] = corr
    
    for feature, corr in sorted(correlations.items(), key=lambda x: abs(x[1]), reverse=True):
        print(f"  {feature}: {corr:.4f}")
    
    # 更新數值特徵列表
    print("\n🔧 更新特徵列表...")
    original_numeric_features = [
        'box_count', 'total_price', 'insurance_value', 'declared_value',
        'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
    ]
    
    updated_numeric_features = original_numeric_features + customer_features
    
    print(f"📊 原始數值特徵: {len(original_numeric_features)} 個")
    print(f"📊 新增客戶特徵: {len(customer_features)} 個")
    print(f"📊 更新後總特徵: {len(updated_numeric_features)} 個")
    
    print(f"\n✅ 客戶歷史行為特徵創建完成！")
    print(f"📊 新增特徵數量: {len(customer_features)}")
    print(f"📊 最終數據形狀: {df_model.shape}")
    
    # 在您的實驗中，將 numeric_features 更新為：
    # numeric_features = updated_numeric_features

# ========== 在您的實驗中使用更新後的特徵 ==========

# 在您的 run_weekday_adjusted_experiments 函數中，將：
# numeric_features = [
#     'box_count', 'total_price', 'insurance_value', 'declared_value',
#     'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
# ]

# 更新為：
# numeric_features = [
#     'box_count', 'total_price', 'insurance_value', 'declared_value',
#     'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday',
#     'customer_30d_pickup_rate', 'customer_7d_pickup_rate', 
#     'customer_total_orders', 'customer_30d_order_count',
#     'customer_avg_order_interval', 'customer_pickup_trend',
#     'customer_activity_score', 'customer_reliability_score'
# ] 