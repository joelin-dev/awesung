#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試 Airflow 配置
"""

import sys
import os
import pandas as pd
import sqlalchemy
from sqlalchemy import create_engine, text

# 添加當前目錄到 Python 路徑
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def test_mysql_connection():
    """測試 MySQL 連接"""
    try:
        from sql_queries_config_mysql import DATABASE_CONFIG, QUERY_CONFIG
        
        print("✅ 成功導入 MySQL 配置")
        print(f"📊 資料庫配置: {DATABASE_CONFIG}")
        
        # 測試連接（使用硬編碼配置）
        test_config = {
            'host': 'localhost',
            'port': 3306,
            'database': 'alpaca',
            'username': 'awedata',
            'password': 'your_password_here'  # 請替換為實際密碼
        }
        
        print(f"🔍 測試連接配置: {test_config}")
        
        # 測試連接
        connection_string = f"mysql+pymysql://{test_config['username']}:{test_config['password']}@{test_config['host']}:{test_config['port']}/{test_config['database']}"
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            # 測試簡單查詢
            result = conn.execute(text("SELECT 1 as test"))
            print("✅ MySQL 連接成功")
            
            # 測試複雜查詢（限制結果）
            print("🔍 測試複雜查詢...")
            test_query = QUERY_CONFIG['main_data']['query'] + " LIMIT 5"
            df = pd.read_sql(text(test_query), conn)
            print(f"✅ 複雜查詢成功，返回 {len(df)} 行數據")
            print(f"📊 欄位: {list(df.columns)}")
            
            return True
            
    except Exception as e:
        print(f"❌ MySQL 連接測試失敗: {e}")
        print("💡 請檢查資料庫連接配置和密碼")
        return False

def test_airflow_imports():
    """測試 Airflow 相關導入"""
    try:
        # 測試必要的庫
        import mlflow
        import xgboost
        import category_encoders
        import sklearn
        
        print("✅ 所有必要的庫都可以導入")
        return True
        
    except ImportError as e:
        print(f"❌ 缺少必要的庫: {e}")
        return False

def test_dag_structure():
    """測試 DAG 結構"""
    try:
        # 測試導入 DAG
        from delivery_prediction_airflow_dag import dag
        
        print("✅ DAG 導入成功")
        print(f"📋 DAG ID: {dag.dag_id}")
        print(f"📅 調度: {dag.schedule_interval}")
        
        # 檢查任務
        tasks = dag.tasks
        print(f"📝 任務數量: {len(tasks)}")
        for task in tasks:
            print(f"   - {task.task_id}")
            
        return True
        
    except Exception as e:
        print(f"❌ DAG 結構測試失敗: {e}")
        return False

def main():
    """主測試函數"""
    print("🚀 開始測試 Airflow 配置...")
    print("=" * 50)
    
    tests = [
        ("Airflow 庫導入", test_airflow_imports),
        ("MySQL 連接", test_mysql_connection),
        ("DAG 結構", test_dag_structure),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n🧪 測試: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ 測試異常: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 測試結果總結:")
    
    all_passed = True
    for test_name, result in results:
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"   {test_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n🎉 所有測試通過！Airflow 配置正確。")
        print("💡 下一步: 啟動 Airflow 並運行 DAG")
    else:
        print("\n⚠️  部分測試失敗，請檢查配置。")
    
    return all_passed

if __name__ == "__main__":
    main() 