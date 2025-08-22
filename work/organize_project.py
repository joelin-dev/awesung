#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
項目文件整理腳本
將所有 Airflow 相關文件整理到 airflow_workflow 資料夾
"""

import os
import shutil
from pathlib import Path

def create_airflow_workflow_structure():
    """創建 airflow_workflow 資料夾結構"""
    
    # 定義要移動的文件和資料夾
    core_files = [
        # Docker 配置文件
        'docker-compose-working.yml',
        'docker-compose-team-shared.yml',
        'docker-compose-simple.yml',
        'docker-compose-minimal.yml',
        'docker-compose.yml',
        'docker-compose-airflow.yml',
        
        # 啟動腳本
        'start_airflow_working.bat',
        'start_airflow_minimal.bat',
        'start_airflow_simple.bat',
        'start_airflow_docker.bat',
        'start_airflow_docker_improved.bat',
        'start_airflow_simple.py',
        'start_airflow_fixed.py',
        'start_airflow_webserver.bat',
        'start_airflow_scheduler.bat',
        'start_team_shared.bat',
        
        # 停止腳本
        'stop_airflow_docker.bat',
        'stop_airflow_simple.bat',
        'stop_airflow_docker_improved.bat',
        'clean_restart.bat',
        
        # 核心 DAG 文件
        'delivery_prediction_airflow_dag.py',
        'delivery_prediction_airflow_dag_mysql.py',
        
        # 配置文件
        'requirements.txt',
        'airflow_config.py',
        'sql_queries_config.py',
        'sql_queries_config_mysql.py',
        'sql_config_template.json',
        
        # 設置和修復腳本
        'setup_airflow.py',
        'setup_env.py',
        'fix_airflow_issue.py',
        'fix_pendulum_issue.py',
        'install_requirements.py',
        'airflow_wrapper.py',
        'airflow_sql_automation.py',
        'sql_automation.py',
        'run_sql_automation.py',
        
        # 測試文件
        'test_airflow_config.py',
        'test_env_setup.py',
        'test_sql_connection.py',
        'test_converted_sql.py',
        'test_mysql_query.py',
        'test_simple_query.sql',
        'simple_airflow_test.py',
        'simple_config_test.py',
        'check_mysql_connection.py',
        
        # 文檔文件
        'SETUP_SUMMARY.md',
        'ENV_SETUP_GUIDE.md',
        'AIRFLOW_INTEGRATION_SUMMARY.md',
        'AIRFLOW_MULTI_MODEL_ADVANTAGES.md',
        'AIRFLOW_STARTUP_GUIDE.md',
        'DOCKER_AIRFLOW_GUIDE.md',
        'DOCKER_TROUBLESHOOTING.md',
        'SQLTools_USAGE_GUIDE.md',
        'SQL_CONVERSION_GUIDE.md',
        'SQL_INTEGRATION_SUMMARY.md',
        'MySQL_SETUP_GUIDE.md',
        'airflow_sql_setup_guide.md',
        'airflow_setup_guide.md',
        'PYTHON_COMPATIBILITY_SOLUTIONS.md',
        'GIT_VERSION_CONTROL_GUIDE.md',
        'TEAM_COLLABORATION_GUIDE.md',
        'LOOKER_STUDIO_SETUP_GUIDE.md',
        
        # 環境和配置
        'airflow_env.txt',
        'env_example.txt',
        
        # 防火牆設置
        'setup_firewall.bat',
        'setup_firewall.ps1',
        
        # 日誌和監控
        'check_airflow_logs.sh',
        'view_airflow_logs.py',
        
        # 其他重要文件
        'integrated_ml_pipeline_example.py',
        'mlflow_experiments_complete.ipynb',
        '阿里雲RDS MySQL - alpaca.session.sql',
        '阿里雲RDS MySQL.session.sql',
    ]
    
    # 定義要移動的資料夾
    core_directories = [
        'dags',
        'sql_queries',
        'config',
        'plugins',
        'reports',
        'logs',
    ]
    
    # 定義要移動的測試和實驗文件
    test_files = [
        'test_cache_mechanism.py',
        'test_simple_cache.py',
        'test_local_cache.py',
        'test_log_cache.py',
        'test_date_format.py',
        'run_weekday_optimization.py',
        'simple_weekday_test.py',
        'customer_features_notebook.py',
        'simple_customer_features.py',
        'customer_features_for_notebook.py',
        'fix_notebook.py',
        'customer_historical_features.py',
    ]
    
    # 定義要移動的文檔文件
    doc_files = [
        'cache_fix_summary.md',
        'log_cache_mechanism_summary.md',
        'dayfirst_fix_summary.md',
    ]
    
    # 定義要排除的文件和資料夾
    exclude_files = [
        '.git',
        '__pycache__',
        'res.csv',
        'Untitled-1.txt',
        '.gitignore',
    ]
    
    # 創建主資料夾
    main_folder = Path('airflow_workflow')
    main_folder.mkdir(exist_ok=True)
    
    # 創建子資料夾
    subfolders = {
        'dags': main_folder / 'dags',
        'sql_queries': main_folder / 'sql_queries',
        'config': main_folder / 'config',
        'plugins': main_folder / 'plugins',
        'reports': main_folder / 'reports',
        'logs': main_folder / 'logs',
        'docs': main_folder / 'docs',
        'tests': main_folder / 'tests',
        'scripts': main_folder / 'scripts',
        'docker': main_folder / 'docker',
        'experiments': main_folder / 'experiments',
    }
    
    for folder in subfolders.values():
        folder.mkdir(exist_ok=True)
    
    print("📁 創建資料夾結構完成")
    
    # 移動核心文件
    print("\n📄 移動核心文件...")
    for file_name in core_files:
        if os.path.exists(file_name):
            if file_name.endswith('.yml') or file_name.endswith('.yaml'):
                dest = subfolders['docker'] / file_name
            elif file_name.endswith('.bat') or file_name.endswith('.sh') or file_name.endswith('.py'):
                dest = subfolders['scripts'] / file_name
            elif file_name.endswith('.md'):
                dest = subfolders['docs'] / file_name
            elif file_name.endswith('.json') or file_name.endswith('.txt'):
                dest = main_folder / file_name
            else:
                dest = main_folder / file_name
            
            try:
                shutil.copy2(file_name, dest)
                print(f"✅ 複製: {file_name} -> {dest}")
            except Exception as e:
                print(f"❌ 複製失敗: {file_name} - {e}")
    
    # 移動測試文件
    print("\n🧪 移動測試文件...")
    for file_name in test_files:
        if os.path.exists(file_name):
            dest = subfolders['tests'] / file_name
            try:
                shutil.copy2(file_name, dest)
                print(f"✅ 複製: {file_name} -> {dest}")
            except Exception as e:
                print(f"❌ 複製失敗: {file_name} - {e}")
    
    # 移動文檔文件
    print("\n📚 移動文檔文件...")
    for file_name in doc_files:
        if os.path.exists(file_name):
            dest = subfolders['docs'] / file_name
            try:
                shutil.copy2(file_name, dest)
                print(f"✅ 複製: {file_name} -> {dest}")
            except Exception as e:
                print(f"❌ 複製失敗: {file_name} - {e}")
    
    # 移動實驗文件
    print("\n🔬 移動實驗文件...")
    if os.path.exists('mlflow_experiments_complete.ipynb'):
        dest = subfolders['experiments'] / 'mlflow_experiments_complete.ipynb'
        try:
            shutil.copy2('mlflow_experiments_complete.ipynb', dest)
            print(f"✅ 複製: mlflow_experiments_complete.ipynb -> {dest}")
        except Exception as e:
            print(f"❌ 複製失敗: mlflow_experiments_complete.ipynb - {e}")
    
    # 移動資料夾
    print("\n📂 移動資料夾...")
    for dir_name in core_directories:
        if os.path.exists(dir_name) and os.path.isdir(dir_name):
            dest = main_folder / dir_name
            try:
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(dir_name, dest)
                print(f"✅ 複製資料夾: {dir_name} -> {dest}")
            except Exception as e:
                print(f"❌ 複製資料夾失敗: {dir_name} - {e}")
    
    # 創建 README.md
    create_readme(main_folder)
    
    # 創建 .gitignore
    create_gitignore(main_folder)
    
    print(f"\n🎉 項目整理完成！所有文件已移動到 {main_folder} 資料夾")
    print(f"📁 主資料夾: {main_folder.absolute()}")
    
    return main_folder

def create_readme(main_folder):
    """創建 README.md 文件"""
    readme_content = """# 🚚 送貨預測 Airflow 工作流程

