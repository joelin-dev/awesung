#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修復版本的 Airflow 啟動腳本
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

def fix_pendulum_issue():
    """修復 pendulum 問題"""
    print("\n🔧 修復 pendulum 兼容性問題...")
    
    try:
        # 重新安裝 pendulum
        print("📦 安裝 pendulum...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "pendulum==2.1.2"], 
                              capture_output=True, text=True)
        
        if result.returncode != 0:
            print(f"❌ pendulum 安裝失敗: {result.stderr}")
            return False
        
        # 創建補丁
        patch_code = '''
import sys
import types

def patch_pendulum():
    try:
        import pendulum
        
        # 修復 timezone 調用問題
        if hasattr(pendulum, 'tz') and isinstance(pendulum.tz, types.ModuleType):
            if not callable(getattr(pendulum.tz, 'timezone', None)):
                def timezone(name):
                    return pendulum.timezone(name)
                pendulum.tz.timezone = timezone
        
        return True
    except Exception as e:
        print(f"補丁失敗: {e}")
        return False

# 應用補丁
patch_pendulum()
'''
        
        # 將補丁代碼寫入臨時文件
        with open('temp_patch.py', 'w', encoding='utf-8') as f:
            f.write(patch_code)
        
        # 執行補丁
        exec(patch_code)
        print("✅ pendulum 修復成功")
        return True
        
    except Exception as e:
        print(f"❌ 修復過程出錯: {e}")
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
    print("🚀 修復版 Airflow 啟動")
    print("=" * 40)
    
    # 設置環境變數
    if not set_environment():
        print("❌ 環境變數設置失敗")
        return
    
    # 修復 pendulum
    if not fix_pendulum_issue():
        print("❌ pendulum 修復失敗")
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