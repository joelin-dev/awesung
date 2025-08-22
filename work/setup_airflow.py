#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Airflow 設置腳本
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """檢查 Python 版本"""
    print("🐍 檢查 Python 版本...")
    version = sys.version_info
    print(f"   當前版本: {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ 需要 Python 3.8 或更高版本")
        return False
    
    print("✅ Python 版本符合要求")
    return True

def install_airflow():
    """安裝 Airflow"""
    print("\n📦 安裝 Airflow...")
    
    try:
        # 安裝 Airflow 和 MySQL 支援
        cmd = [
            sys.executable, "-m", "pip", "install", 
            "apache-airflow[mysql]==2.7.1",
            "pymysql",
            "cryptography"
        ]
        
        print(f"執行命令: {' '.join(cmd)}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Airflow 安裝成功")
            return True
        else:
            print(f"❌ Airflow 安裝失敗: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 安裝過程出錯: {e}")
        return False

def setup_airflow_directories():
    """設置 Airflow 目錄"""
    print("\n📁 設置 Airflow 目錄...")
    
    airflow_home = Path("C:/awesung/work/airflow")
    
    try:
        # 創建 Airflow 目錄
        airflow_home.mkdir(parents=True, exist_ok=True)
        print(f"✅ 創建目錄: {airflow_home}")
        
        # 創建 logs 目錄
        logs_dir = airflow_home / "logs"
        logs_dir.mkdir(exist_ok=True)
        print(f"✅ 創建目錄: {logs_dir}")
        
        # 創建 dags 目錄
        dags_dir = airflow_home / "dags"
        dags_dir.mkdir(exist_ok=True)
        print(f"✅ 創建目錄: {dags_dir}")
        
        return True
        
    except Exception as e:
        print(f"❌ 創建目錄失敗: {e}")
        return False

def set_environment_variables():
    """設置環境變數"""
    print("\n🔧 設置環境變數...")
    
    env_vars = {
        'AIRFLOW_HOME': 'C:\\awesung\\work\\airflow',
        'AIRFLOW__CORE__DAGS_FOLDER': 'C:\\awesung\\work',
        'AIRFLOW__CORE__EXECUTOR': 'LocalExecutor',
        'AIRFLOW__DATABASE__SQL_ALCHEMY_CONN': 'sqlite:///C:\\awesung\\work\\airflow\\airflow.db',
        'AIRFLOW__CORE__LOAD_EXAMPLES': 'False'
    }
    
    try:
        for key, value in env_vars.items():
            os.environ[key] = value
            print(f"✅ 設置 {key} = {value}")
        
        return True
        
    except Exception as e:
        print(f"❌ 設置環境變數失敗: {e}")
        return False

