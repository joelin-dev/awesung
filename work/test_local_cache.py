#!/usr/bin/env python3
"""
本地快取測試腳本
檢查實際的文件路徑和快取狀態
"""
import os
import glob
import re
from datetime import datetime, timedelta

def test_local_file_paths():
    """測試本地文件路徑"""
    print("🔍 測試本地文件路徑")
    print("=" * 50)
    
    # 檢查多個可能的路徑
    possible_paths = [
        'reports/raw_data.csv',  # 相對路徑
        './reports/raw_data.csv',  # 當前目錄
        '/opt/airflow/reports/raw_data.csv',  # Airflow 容器路徑
    ]
    
    for path in possible_paths:
        if os.path.exists(path):
            file_size = os.path.getsize(path)
            file_time = datetime.fromtimestamp(os.path.getmtime(path))
            current_time = datetime.now()
            time_diff = (current_time - file_time).total_seconds()
            
            print(f"✅ 找到文件: {path}")
            print(f"   📊 文件大小: {file_size:,} 字節 ({file_size/1024/1024:.1f} MB)")
            print(f"   🕒 文件修改時間: {file_time}")
            print(f"   ⏰ 距離現在: {time_diff / 60:.1f} 分鐘 ({time_diff / 3600:.1f} 小時)")
            
            if time_diff < 7200:  # 2小時
                print(f"   ✅ 文件在2小時內，可以使用快取")
            else:
                print(f"   ❌ 文件超過2小時，建議重新生成")
            print()
        else:
            print(f"❌ 文件不存在: {path}")
    
    # 檢查 reports 目錄內容
    print("📁 reports 目錄內容:")
    if os.path.exists('reports'):
        files = os.listdir('reports')
        for file in files:
            file_path = os.path.join('reports', file)
            if os.path.isfile(file_path):
                file_size = os.path.getsize(file_path)
                file_time = datetime.fromtimestamp(os.path.getmtime(file_path))
                print(f"   📄 {file} ({file_size:,} 字節, {file_time})")
    else:
        print("   ❌ reports 目錄不存在")

def test_airflow_logs():
    """測試 Airflow 日誌文件"""
    print("\n🔍 測試 Airflow 日誌文件")
    print("=" * 50)
    
    # 檢查可能的日誌目錄
    possible_log_dirs = [
        'logs',
        'airflow/logs',
        '/opt/airflow/logs',
    ]
    
    dag_id = "delivery_prediction_working"
    
    for log_dir in possible_log_dirs:
        if os.path.exists(log_dir):
            print(f"✅ 找到日誌目錄: {log_dir}")
            
            # 查找 DAG 相關的日誌
            dag_log_pattern = os.path.join(log_dir, f"dag_id={dag_id}")
            if os.path.exists(dag_log_pattern):
                print(f"   📁 找到 DAG 日誌目錄: {dag_log_pattern}")
                
                # 查找 extract_data 任務的日誌
                task_log_pattern = os.path.join(dag_log_pattern, "run_id=*", "task_id=extract_data", "attempt=*", "log")
                log_files = glob.glob(task_log_pattern)
                
                if log_files:
                    print(f"   📋 找到 {len(log_files)} 個任務日誌文件")
                    
                    # 按修改時間排序
                    log_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
                    latest_log = log_files[0]
                    
                    print(f"   📄 最新日誌文件: {latest_log}")
                    print(f"   🕒 文件修改時間: {datetime.fromtimestamp(os.path.getmtime(latest_log))}")
                    
                    # 嘗試讀取日誌內容
                    try:
                        with open(latest_log, 'r', encoding='utf-8') as f:
                            log_content = f.read()
                        
                        print(f"   📊 日誌文件大小: {len(log_content)} 字符")
                        
                        # 查找快取相關的關鍵詞
                        cache_keywords = [
                            '使用本地快取資料',
                            '成功載入本地資料',
                            '成功提取',
                            '快取檢查'
                        ]
                        
                        print("   🔍 快取相關日誌:")
                        for keyword in cache_keywords:
                            if keyword in log_content:
                                print(f"      ✅ 找到: {keyword}")
                            else:
                                print(f"      ❌ 未找到: {keyword}")
                        
                        # 從文件名提取時間
                        run_id_match = re.search(r'run_id=([^/]+)', latest_log)
                        if run_id_match:
                            run_id = run_id_match.group(1)
                            print(f"   🆔 運行ID: {run_id}")
                            
                            # 提取時間部分
                            time_match = re.search(r'(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2})', run_id)
                            if time_match:
                                execution_time = datetime.fromisoformat(time_match.group(1))
                                current_time = datetime.now()
                                time_diff = (current_time - execution_time).total_seconds()
                                
                                print(f"   🕒 執行時間: {execution_time}")
                                print(f"   ⏰ 時間差: {time_diff / 60:.1f} 分鐘")
                                
                                if time_diff < 7200:  # 2小時
                                    print("   ✅ 在2小時快取時間內")
                                else:
                                    print("   ❌ 超過2小時快取時間")
                        
                    except Exception as e:
                        print(f"   ⚠️ 讀取日誌文件失敗: {str(e)}")
                else:
                    print("   ⚠️ 未找到任務日誌文件")
            else:
                print(f"   ⚠️ 未找到 DAG 日誌目錄")
        else:
            print(f"❌ 日誌目錄不存在: {log_dir}")

def test_cache_mechanism():
    """測試快取機制邏輯"""
    print("\n🔍 測試快取機制邏輯")
    print("=" * 50)
    
    # 檢查本地文件
    local_file = 'reports/raw_data.csv'
    has_local_file = os.path.exists(local_file)
    
    if has_local_file:
        file_time = datetime.fromtimestamp(os.path.getmtime(local_file))
        current_time = datetime.now()
        time_diff = (current_time - file_time).total_seconds()
        within_cache_time = time_diff < 7200  # 2小時
        
        print(f"📁 本地文件狀態:")
        print(f"   ✅ 文件存在: {local_file}")
        print(f"   🕒 文件時間: {file_time}")
        print(f"   ⏰ 時間差: {time_diff / 60:.1f} 分鐘")
        print(f"   {'✅' if within_cache_time else '❌'} 在快取時間內: {within_cache_time}")
    else:
        print(f"❌ 本地文件不存在: {local_file}")
        within_cache_time = False
    
    # 模擬快取決策
    print(f"\n🎯 快取決策:")
    if has_local_file and within_cache_time:
        print("   ✅ 使用本地快取資料")
        print("   📋 原因: 文件存在且在2小時內")
    else:
        print("   🔄 重新執行數據庫查詢")
        if not has_local_file:
            print("   📋 原因: 本地文件不存在")
        elif not within_cache_time:
            print("   📋 原因: 文件超過2小時")

if __name__ == "__main__":
    test_local_file_paths()
    test_airflow_logs()
    test_cache_mechanism()
    
    print("\n" + "=" * 50)
    print("🎯 測試完成")
