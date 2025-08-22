# ========== SQL自動化運行腳本 ==========

import sys
import os
from sql_automation import SQLAutomation

def main():
    """主運行函數"""
    print("🎯 SQL自動化系統")
    print("="*50)
    
    # 檢查配置文件
    config_file = 'sql_config.json'
    if not os.path.exists(config_file):
        print(f"❌ 找不到配置文件: {config_file}")
        print("📝 請複製 sql_config_template.json 並重命名為 sql_config.json")
        print("🔧 然後修改其中的數據庫連接信息")
        return
    
    # 初始化系統
    print("🔧 初始化SQL自動化系統...")
    sql_auto = SQLAutomation(config_file)
    
    # 顯示菜單
    while True:
        print("\n📋 請選擇操作:")
        print("1. 測試數據庫連接")
        print("2. 執行單次查詢")
        print("3. 查看數據質量報告")
        print("4. 啟動定時任務")
        print("5. 監控系統性能")
        print("6. 退出")
        
        choice = input("\n請輸入選項 (1-6): ").strip()
        
        if choice == '1':
            test_connection(sql_auto)
        elif choice == '2':
            run_single_query(sql_auto)
        elif choice == '3':
            view_data_quality(sql_auto)
        elif choice == '4':
            start_scheduler(sql_auto)
        elif choice == '5':
            monitor_performance(sql_auto)
        elif choice == '6':
            print("👋 再見！")
            break
        else:
            print("❌ 無效選項，請重新選擇")

def test_connection(sql_auto):
    """測試數據庫連接"""
    print("\n🔍 測試數據庫連接...")
    if sql_auto.create_connection():
        print("✅ 數據庫連接成功！")
        
        # 測試簡單查詢
        try:
            cursor = sql_auto.connection.cursor()
            cursor.execute("SELECT @@VERSION")
            version = cursor.fetchone()
            print(f"📊 數據庫版本: {version[0]}")
        except Exception as e:
            print(f"⚠️ 版本查詢失敗: {e}")
    else:
        print("❌ 數據庫連接失敗！")
        print("🔧 請檢查配置文件中的連接信息")

def run_single_query(sql_auto):
    """執行單次查詢"""
    print("\n📊 可用的查詢:")
    queries = list(sql_auto.config['queries'].keys())
    for i, query_name in enumerate(queries, 1):
        query_config = sql_auto.config['queries'][query_name]
        print(f"{i}. {query_config['name']} ({query_name})")
    
    try:
        choice = int(input("\n請選擇查詢 (輸入編號): ")) - 1
        if 0 <= choice < len(queries):
            query_name = queries[choice]
            query_config = sql_auto.config['queries'][query_name]
            
            print(f"\n🔍 執行查詢: {query_config['name']}")
            
            # 設置參數
            params = {}
            if 'start_date' in query_config['params']:
                start_date = input("請輸入開始日期 (YYYY-MM-DD): ").strip()
                if start_date:
                    params['start_date'] = start_date
            if 'end_date' in query_config['params']:
                end_date = input("請輸入結束日期 (YYYY-MM-DD): ").strip()
                if end_date:
                    params['end_date'] = end_date
            
            # 執行查詢
            df = sql_auto.execute_query(query_name, params)
            
            if df is not None and not df.empty:
                print(f"✅ 查詢成功，返回 {len(df)} 行數據")
                
                # 顯示前幾行
                print("\n📋 前5行數據:")
                print(df.head())
                
                # 詢問是否保存
                save_choice = input("\n是否保存數據？(y/n): ").strip().lower()
                if save_choice == 'y':
                    if sql_auto.save_data(df, query_name):
                        print("✅ 數據保存成功！")
                    else:
                        print("❌ 數據保存失敗！")
            else:
                print("⚠️ 查詢返回空數據或執行失敗")
        else:
            print("❌ 無效的查詢編號")
    except ValueError:
        print("❌ 請輸入有效的數字")
    except Exception as e:
        print(f"❌ 執行查詢時發生錯誤: {e}")

def view_data_quality(sql_auto):
    """查看數據質量報告"""
    print("\n📊 可用的查詢:")
    queries = list(sql_auto.config['queries'].keys())
    for i, query_name in enumerate(queries, 1):
        query_config = sql_auto.config['queries'][query_name]
        print(f"{i}. {query_config['name']} ({query_name})")
    
    try:
        choice = int(input("\n請選擇查詢生成質量報告 (輸入編號): ")) - 1
        if 0 <= choice < len(queries):
            query_name = queries[choice]
            
            print(f"\n🔍 執行查詢並生成質量報告...")
            
            # 執行查詢
            df = sql_auto.execute_query(query_name)
            
            if df is not None and not df.empty:
                # 生成質量報告
                quality_report = sql_auto.get_data_quality_report(df)
                
                print("\n📋 數據質量報告:")
                print(f"  總行數: {quality_report['total_rows']:,}")
                print(f"  總列數: {quality_report['total_columns']}")
                print(f"  重複行: {quality_report['duplicate_rows']:,}")
                print(f"  內存使用: {quality_report['memory_usage']:.2f} MB")
                
                print("\n📊 缺失值統計:")
                for col, missing_count in quality_report['missing_values'].items():
                    if missing_count > 0:
                        missing_pct = (missing_count / quality_report['total_rows']) * 100
                        print(f"  {col}: {missing_count:,} ({missing_pct:.2f}%)")
                
                print("\n📊 數據類型:")
                for col, dtype in quality_report['data_types'].items():
                    print(f"  {col}: {dtype}")
                
                if 'numeric_stats' in quality_report:
                    print("\n📊 數值統計:")
                    for col, stats in quality_report['numeric_stats'].items():
                        print(f"  {col}:")
                        print(f"    平均值: {stats['mean']:.2f}")
                        print(f"    標準差: {stats['std']:.2f}")
                        print(f"    最小值: {stats['min']:.2f}")
                        print(f"    最大值: {stats['max']:.2f}")
            else:
                print("⚠️ 查詢返回空數據或執行失敗")
        else:
            print("❌ 無效的查詢編號")
    except ValueError:
        print("❌ 請輸入有效的數字")
    except Exception as e:
        print(f"❌ 生成質量報告時發生錯誤: {e}")

def start_scheduler(sql_auto):
    """啟動定時任務"""
    print("\n🚀 啟動定時任務...")
    print("📅 已配置的定時任務:")
    
    for query_name, query_config in sql_auto.config['queries'].items():
        schedule_type = query_config['schedule']
        schedule_time = query_config['time']
        print(f"  {query_config['name']}: {schedule_type} at {schedule_time}")
    
    print("\n⚠️ 注意：定時任務將在後台運行")
    print("📝 日誌文件: sql_automation.log")
    print("🛑 按 Ctrl+C 停止")
    
    try:
        sql_auto.start_scheduler()
    except KeyboardInterrupt:
        print("\n⏹️ 定時任務已停止")

def monitor_performance(sql_auto):
    """監控系統性能"""
    print("\n📊 系統性能監控...")
    sql_auto.monitor_performance()
    
    # 檢查日誌文件
    log_file = sql_auto.config['monitoring']['log_file']
    if os.path.exists(log_file):
        print(f"\n📝 最近日誌記錄:")
        try:
            with open(log_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[-10:]:  # 顯示最後10行
                    print(f"  {line.strip()}")
        except Exception as e:
            print(f"⚠️ 讀取日誌文件失敗: {e}")
    else:
        print("📝 日誌文件不存在")

if __name__ == "__main__":
    main() 