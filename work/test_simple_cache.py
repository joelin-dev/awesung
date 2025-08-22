#!/usr/bin/env python3
"""
簡化快取機制測試腳本
測試基於文件修改時間的快取邏輯
"""
import os
from datetime import datetime, timedelta

def test_simple_cache_mechanism():
    """測試簡化的快取機制"""
    print("🔍 測試簡化快取機制")
    print("=" * 50)
    
    # 檢查本地文件
    local_data_path = 'reports/raw_data.csv'
    
    if os.path.exists(local_data_path):
        file_size = os.path.getsize(local_data_path)
        file_mtime = os.path.getmtime(local_data_path)
        file_time = datetime.fromtimestamp(file_mtime)
        current_time = datetime.now()
        time_diff = (current_time - file_time).total_seconds()
        
        print(f"✅ 本地文件存在: {local_data_path}")
        print(f"📊 文件大小: {file_size:,} 字節 ({file_size/1024/1024:.1f} MB)")
        print(f"🕒 文件修改時間: {file_time}")
        print(f"🕒 當前時間: {current_time}")
        print(f"⏰ 時間差: {time_diff / 60:.1f} 分鐘 ({time_diff / 3600:.1f} 小時)")
        
        # 檢查是否在2小時內
        if time_diff < 7200:  # 2小時
            print("✅ 文件在2小時快取時間內，可以使用快取")
            cache_decision = "使用本地快取資料"
        else:
            print("❌ 文件超過2小時快取時間，需要重新執行查詢")
            cache_decision = "重新執行數據庫查詢"
        
        print(f"\n🎯 快取決策: {cache_decision}")
        
        # 模擬 Airflow 的邏輯
        print(f"\n📋 模擬 Airflow 邏輯:")
        print(f"   - 文件存在: {os.path.exists(local_data_path)}")
        print(f"   - 有執行時間: {file_time is not None}")
        print(f"   - 在快取時間內: {time_diff < 7200}")
        
        if os.path.exists(local_data_path) and file_time and time_diff < 7200:
            print("   ✅ 條件滿足，使用快取")
        else:
            print("   ❌ 條件不滿足，重新查詢")
            
    else:
        print(f"❌ 本地文件不存在: {local_data_path}")
        print("🎯 快取決策: 重新執行數據庫查詢")

def test_multiple_scenarios():
    """測試多種場景"""
    print("\n🔍 測試多種場景")
    print("=" * 50)
    
    scenarios = [
        {
            "name": "文件剛更新 (30分鐘前)",
            "file_exists": True,
            "time_diff_minutes": 30,
            "expected": "使用快取"
        },
        {
            "name": "文件較舊 (1小時前)",
            "file_exists": True,
            "time_diff_minutes": 60,
            "expected": "使用快取"
        },
        {
            "name": "文件較舊 (3小時前)",
            "file_exists": True,
            "time_diff_minutes": 180,
            "expected": "重新查詢"
        },
        {
            "name": "文件不存在",
            "file_exists": False,
            "time_diff_minutes": 0,
            "expected": "重新查詢"
        }
    ]
    
    for scenario in scenarios:
        print(f"\n📋 場景: {scenario['name']}")
        
        if scenario['file_exists']:
            time_diff_seconds = scenario['time_diff_minutes'] * 60
            if time_diff_seconds < 7200:  # 2小時
                result = "使用快取"
            else:
                result = "重新查詢"
        else:
            result = "重新查詢"
        
        print(f"   預期結果: {scenario['expected']}")
        print(f"   實際結果: {result}")
        print(f"   {'✅' if result == scenario['expected'] else '❌'} 測試{'通過' if result == scenario['expected'] else '失敗'}")

def test_file_time_accuracy():
    """測試文件時間的準確性"""
    print("\n🔍 測試文件時間準確性")
    print("=" * 50)
    
    local_data_path = 'reports/raw_data.csv'
    
    if os.path.exists(local_data_path):
        # 獲取文件統計信息
        stat_info = os.stat(local_data_path)
        
        print(f"📄 文件: {local_data_path}")
        print(f"   📊 大小: {stat_info.st_size:,} 字節")
        print(f"   🕒 修改時間 (timestamp): {stat_info.st_mtime}")
        print(f"   🕒 修改時間 (datetime): {datetime.fromtimestamp(stat_info.st_mtime)}")
        print(f"   🕒 訪問時間: {datetime.fromtimestamp(stat_info.st_atime)}")
        print(f"   🕒 創建時間: {datetime.fromtimestamp(stat_info.st_ctime)}")
        
        # 檢查時間一致性
        current_time = datetime.now()
        file_time = datetime.fromtimestamp(stat_info.st_mtime)
        time_diff = (current_time - file_time).total_seconds()
        
        print(f"\n⏰ 時間分析:")
        print(f"   🕒 當前時間: {current_time}")
        print(f"   🕒 文件時間: {file_time}")
        print(f"   ⏰ 時間差: {time_diff / 60:.1f} 分鐘")
        print(f"   📋 是否在2小時內: {time_diff < 7200}")
        
        # 模擬快取檢查邏輯
        print(f"\n🔍 快取檢查邏輯:")
        print(f"   - 文件存在: {os.path.exists(local_data_path)}")
        print(f"   - 文件時間: {file_time}")
        print(f"   - 時間差 < 7200秒: {time_diff < 7200}")
        
        if os.path.exists(local_data_path) and file_time and time_diff < 7200:
            print("   ✅ 使用本地快取資料")
        else:
            print("   🔄 重新執行數據庫查詢")
    else:
        print(f"❌ 文件不存在: {local_data_path}")

if __name__ == "__main__":
    test_simple_cache_mechanism()
    test_multiple_scenarios()
    test_file_time_accuracy()
    
    print("\n" + "=" * 50)
    print("🎯 測試完成")


