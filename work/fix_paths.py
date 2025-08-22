#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
修復整理後的文件路徑問題
"""

import os
import re
from pathlib import Path

def fix_docker_compose_paths():
    """修復 Docker Compose 文件路徑"""
    
    scripts_dir = Path('airflow_workflow/scripts')
    
    # 需要修改的文件類型
    file_extensions = ['.bat', '.py', '.sh']
    
    for file_path in scripts_dir.rglob('*'):
        if file_path.suffix in file_extensions:
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # 修改 Docker Compose 路徑
                original_content = content
                
                # 修改 docker-compose 文件路徑
                content = re.sub(
                    r'docker-compose -f docker-compose-([^.\s]+)\.yml',
                    r'docker-compose -f docker/docker-compose-\1.yml',
                    content
                )
                
                # 修改其他可能的相對路徑
                content = re.sub(
                    r'docker-compose -f ([^/][^.\s]+)\.yml',
                    r'docker-compose -f docker/\1.yml',
                    content
                )
                
                # 如果內容有變化，寫回文件
                if content != original_content:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    print(f"✅ 修復路徑: {file_path}")
                
            except Exception as e:
                print(f"❌ 處理文件失敗: {file_path} - {e}")

def fix_dag_imports():
    """修復 DAG 文件中的導入"""
    
    dag_file = Path('airflow_workflow/dags/delivery_prediction_working.py')
    
    try:
        with open(dag_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 檢查是否已經有 Looker Studio 導入
        if 'from looker_studio_integration import export_to_looker_studio' not in content:
            # 在導入部分添加
            import_pattern = r'(from datetime import.*?\n)'
            replacement = r'\1from looker_studio_integration import export_to_looker_studio\n'
            
            content = re.sub(import_pattern, replacement, content, flags=re.DOTALL)
            
            with open(dag_file, 'w', encoding='utf-8') as f:
                f.write(content)
            
            print(f"✅ 添加 Looker Studio 導入: {dag_file}")
        else:
            print(f"✅ Looker Studio 導入已存在: {dag_file}")
            
    except Exception as e:
        print(f"❌ 修復 DAG 導入失敗: {dag_file} - {e}")

def create_quick_start_script():
    """創建快速啟動腳本"""
    
    quick_start_content = """@echo off
echo 🚀 快速啟動 Airflow 工作流程...

cd /d "%~dp0"

echo 📁 當前目錄: %CD%
echo 🔧 啟動 Docker 容器...

docker-compose -f docker/docker-compose-working.yml up -d

echo ⏳ 等待服務啟動...
timeout /t 30 /nobreak

echo 🌐 打開 Airflow Web UI...
start http://localhost:8080

echo ✅ 啟動完成！
echo 📊 Airflow UI: http://localhost:8080
echo 👤 用戶名: admin
echo 🔑 密碼: admin
echo.
echo 💡 提示: 使用 'docker-compose -f docker/docker-compose-working.yml logs -f' 查看日誌
pause
"""
    
    quick_start_path = Path('airflow_workflow/quick_start.bat')
    with open(quick_start_path, 'w', encoding='utf-8') as f:
        f.write(quick_start_content)
    
    print(f"✅ 創建快速啟動腳本: {quick_start_path}")

def create_stop_script():
    """創建停止腳本"""
    
    stop_content = """@echo off
echo 🛑 停止 Airflow 工作流程...

cd /d "%~dp0"

echo 🔧 停止 Docker 容器...
docker-compose -f docker/docker-compose-working.yml down

echo ✅ 停止完成！
pause
"""
    
    stop_path = Path('airflow_workflow/stop_airflow.bat')
    with open(stop_path, 'w', encoding='utf-8') as f:
        f.write(stop_content)
    
    print(f"✅ 創建停止腳本: {stop_path}")

def update_readme():
    """更新 README 中的路徑"""
    
    readme_path = Path('airflow_workflow/README.md')
    
    try:
        with open(readme_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 更新啟動命令
        content = content.replace(
            'docker-compose -f docker-compose-working.yml up -d',
            'docker-compose -f docker/docker-compose-working.yml up -d'
        )
        
        content = content.replace(
            'start_airflow_working.bat',
            'quick_start.bat'
        )
        
        with open(readme_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"✅ 更新 README 路徑: {readme_path}")
        
    except Exception as e:
        print(f"❌ 更新 README 失敗: {readme_path} - {e}")

def main():
    """主函數"""
    print("🔧 開始修復整理後的文件路徑...")
    
    # 1. 修復 Docker Compose 路徑
    print("\n📄 修復 Docker Compose 路徑...")
    fix_docker_compose_paths()
    
    # 2. 修復 DAG 導入
    print("\n📊 修復 DAG 導入...")
    fix_dag_imports()
    
    # 3. 創建快速啟動腳本
    print("\n🚀 創建快速啟動腳本...")
    create_quick_start_script()
    
    # 4. 創建停止腳本
    print("\n🛑 創建停止腳本...")
    create_stop_script()
    
    # 5. 更新 README
    print("\n📚 更新 README...")
    update_readme()
    
    print("\n🎉 路徑修復完成！")
    print("\n📋 修改摘要:")
    print("✅ 修復了所有腳本中的 Docker Compose 文件路徑")
    print("✅ 添加了 Looker Studio 導入到 DAG 文件")
    print("✅ 創建了快速啟動腳本 (quick_start.bat)")
    print("✅ 創建了停止腳本 (stop_airflow.bat)")
    print("✅ 更新了 README 文檔")
    
    print("\n🚀 現在您可以使用以下命令啟動項目:")
    print("cd airflow_workflow")
    print("quick_start.bat")

if __name__ == "__main__":
    main()


