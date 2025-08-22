# ========== 依賴安裝腳本 ==========

import subprocess
import sys
import os

def install_package(package):
    """安裝Python包"""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        print(f"✅ 成功安裝: {package}")
        return True
    except subprocess.CalledProcessError:
        print(f"❌ 安裝失敗: {package}")
        return False

def main():
    """主安裝函數"""
    print("🔧 SQL自動化系統依賴安裝")
    print("="*50)
    
    # 必需的包列表
    required_packages = [
        "pandas",
        "pyodbc",
        "sqlalchemy",
        "schedule",
        "pyarrow",  # 用於parquet格式
        "openpyxl"  # 用於Excel格式
    ]
    
    print("📦 將安裝以下包:")
    for package in required_packages:
        print(f"  - {package}")
    
    # 確認安裝
    confirm = input("\n是否繼續安裝？(y/n): ").strip().lower()
    if confirm != 'y':
        print("❌ 安裝已取消")
        return
    
    # 安裝包
    print("\n🚀 開始安裝...")
    success_count = 0
    
    for package in required_packages:
        print(f"\n📦 安裝 {package}...")
        if install_package(package):
            success_count += 1
    
    # 安裝結果
    print(f"\n📊 安裝結果:")
    print(f"  成功: {success_count}/{len(required_packages)}")
    
    if success_count == len(required_packages):
        print("✅ 所有依賴安裝成功！")
        print("\n📝 下一步:")
        print("1. 複製 sql_config_template.json 為 sql_config.json")
        print("2. 修改 sql_config.json 中的數據庫連接信息")
        print("3. 運行 python run_sql_automation.py")
    else:
        print("⚠️ 部分依賴安裝失敗，請手動安裝")
        print("💡 可以嘗試: pip install package_name")

if __name__ == "__main__":
    main() 