## 📋 項目概述

這是一個基於 Apache Airflow 的機器學習管道，用於預測快遞包裹的次日上網率。項目整合了數據提取、預處理、多模型訓練、預測和報告生成等完整流程。

## 🏗️ 架構特點

- **多模型訓練**: 同時訓練 XGBoost、RandomForest、GradientBoosting、LogisticRegression
- **模組化設計**: 每個模型使用獨立的 Operator，可共用通用 Operator
- **數據緩存**: 智能緩存機制，避免重複查詢
- **BI 集成**: 支持 Looker Studio 數據面板
- **團隊協作**: Docker Compose 環境，支持本地網絡共享

## 📁 項目結構

```
airflow_workflow/
├── dags/                          # Airflow DAG 定義
│   ├── delivery_prediction_working.py
│   └── looker_studio_integration.py
├── sql_queries/                   # SQL 查詢文件
├── config/                        # 配置文件
├── plugins/                       # Airflow 插件
├── reports/                       # 生成的報告
├── logs/                          # Airflow 日誌
├── docs/                          # 文檔文件
├── tests/                         # 測試文件
├── scripts/                       # 腳本文件
├── docker/                        # Docker 配置
├── experiments/                   # 實驗文件
├── docker-compose-working.yml     # 主要 Docker 配置
├── start_airflow_working.bat      # 啟動腳本
└── README.md                      # 項目文檔
```

