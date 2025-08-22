#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修復 Python 3.13 與 Airflow 2.7.1 的兼容性問題
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """檢查 Python 版本"""
    print(f"🐍 Python 版本: {sys.version}")
    if sys.version_info >= (3, 13):
        print("⚠️ 檢測到 Python 3.13，可能存在兼容性問題")
        return True
    return False

def fix_pendulum_issue():
    """修復 pendulum 兼容性問題"""
    print("\n🔧 修復 pendulum 兼容性問題...")
    
    try:
        # 卸載當前版本
        print("📦 卸載當前 pendulum 版本...")
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "pendulum", "-y"], 
                      capture_output=True, text=True)
        
        # 安裝兼容版本
        print("📦 安裝兼容的 pendulum 版本...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "pendulum==2.1.2"], 
                              capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ pendulum 修復成功")
            return True
        else:
            print(f"❌ pendulum 修復失敗: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 修復過程出錯: {e}")
        return False

def create_pendulum_patch():
    """創建 pendulum 補丁文件"""
    print("\n🔧 創建 pendulum 補丁...")
    
    patch_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pendulum 兼容性補丁
"""

import sys
import types

def patch_pendulum():
    """修復 pendulum 在 Python 3.13 中的問題"""
    try:
        import pendulum
        
        # 修復 timezone 調用問題
        if hasattr(pendulum, 'tz') and isinstance(pendulum.tz, types.ModuleType):
            # 確保 pendulum.tz.timezone 是可調用的
            if not callable(getattr(pendulum.tz, 'timezone', None)):
                # 創建一個可調用的 timezone 函數
                def timezone(name):
                    return pendulum.timezone(name)
                pendulum.tz.timezone = timezone
        
        print("✅ pendulum 補丁應用成功")
        return True
        
    except Exception as e:
        print(f"❌ pendulum 補丁失敗: {e}")
        return False

# 自動應用補丁
if __name__ == "__main__":
    patch_pendulum()
'''
    
    try:
        with open('pendulum_patch.py', 'w', encoding='utf-8') as f:
            f.write(patch_content)
        print("✅ pendulum 補丁文件創建成功")
        return True
    except Exception as e:
        print(f"❌ 創建補丁文件失敗: {e}")
        return False

def test_airflow_import():
    """測試 Airflow 導入"""
    print("\n🧪 測試 Airflow 導入...")
    
    try:
        # 先應用補丁
        import pendulum_patch
        pendulum_patch.patch_pendulum()
        
        # 測試導入
        import airflow
        print(f"✅ Airflow 導入成功，版本: {airflow.__version__}")
        return True
        
    except Exception as e:
        print(f"❌ Airflow 導入失敗: {e}")
        return False

def create_airflow_wrapper():
    """創建 Airflow 包裝腳本"""
    print("\n📝 創建 Airflow 包裝腳本...")
    
    wrapper_content = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Airflow 包裝腳本 - 解決 Python 3.13 兼容性問題
"""

import os
import sys
import subprocess

def setup_environment():
    """設置環境變數"""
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

def apply_pendulum_patch():
    """應用 pendulum 補丁"""
    try:
        import pendulum_patch
        pendulum_patch.patch_pendulum()
        return True
    except Exception as e:
        print(f"⚠️ 補丁應用失敗: {e}")
        return False

def run_airflow_command(command_args):
    """運行 Airflow 命令"""
    try:
        # 設置環境
        setup_environment()
        
        # 應用補丁
        apply_pendulum_patch()
        
        # 運行命令
        cmd = ["airflow"] + command_args
        subprocess.run(cmd)
        
    except Exception as e:
        print(f"❌ 運行 Airflow 命令失敗: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("用法: python airflow_wrapper.py <airflow_command> [args...]")
        print("例如: python airflow_wrapper.py webserver --port 8080")
        sys.exit(1)
    
    command_args = sys.argv[1:]
    run_airflow_command(command_args)
'''
    
    try:
        with open('airflow_wrapper.py', 'w', encoding='utf-8') as f:
            f.write(wrapper_content)
        print("✅ Airflow 包裝腳本創建成功")
        return True
    except Exception as e:
        print(f"❌ 創建包裝腳本失敗: {e}")
        return False

def main():
    """主函數"""
    print("🔧 Python 3.13 兼容性修復工具")
    print("=" * 40)
    
    # 檢查 Python 版本
    if not check_python_version():
        print("✅ Python 版本正常，無需修復")
        return
    
    # 修復 pendulum
    if not fix_pendulum_issue():
        print("❌ pendulum 修復失敗")
        return
    
    # 創建補丁
    if not create_pendulum_patch():
        print("❌ 補丁創建失敗")
        return
    
    # 創建包裝腳本
    if not create_airflow_wrapper():
        print("❌ 包裝腳本創建失敗")
        return
    
    # 測試導入
    if not test_airflow_import():
        print("❌ Airflow 導入測試失敗")
        return
    
    print("\n🎉 修復完成！")
    print("\n💡 使用方法:")
    print("1. 啟動 Web 服務器: python airflow_wrapper.py webserver --port 8080")
    print("2. 初始化資料庫: python airflow_wrapper.py db init")
    print("3. 創建用戶: python airflow_wrapper.py users create --username admin --firstname Admin --lastname User --role Admin --email admin@example.com --password admin")

if __name__ == "__main__":
    main() 