#!/usr/bin/env python3
"""
測試快取機制腳本

這個腳本用來測試數據提取的快取機制是否正常工作
"""

import os
import time
from datetime import datetime, timedelta
import pandas as pd

def test_cache_mechanism():
    """測試快取機制"""
    
    # 模擬路徑
    local_data_path = '/opt/airflow/reports/raw_data.csv'
    
    # 確保目錄存在
    os.makedirs('/opt/airflow/reports', exist_ok=True)
    
    # 創建測試數據
    test_data = pd.DataFrame({
        'id': range(100),
        'name': [f'Test_{i}' for i in range(100)],
        'value': range(100)
    })
    
    # 保存測試數據
    test_data.to_csv(local_data_path, index=False)
    print(f"✅ 創建測試數據: {local_data_path}")
    
    # 測試1: 檢查文件是否存在
    print(f"\n🔍 測試1: 文件存在檢查")
    print(f"   文件存在: {os.path.exists(local_data_path)}")
    
    # 測試2: 時間比較
    print(f"\n🔍 測試2: 時間比較")
    current_time = datetime.now()
    
    # 模擬不同時間間隔
    test_times = [
        current_time - timedelta(minutes=10),  # 10分鐘前
        current_time - timedelta(minutes=35),  # 35分鐘前
        current_time - timedelta(hours=2),     # 2小時前
    ]
    
    for i, test_time in enumerate(test_times, 1):
        time_diff = (current_time - test_time).total_seconds()
        minutes_diff = time_diff / 60
        should_cache = time_diff < 1800  # 30分鐘 = 1800秒
        
        print(f"   測試{i}: {minutes_diff:.1f}分鐘前")
        print(f"     時間差: {time_diff:.0f}秒")
        print(f"     應該快取: {should_cache}")
        print(f"     結果: {'✅ 使用快取' if should_cache else '❌ 重新查詢'}")
    
    # 測試3: 讀取數據
    print(f"\n🔍 測試3: 數據讀取")
    try:
        df = pd.read_csv(local_data_path)
        print(f"   ✅ 成功讀取數據: {len(df)} 筆記錄")
        print(f"   📊 欄位: {list(df.columns)}")
    except Exception as e:
        print(f"   ❌ 讀取失敗: {e}")
    
    # 測試4: 時間格式處理
    print(f"\n🔍 測試4: 時間格式處理")
    test_time_strings = [
        "2025-08-12T21:07:16.666102+00:00",
        "2025-08-12T21:07:16.666102Z",
        "2025-08-12T21:07:16",
        "invalid_time"
    ]
    
    for time_str in test_time_strings:
        try:
            if time_str.endswith('Z'):
                parsed_time = datetime.fromisoformat(time_str.replace('Z', '+00:00'))
            else:
                parsed_time = datetime.fromisoformat(time_str)
            print(f"   ✅ 解析成功: {time_str} -> {parsed_time}")
        except Exception as e:
            print(f"   ❌ 解析失敗: {time_str} -> {e}")
    
    print(f"\n🎯 快取機制測試完成！")

if __name__ == "__main__":
    test_cache_mechanism()


