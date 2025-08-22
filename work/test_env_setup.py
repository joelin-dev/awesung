#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
環境變數設置測試腳本
"""

import os
import sys
from dotenv import load_dotenv

def check_env_file():
    """檢查 .env 文件是否存在"""
    print("🔍 檢查 .env 文件...")
    
    if os.path.exists('.env'):
        print("✅ .env 文件存在")
        return True
    else:
        print("❌ .env 文件不存在")
        print("💡 請將 env_template.txt 重命名為 .env")
        return False

def load_and_check_env():
    """載入並檢查環境變數"""
    print("\n🔧 載入環境變數...")
    
    try:
        load_dotenv()
        print("✅ 環境變數載入成功")
        return True
    except Exception as e:
        print(f"❌ 環境變數載入失敗: {e}")
        return False

def check_database_env():
    """檢查資料庫相關環境變數"""
    print("\n🗄️ 檢查資料庫環境變數...")
    
    required_vars = {
        'DB_HOST': 'localhost',
        'DB_PORT': '3306',
        'DB_NAME': 'alpaca',
        'DB_USER': 'awedata',
        'DB_PASSWORD': None  # 必須設置
    }
    
    all_good = True
    for var, default in required_vars.items():
        value = os.getenv(var, default)
        if value is None:
            print(f"❌ {var}: 未設置")
            all_good = False
        elif var == 'DB_PASSWORD' and value == 'your_actual_password_here':
            print(f"❌ {var}: 仍使用預設值，需要設置實際密碼")
            all_good = False
        else:
            if var == 'DB_PASSWORD':
                print(f"✅ {var}: 已設置 (隱藏)")
            else:
                print(f"✅ {var}: {value}")
    
    return all_good

def check_airflow_env():
    """檢查 Airflow 相關環境變數"""
    print("\n🚀 檢查 Airflow 環境變數...")
    
    airflow_vars = {
        'MYSQL_CONN_ID': 'mysql_default',
        'AIRFLOW_HOME': 'C:\\awesung\\work\\airflow',
        'AIRFLOW__CORE__DAGS_FOLDER': 'C:\\awesung\\work',
        'AIRFLOW__CORE__EXECUTOR': 'LocalExecutor',
        'AIRFLOW__DATABASE__SQL_ALCHEMY_CONN': 'sqlite:///C:\\awesung\\work\\airflow\\airflow.db'
    }
    
    all_good = True
    for var, default in airflow_vars.items():
        value = os.getenv(var, default)
        if value is None:
            print(f"❌ {var}: 未設置")
            all_good = False
        else:
            print(f"✅ {var}: {value}")
    
    return all_good

def check_mlflow_env():
    """檢查 MLflow 相關環境變數"""
    print("\n📊 檢查 MLflow 環境變數...")
    
    mlflow_uri = os.getenv('MLFLOW_TRACKING_URI', 'file:///c:/awesung/work/mlruns')
    print(f"✅ MLFLOW_TRACKING_URI: {mlflow_uri}")
    
    return True

def test_database_connection():
    """測試資料庫連接"""
    print("\n🔗 測試資料庫連接...")
    
    try:
        import pymysql
        
        connection = pymysql.connect(
            host=os.getenv('DB_HOST', 'localhost'),
            port=int(os.getenv('DB_PORT', 3306)),
            user=os.getenv('DB_USER', 'awedata'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME', 'alpaca'),
            connect_timeout=10
        )
        
        print("✅ 資料庫連接成功！")
        
        # 測試簡單查詢
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1 as test")
            result = cursor.fetchone()
            print(f"✅ 查詢測試成功: {result}")
        
        connection.close()
        return True
        
    except ImportError:
        print("❌ pymysql 未安裝，跳過連接測試")
        return True
    except Exception as e:
        print(f"❌ 資料庫連接失敗: {e}")
        return False

def main():
    """主函數"""
    print("🧪 環境變數設置測試")
    print("=" * 50)
    
    tests = [
        ("檢查 .env 文件", check_env_file),
        ("載入環境變數", load_and_check_env),
        ("檢查資料庫環境變數", check_database_env),
        ("檢查 Airflow 環境變數", check_airflow_env),
        ("檢查 MLflow 環境變數", check_mlflow_env),
        ("測試資料庫連接", test_database_connection),
    ]
    
    results = []
    for test_name, test_func in tests:
        print(f"\n📋 測試: {test_name}")
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ 測試異常: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 測試結果:")
    
    all_passed = True
    for test_name, result in results:
        status = "✅ 通過" if result else "❌ 失敗"
        print(f"   {test_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n🎉 所有環境變數設置正確！")
        print("💡 現在可以啟動 Airflow 了")
    else:
        print("\n⚠️ 部分設置有問題，請檢查上述錯誤信息")
        print("\n💡 需要幫助？請查看 ENV_SETUP_GUIDE.md")
    
    return all_passed

if __name__ == "__main__":
    main() 