#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修復 Airflow 兼容性問題
"""

import subprocess
import sys

def fix_pendulum_issue():
    """修復 pendulum 時區問題"""
    print("🔧 修復 pendulum 時區問題...")
    
    try:
        # 重新安裝 pendulum
        cmd = [sys.executable, "-m", "pip", "install", "--force-reinstall", "pendulum==2.1.2"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ pendulum 重新安裝成功")
            return True
        else:
            print(f"❌ pendulum 重新安裝失敗: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 修復過程出錯: {e}")
        return False

def test_airflow_command():
    """測試 Airflow 命令"""
    print("\n🧪 測試 Airflow 命令...")
    
    try:
        # 測試 airflow version
        cmd = ["airflow", "version"]
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ Airflow 命令測試成功")
            print(f"版本信息: {result.stdout.strip()}")
            return True
        else:
            print(f"❌ Airflow 命令測試失敗: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 測試過程出錯: {e}")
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

def main():
    """主函數"""
    print("🔧 修復 Airflow 兼容性問題...")
    print("=" * 50)
    
    steps = [
        ("修復 pendulum 問題", fix_pendulum_issue),
        ("測試 Airflow 命令", test_airflow_command),
        ("初始化資料庫", initialize_airflow_db),
        ("創建用戶", create_airflow_user),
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
    print("📊 修復結果:")
    
    all_passed = True
    for step_name, result in results:
        status = "✅ 成功" if result else "❌ 失敗"
        print(f"   {step_name}: {status}")
        if not result:
            all_passed = False
    
    if all_passed:
        print("\n🎉 Airflow 修復完成！")
        print("\n💡 現在可以啟動 Airflow:")
        print("1. 運行 start_airflow_webserver.bat 啟動 Web 服務器")
        print("2. 運行 start_airflow_scheduler.bat 啟動調度器")
        print("3. 在瀏覽器中訪問 http://localhost:8080")
        print("4. 使用 admin/admin 登入")
    else:
        print("\n⚠️ 部分修復失敗，可能需要降級 Python 版本或使用不同版本的 Airflow")
    
    return all_passed

if __name__ == "__main__":
    main() 