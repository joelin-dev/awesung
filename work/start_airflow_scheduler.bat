@echo off
echo 啟動 Airflow 調度器...
set AIRFLOW_HOME=C:\awesung\work\airflow
set AIRFLOW__CORE__DAGS_FOLDER=C:\awesung\work
set AIRFLOW__CORE__EXECUTOR=LocalExecutor
set AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=sqlite:///C:\awesung\work\airflow\airflow.db
set AIRFLOW__CORE__LOAD_EXAMPLES=False

airflow scheduler
pause
