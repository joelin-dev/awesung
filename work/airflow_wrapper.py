#!/usr/bin/env python3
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