def initialize_airflow_db():
    """初始化 Airflow 資料庫"""
    print("\n🗄️ 初始化 Airflow 資料庫...")
    
    try:
        # 初始化資料庫
        cmd = ["airflow", "db", "init"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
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
        # 創建管理員用戶
        cmd = [
            "airflow", "users", "create",
            "--username", "admin",
            "--firstname", "Admin",
            "--lastname", "User",
            "--role", "Admin",
            "--email", "admin@example.com",
            "--password", "admin"
        ]
        
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Airflow 用戶創建成功")
            print("   用戶名: admin")
            print("   密碼: admin")
            return True
        else:
            print(f"❌ 用戶創建失敗: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 創建用戶過程出錯: {e}")
        return False

def copy_dag_files():
    """複製 DAG 文件到 Airflow 目錄"""
    print("\n📋 複製 DAG 文件...")
    
    try:
        # 複製 DAG 文件
        source_dag = Path("delivery_prediction_airflow_dag.py")
        target_dag = Path("C:/awesung/work/airflow/dags/delivery_prediction_airflow_dag.py")
        
        if source_dag.exists():
            shutil.copy2(source_dag, target_dag)
            print(f"✅ 複製 DAG 文件: {target_dag}")
        else:
            print(f"⚠️ DAG 文件不存在: {source_dag}")
        
        # 複製配置文件
        source_config = Path("sql_queries_config_mysql.py")
        target_config = Path("C:/awesung/work/airflow/dags/sql_queries_config_mysql.py")
        
        if source_config.exists():
            shutil.copy2(source_config, target_config)
            print(f"✅ 複製配置文件: {target_config}")
        else:
            print(f"⚠️ 配置文件不存在: {source_config}")
        
        return True
        
    except Exception as e:
        print(f"❌ 複製文件失敗: {e}")
        return False

def create_startup_scripts():
    """創建啟動腳本"""
    print("\n🚀 創建啟動腳本...")
    
    try:
        # 創建啟動 Web 服務器腳本
        webserver_script = """@echo off
echo 啟動 Airflow Web 服務器...
set AIRFLOW_HOME=C:\\awesung\\work\\airflow
set AIRFLOW__CORE__DAGS_FOLDER=C:\\awesung\\work
set AIRFLOW__CORE__EXECUTOR=LocalExecutor
set AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=sqlite:///C:\\awesung\\work\\airflow\\airflow.db
set AIRFLOW__CORE__LOAD_EXAMPLES=False

airflow webserver --port 8080
pause
"""
        
        with open("start_airflow_webserver.bat", "w", encoding="utf-8") as f:
            f.write(webserver_script)
        print("✅ 創建 Web 服務器啟動腳本: start_airflow_webserver.bat")
        
        # 創建啟動調度器腳本
        scheduler_script = """@echo off
echo 啟動 Airflow 調度器...
set AIRFLOW_HOME=C:\\awesung\\work\\airflow
set AIRFLOW__CORE__DAGS_FOLDER=C:\\awesung\\work
set AIRFLOW__CORE__EXECUTOR=LocalExecutor
set AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=sqlite:///C:\\awesung\\work\\airflow\\airflow.db
set AIRFLOW__CORE__LOAD_EXAMPLES=False

airflow scheduler
pause
"""
        
        with open("start_airflow_scheduler.bat", "w", encoding="utf-8") as f:
            f.write(scheduler_script)
        print("✅ 創建調度器啟動腳本: start_airflow_scheduler.bat")
        
        return True
        
    except Exception as e:
        print(f"❌ 創建啟動腳本失敗: {e}")
        return False

def main():
    """主函數"""
    print("🚀 開始設置 Airflow...")
    print("=" * 50)
    
    steps = [
        ("檢查 Python 版本", check_python_version),
        ("安裝 Airflow", install_airflow),
        ("設置 Airflow 目錄", setup_airflow_directories),
        ("設置環境變數", set_environment_variables),
        ("初始化資料庫", initialize_airflow_db),
        ("創建用戶", create_airflow_user),
        ("複製 DAG 文件", copy_dag_files),
        ("創建啟動腳本", create_startup_scripts),
    ]
    
    results = []
    for step_name, step_func in steps:
        print(f"\n📋 步驟: {step_name}")
        try:
            result = step_func()
            results.append((step_name, result))
        except Exception as e:
            print(f"❌ 步驟異常: {e}")
            results.append((step_name, False))
    
    print("\n" + "=" * 50)
    print("📊 設置結果:")
    
    all_passed = True
    for step_name, result in results:
        status = "✅ 成功" if result else "❌ 失敗"
        print(f"   {step_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n🎉 Airflow 設置完成！")
        print("\n💡 下一步操作:")
        print("1. 編輯 env_template.txt 文件，填入實際的資料庫密碼")
        print("2. 將 env_template.txt 重命名為 .env")
        print("3. 運行 start_airflow_webserver.bat 啟動 Web 服務器")
        print("4. 運行 start_airflow_scheduler.bat 啟動調度器")
        print("5. 在瀏覽器中訪問 http://localhost:8080")
        print("6. 使用 admin/admin 登入")
    else:
        print("\n⚠️ 部分步驟失敗，請檢查錯誤信息")
    
    return all_passed

if __name__ == "__main__":
    main() 