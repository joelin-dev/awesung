#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
設置環境變數腳本
"""

import os
import shutil

def setup_environment():
    """設置環境變數"""
    print("🔧 設置環境變數...")
    
    # 複製環境變數文件
    if os.path.exists('airflow_env.txt'):
        try:
            shutil.copy2('airflow_env.txt', '.env')
            print("✅ 已創建 .env 文件")
        except Exception as e:
            print(f"❌ 創建 .env 文件失敗: {e}")
            return False
    
    # 設置環境變數
    env_vars = {
        'DB_HOST': 'rm-wz94hmxo9919c7rc3ko.mysql.rds.aliyuncs.com',
        'DB_PORT': '3306',
        'DB_NAME': 'alpaca',
        'DB_USER': 'awedata',
        'DB_PASSWORD': 'A8#b2D!f9K&l',
        'MYSQL_CONN_ID': 'mysql_default',
        'MLFLOW_TRACKING_URI': 'file:///c:/awesung/work/mlruns',
        'AIRFLOW_HOME': 'C:\\awesung\\work\\airflow',
        'AIRFLOW__CORE__DAGS_FOLDER': 'C:\\awesung\\work',
        'AIRFLOW__CORE__EXECUTOR': 'LocalExecutor',
        'AIRFLOW__DATABASE__SQL_ALCHEMY_CONN': 'sqlite:///C:\\awesung\\work\\airflow\\airflow.db'
    }
    
    for key, value in env_vars.items():
        os.environ[key] = value
        print(f"✅ 設置 {key} = {value if key != 'DB_PASSWORD' else '***'}")
    
    return True

def test_connection():
    """測試資料庫連接"""
    print("\n🔗 測試資料庫連接...")
    
    try:
        import pymysql
        
        connection = pymysql.connect(
            host=os.getenv('DB_HOST'),
            port=int(os.getenv('DB_PORT')),
            user=os.getenv('DB_USER'),
            password=os.getenv('DB_PASSWORD'),
            database=os.getenv('DB_NAME'),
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
    print("🚀 設置環境變數")
    print("=" * 40)
    
    # 設置環境變數
    if setup_environment():
        print("\n✅ 環境變數設置完成")
        
        # 測試連接
        if test_connection():
            print("\n🎉 所有設置完成！")
            print("💡 現在可以啟動 Airflow 了")
        else:
            print("\n⚠️ 資料庫連接測試失敗")
    else:
        print("\n❌ 環境變數設置失敗")

if __name__ == "__main__":
    main() 