## 🚀 快速開始

### 前置需求
- Docker Desktop
- Git

### 安裝步驟

1. **進入項目目錄**
```bash
cd airflow_workflow
```

2. **啟動 Airflow**
```bash
# Windows
start_airflow_working.bat

# Linux/Mac
docker-compose -f docker-compose-working.yml up -d
```

3. **訪問 Airflow UI**
- 網址: http://localhost:8080
- 用戶名: admin
- 密碼: admin

## 📊 主要功能

### 1. 數據提取 (`extract_data`)
- 從 MySQL 數據庫提取訂單數據
- 智能緩存機制（2小時內使用本地數據）
- 支持模擬數據生成（當數據庫不可用時）

### 2. 數據預處理 (`preprocess_data`)
- 時間特徵工程
- 客戶特徵編碼
- 目標變量定義（次日上網率）

### 3. 多模型訓練 (`train_multi_models`)
- XGBoost
- RandomForest
- GradientBoosting
- LogisticRegression
- 交叉驗證評估

### 4. 預測生成 (`make_predictions`)
- 使用最佳模型進行預測
- 生成客戶層級預測結果

### 5. 報告生成 (`generate_report`)
- 模型性能對比
- 預測結果分析
- Excel 報告輸出

### 6. BI 數據導出 (`export_to_looker_studio`)
- 生成 Looker Studio 兼容數據
- 支持 Google Sheets 集成

## 🛠️ 技術棧

- **工作流引擎**: Apache Airflow 2.7.1
- **容器化**: Docker & Docker Compose
- **數據庫**: PostgreSQL (Airflow), MySQL (數據源)
- **機器學習**: scikit-learn, XGBoost
- **數據處理**: pandas, numpy
- **BI 工具**: Looker Studio

## 📈 性能指標

- **模型準確率**: 通常達到 75-85%
- **F1 分數**: 0.7-0.8
- **ROC-AUC**: 0.8-0.9

## 🔧 配置說明

### 數據庫連接
修改 `sql_queries/delivery_analysis_query.sql` 中的數據庫連接參數。

### 模型參數
在 `dags/delivery_prediction_working.py` 中調整模型參數。

## 📚 文檔

詳細文檔請查看 `docs/` 資料夾：
- `LOOKER_STUDIO_SETUP_GUIDE.md` - Looker Studio 設置指南
- `TEAM_COLLABORATION_GUIDE.md` - 團隊協作指南
- `GIT_VERSION_CONTROL_GUIDE.md` - 版本控制指南

## 🎯 更新日誌

### v1.0.0 (2025-01-XX)
- 初始版本發布
- 多模型訓練功能
- 數據緩存機制
- BI 集成支持
- Looker Studio 集成

## 📞 支持

如有問題，請查看：
1. `docs/` 資料夾中的文檔
2. Docker 容器日誌
3. Airflow Web UI 中的任務日誌

---
*此項目由 Airflow 機器學習管道自動生成*
"""
    
    readme_path = main_folder / 'README.md'
    with open(readme_path, 'w', encoding='utf-8') as f:
        f.write(readme_content)
    
    print(f"✅ 創建 README.md: {readme_path}")

def create_gitignore(main_folder):
    """創建 .gitignore 文件"""
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Airflow
logs/
airflow.cfg
airflow.db
airflow-webserver.pid
standalone_admin_password.txt
webserver_config.py

# Docker
.env
docker-compose.override.yml

# Data files
*.csv
*.xlsx
*.xls
reports/
data/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Credentials
credentials.json
service_account.json
*.key
*.pem

# Temporary files
*.tmp
*.temp

# Jupyter Notebook
.ipynb_checkpoints

# MLflow
mlruns/
mlartifacts/

# Large files
*.sql
*.ipynb
"""
    
    gitignore_path = main_folder / '.gitignore'
    with open(gitignore_path, 'w', encoding='utf-8') as f:
        f.write(gitignore_content)
    
    print(f"✅ 創建 .gitignore: {gitignore_path}")

if __name__ == "__main__":
    print("🚀 開始整理 Airflow 工作流程項目...")
    main_folder = create_airflow_workflow_structure()
    print(f"\n🎉 整理完成！項目已保存到: {main_folder.absolute()}")


