#!/usr/bin/env python3
"""
簡化的星期權重測試腳本
"""

import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings('ignore')

def test_weekday_analysis():
    """
    測試星期分析
    """
    print("🎯 星期權重優化測試")
    print("="*50)
    
    try:
        # 讀取數據
        print("📊 加載數據...")
        df = pd.read_excel(r"預測提貨\全數據_0731.xlsx")
        print(f"✅ 數據讀取完成，形狀: {df.shape}")
        
        # 基本時間處理
        df['pay_time_local'] = pd.to_datetime(df['pay_time_local'])
        df['pay_weekday'] = df['pay_time_local'].dt.weekday
        
        # 分析各星期的提貨率
        print("\n📊 分析各星期提貨率...")
        weekday_stats = df.groupby('pay_weekday').agg({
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
        avg_rate = weekday_stats['actual_pickup_rate'].mean()
        weekday_weights = {}
        
        print(f"\n📊 平均提貨率: {avg_rate:.4f}")
        print("星期權重分配:")
        
        for _, row in weekday_stats.iterrows():
            weekday = row['weekday']
            actual_rate = row['actual_pickup_rate']
            
            # 權重計算
            if actual_rate == 0:
                weight = 0.1  # 星期六特殊處理
            else:
                normalized_weight = 1.0 + 2.0 * (actual_rate / avg_rate)
                weight = max(0.5, min(3.0, normalized_weight))
            
            weekday_weights[weekday] = weight
            print(f"  {row['weekday_name']}: {weight:.2f}")
        
        # 分析星期二和星期五的問題
        print(f"\n🎯 問題分析:")
        tuesday_rate = weekday_stats[weekday_stats['weekday'] == 1]['actual_pickup_rate'].iloc[0]
        friday_rate = weekday_stats[weekday_stats['weekday'] == 4]['actual_pickup_rate'].iloc[0]
        saturday_rate = weekday_stats[weekday_stats['weekday'] == 5]['actual_pickup_rate'].iloc[0]
        
        print(f"  星期二提貨率: {tuesday_rate:.4f}")
        print(f"  星期五提貨率: {friday_rate:.4f}")
        print(f"  星期六提貨率: {saturday_rate:.4f}")
        
        # 建議的權重調整
        print(f"\n💡 建議的權重調整:")
        print(f"  星期二權重: {weekday_weights[1]:.2f} (增加權重，因為預測過高)")
        print(f"  星期五權重: {weekday_weights[4]:.2f} (增加權重，因為預測過高)")
        print(f"  星期六權重: {weekday_weights[5]:.2f} (降低權重，因為預測正確)")
        
        # 保存結果
        weekday_stats.to_excel('預測提貨/星期分析結果.xlsx', index=False)
        print(f"\n✅ 星期分析完成！結果已保存到 '預測提貨/星期分析結果.xlsx'")
        
        return weekday_stats, weekday_weights
        
    except Exception as e:
        print(f"❌ 錯誤: {e}")
        return None, None

if __name__ == "__main__":
    test_weekday_analysis() 