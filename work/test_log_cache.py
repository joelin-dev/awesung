#!/usr/bin/env python3
"""
測試日誌檢查快取機制
驗證是否可以通過查看 Airflow 日誌來判斷上次執行時間
"""
import os
import glob
import re
from datetime import datetime, timedelta

def test_log_cache_mechanism():
    """測試日誌檢查快取機制"""
    print("🔍 測試日誌檢查快取機制")
    print("=" * 50)
    
    # 模擬 Airflow 日誌目錄結構
    dag_id = "delivery_prediction_working"
    log_pattern = f"/opt/airflow/logs/dag_id={dag_id}/run_id=*/task_id=extract_data/attempt=*/log"
    
    print(f"📁 查找日誌文件模式: {log_pattern}")
    
    try:
        # 查找日誌文件
        log_files = glob.glob(log_pattern)
        print(f"📋 找到 {len(log_files)} 個日誌文件")
        
        if log_files:
            # 按修改時間排序
            log_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
            latest_log = log_files[0]
            
            print(f"📄 最新日誌文件: {latest_log}")
            print(f"🕒 文件修改時間: {datetime.fromtimestamp(os.path.getmtime(latest_log))}")
            
            # 讀取日誌內容
            try:
                with open(latest_log, 'r', encoding='utf-8') as f:
                    log_content = f.read()
                
                print(f"📊 日誌文件大小: {len(log_content)} 字符")
                
                # 查找成功執行的模式
                success_patterns = [
                    r'✅ 成功提取 \d+ 筆資料',
                    r'✅ 成功載入本地資料 \d+ 筆',
                    r'📁 使用本地快取資料'
                ]
                
                print("\n🔍 查找成功執行記錄:")
                for pattern in success_patterns:
                    matches = re.findall(pattern, log_content)
                    if matches:
                        print(f"   ✅ 找到 {len(matches)} 個匹配: {pattern}")
                    else:
                        print(f"   ❌ 未找到匹配: {pattern}")
                
                # 從文件名提取時間
                run_id_match = re.search(r'run_id=([^/]+)', latest_log)
                if run_id_match:
                    run_id = run_id_match.group(1)
                    print(f"\n🆔 運行ID: {run_id}")
                    
                    # 提取時間部分
                    time_match = re.search(r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})', run_id)
                    if time_match:
                        execution_time = datetime.fromisoformat(time_match.group(1))
                        current_time = datetime.now()
                        time_diff = (current_time - execution_time).total_seconds()
                        
                        print(f"🕒 執行時間: {execution_time}")
                        print(f"🕒 當前時間: {current_time}")
                        print(f"⏰ 時間差: {time_diff / 60:.1f} 分鐘 ({time_diff / 3600:.1f} 小時)")
                        
                        # 檢查是否在2小時內
                        if time_diff < 7200:  # 2小時
                            print("✅ 在2小時快取時間內，可以使用本地快取")
                        else:
                            print("❌ 超過2小時快取時間，需要重新執行查詢")
                    else:
                        print("⚠️ 無法從運行ID中提取時間信息")
                else:
                    print("⚠️ 無法從日誌路徑中提取運行ID")
                    
            except Exception as e:
                print(f"❌ 讀取日誌文件失敗: {str(e)}")
        else:
            print("⚠️ 未找到任何日誌文件")
            
    except Exception as e:
        print(f"❌ 查找日誌文件失敗: {str(e)}")
    
    print("\n" + "=" * 50)
    print("🎯 測試完成")

def test_local_file_check():
    """測試本地文件檢查"""
    print("\n🔍 測試本地文件檢查")
    print("=" * 30)
    
    local_data_path = '/opt/airflow/reports/raw_data.csv'
    
    if os.path.exists(local_data_path):
        file_size = os.path.getsize(local_data_path)
        file_time = datetime.fromtimestamp(os.path.getmtime(local_data_path))
        current_time = datetime.now()
        time_diff = (current_time - file_time).total_seconds()
        
        print(f"✅ 本地文件存在: {local_data_path}")
        print(f"📊 文件大小: {file_size} 字節")
        print(f"🕒 文件修改時間: {file_time}")
        print(f"⏰ 距離現在: {time_diff / 60:.1f} 分鐘")
        
        if time_diff < 7200:  # 2小時
            print("✅ 文件在2小時內，可以使用")
        else:
            print("❌ 文件超過2小時，建議重新生成")
    else:
        print(f"❌ 本地文件不存在: {local_data_path}")

if __name__ == "__main__":
    test_log_cache_mechanism()
    test_local_file_check()
