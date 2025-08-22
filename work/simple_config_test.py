#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
簡單的 Airflow 配置測試
"""

import sys
import os

def test_basic_imports():
    """測試基本導入"""
    print("🧪 測試基本導入...")
    
    try:
        import pandas as pd
        print("✅ pandas 導入成功")
    except ImportError as e:
        print(f"❌ pandas 導入失敗: {e}")
        return False
    
    try:
        import sqlalchemy
        print("✅ sqlalchemy 導入成功")
    except ImportError as e:
        print(f"❌ sqlalchemy 導入失敗: {e}")
        return False
    
    try:
        from sql_queries_config_mysql import DATABASE_CONFIG, QUERY_CONFIG
        print("✅ MySQL 配置導入成功")
        print(f"📊 資料庫: {DATABASE_CONFIG['database']}")
        print(f"📊 主機: {DATABASE_CONFIG['host']}")
        return True
    except ImportError as e:
        print(f"❌ MySQL 配置導入失敗: {e}")
        return False

def test_dag_import():
    """測試 DAG 導入"""
    print("\n🧪 測試 DAG 導入...")
    
    try:
        from delivery_prediction_airflow_dag import dag
        print("✅ DAG 導入成功")
        print(f"📋 DAG ID: {dag.dag_id}")
        print(f"📅 調度: {dag.schedule_interval}")
        
        # 檢查任務
        tasks = [task.task_id for task in dag.tasks]
        print(f"📝 任務列表: {tasks}")
        return True
    except Exception as e:
        print(f"❌ DAG 導入失敗: {e}")
        import traceback
        print("詳細錯誤信息:")
        traceback.print_exc()
        return False

def main():
    """主函數"""
    print("🚀 開始簡單配置測試...")
    print("=" * 40)
    
    # 測試基本導入
    basic_ok = test_basic_imports()
    
    # 測試 DAG 導入
    dag_ok = test_dag_import()
    
    print("\n" + "=" * 40)
    print("📊 測試結果:")
    print(f"   基本導入: {'✅ 通過' if basic_ok else '❌ 失敗'}")
    print(f"   DAG 導入: {'✅ 通過' if dag_ok else '❌ 失敗'}")
    
    if basic_ok and dag_ok:
        print("\n🎉 配置測試通過！")
        print("💡 下一步: 設置環境變數並測試資料庫連接")
    else:
        print("\n⚠️  配置測試失敗，請檢查錯誤信息")
    
    return basic_ok and dag_ok

if __name__ == "__main__":
    main() 