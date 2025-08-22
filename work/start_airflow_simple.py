#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
簡化的 Airflow 啟動腳本
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def set_environment():
    """設置環境變數"""
    print("🔧 設置環境變數...")
    
    env_vars = {
        'AIRFLOW_HOME': 'C:\\awesung\\work\\airflow',
        'AIRFLOW__CORE__DAGS_FOLDER': 'C:\\awesung\\work',
        'AIRFLOW__CORE__EXECUTOR': 'LocalExecutor',
        'AIRFLOW__DATABASE__SQL_ALCHEMY_CONN': 'sqlite:///C:\\awesung\\work\\airflow\\airflow.db',
        'AIRFLOW__CORE__LOAD_EXAMPLES': 'False',
        'DB_HOST': 'rm-wz94hmxo9919c7rc3ko.mysql.rds.aliyuncs.com',
        'DB_PORT': '3306',
        'DB_NAME': 'alpaca',
        'DB_USER': 'awedata',
        'DB_PASSWORD': 'A8#b2D!f9K&l',
        'MYSQL_CONN_ID': 'mysql_default',
        'MLFLOW_TRACKING_URI': 'file:///c:/awesung/work/mlruns'
    }
    
    for key, value in env_vars.items():
        os.environ[key] = value
        print(f"✅ 設置 {key} = {value if key != 'DB_PASSWORD' else '***'}")
    
    return True

def check_airflow_installation():
    """檢查 Airflow 安裝"""
    print("\n🔍 檢查 Airflow 安裝...")
    
    try:
        import airflow
        print(f"✅ Airflow 版本: {airflow.__version__}")
        return True
    except Exception as e:
        print(f"❌ Airflow 檢查失敗: {e}")
        return False

def initialize_airflow_db():
    """初始化 Airflow 資料庫"""
    print("\n🗄️ 初始化 Airflow 資料庫...")
    
    try:
        # 檢查資料庫是否已初始化
        db_path = Path("C:/awesung/work/airflow/airflow.db")
        if db_path.exists():
            print("✅ Airflow 資料庫已存在")
            return True
        
        # 初始化資料庫
        result = subprocess.run(["airflow", "db", "init"], 
                              capture_output=True, text=True, timeout=60)
        
        if result.returncode == 0:
            print("✅ Airflow 資料庫初始化成功")
            return True
        else:
            print(f"❌ 資料庫初始化失敗: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 初始化過程出錯: {e}")
        return False

def create_airflow_user():
    """創建 Airflow 用戶"""
    print("\n👤 創建 Airflow 用戶...")
    
    try:
        # 檢查用戶是否已存在
        result = subprocess.run(["airflow", "users", "list"], 
                              capture_output=True, text=True, timeout=30)
        
        if "admin" in result.stdout:
            print("✅ Airflow 用戶已存在")
            return True
        
        # 創建用戶
        cmd = [
            "airflow", "users", "create",
            "--username", "admin",
            "--firstname", "Admin",
            "--lastname", "User",
            "--role", "Admin",
            "--email", "admin@example.com",
            "--password", "admin"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        
        if result.returncode == 0:
            print("✅ Airflow 用戶創建成功")
            return True
        else:
            print(f"❌ 用戶創建失敗: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 創建用戶過程出錯: {e}")
        return False

def start_airflow_webserver():
    """啟動 Airflow Web 服務器"""
    print("\n🚀 啟動 Airflow Web 服務器...")
    
    try:
        # 啟動 Web 服務器
        cmd = ["airflow", "webserver", "--port", "8080"]
        
        print("正在啟動 Airflow Web 服務器...")
        print("請等待幾秒鐘，然後在瀏覽器中訪問: http://localhost:8080")
        print("用戶名: admin, 密碼: admin")
        print("\n按 Ctrl+C 停止服務器")
        
        # 啟動服務器
        subprocess.run(cmd)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Airflow Web 服務器已停止")
    except Exception as e:
        print(f"❌ 啟動服務器失敗: {e}")

def main():
    """主函數"""
    print("🚀 簡化 Airflow 啟動")
    print("=" * 40)
    
    # 設置環境變數
    if not set_environment():
        print("❌ 環境變數設置失敗")
        return
    
    # 檢查 Airflow 安裝
    if not check_airflow_installation():
        print("❌ Airflow 安裝檢查失敗")
        return
    
    # 初始化資料庫
    if not initialize_airflow_db():
        print("❌ 資料庫初始化失敗")
        return
    
    # 創建用戶
    if not create_airflow_user():
        print("❌ 用戶創建失敗")
        return
    
    # 啟動 Web 服務器
    start_airflow_webserver()

if __name__ == "__main__":
    main() 