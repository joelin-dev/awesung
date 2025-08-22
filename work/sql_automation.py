# ========== SQL查詢自動化系統 ==========

import pandas as pd
import pyodbc
import sqlalchemy
from datetime import datetime, timedelta
import logging
import schedule
import time
import json
import os
from typing import Dict, List, Optional
import warnings
warnings.filterwarnings('ignore')

class SQLAutomation:
    def __init__(self, config_file: str = 'sql_config.json'):
        """
        初始化SQL自動化系統
        """
        self.config = self.load_config(config_file)
        self.connection = None
        self.setup_logging()
        
    def load_config(self, config_file: str) -> Dict:
        """載入配置文件"""
        if os.path.exists(config_file):
            with open(config_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            # 創建默認配置
            default_config = {
                "database": {
                    "server": "your_server",
                    "database": "your_database",
                    "username": "your_username",
                    "password": "your_password",
                    "driver": "ODBC Driver 17 for SQL Server"
                },
                "queries": {
                    "main_query": {
                        "name": "主要數據查詢",
                        "sql": """
                        SELECT 
                            o.order_id,
                            o.customer_id,
                            o.order_date,
                            o.total_amount,
                            o.box_count,
                            o.weight,
                            o.volume,
                            o.payment_time,
                            o.next_day_online,
                            c.customer_name,
                            c.customer_type,
                            c.region
                        FROM orders_table o
                        LEFT JOIN customers_table c ON o.customer_id = c.customer_id
                        WHERE o.order_date >= ?
                        AND o.order_date <= ?
                        AND o.status = 'active'
                        ORDER BY o.order_date DESC
                        """,
                        "params": ["start_date", "end_date"],
                        "schedule": "daily",
                        "time": "06:00"
                    },
                    "customer_stats": {
                        "name": "客戶統計查詢",
                        "sql": """
                        SELECT 
                            customer_id,
                            customer_name,
                            COUNT(*) as total_orders,
                            AVG(total_amount) as avg_order_value,
                            MAX(order_date) as last_order_date
                        FROM orders_table o
                        LEFT JOIN customers_table c ON o.customer_id = c.customer_id
                        WHERE o.order_date >= DATEADD(day, -30, GETDATE())
                        GROUP BY customer_id, customer_name
                        ORDER BY total_orders DESC
                        """,
                        "params": [],
                        "schedule": "weekly",
                        "time": "monday 07:00"
                    }
                },
                "output": {
                    "data_folder": "data",
                    "backup_folder": "backup",
                    "file_format": "parquet",
                    "compression": "gzip"
                },
                "monitoring": {
                    "log_file": "sql_automation.log",
                    "error_threshold": 3,
                    "performance_threshold": 300  # 秒
                }
            }
            
            with open(config_file, 'w', encoding='utf-8') as f:
                json.dump(default_config, f, indent=4, ensure_ascii=False)
            
            print(f"✅ 已創建配置文件: {config_file}")
            print("⚠️ 請修改配置文件中的數據庫連接信息")
            return default_config
    
    def setup_logging(self):
        """設置日誌系統"""
        log_file = self.config['monitoring']['log_file']
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file, encoding='utf-8'),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
    
    def create_connection(self) -> bool:
        """建立數據庫連接"""
        try:
            db_config = self.config['database']
            
            # 使用pyodbc連接
            connection_string = (
                f"DRIVER={{{db_config['driver']}}};"
                f"SERVER={db_config['server']};"
                f"DATABASE={db_config['database']};"
                f"UID={db_config['username']};"
                f"PWD={db_config['password']};"
                "Trusted_Connection=yes;"
            )
            
            self.connection = pyodbc.connect(connection_string)
            self.logger.info("✅ 數據庫連接成功")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ 數據庫連接失敗: {e}")
            return False
    
    def execute_query(self, query_name: str, params: Dict = None) -> Optional[pd.DataFrame]:
        """執行SQL查詢"""
        try:
            if not self.connection:
                if not self.create_connection():
                    return None
            
            query_config = self.config['queries'][query_name]
            sql = query_config['sql']
            
            # 處理參數
            if params:
                # 替換參數佔位符
                for key, value in params.items():
                    sql = sql.replace(f"?", f"'{value}'")
            
            self.logger.info(f"🔍 執行查詢: {query_config['name']}")
            start_time = time.time()
            
            # 執行查詢
            df = pd.read_sql(sql, self.connection)
            
            execution_time = time.time() - start_time
            self.logger.info(f"✅ 查詢完成，耗時: {execution_time:.2f}秒，返回: {len(df)}行")
            
            # 檢查性能
            if execution_time > self.config['monitoring']['performance_threshold']:
                self.logger.warning(f"⚠️ 查詢執行時間過長: {execution_time:.2f}秒")
            
            return df
            
        except Exception as e:
            self.logger.error(f"❌ 查詢執行失敗: {e}")
            return None
    
    def save_data(self, df: pd.DataFrame, query_name: str) -> bool:
        """保存數據到文件"""
        try:
            output_config = self.config['output']
            data_folder = output_config['data_folder']
            file_format = output_config['file_format']
            compression = output_config['compression']
            
            # 創建數據文件夾
            os.makedirs(data_folder, exist_ok=True)
            
            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{query_name}_{timestamp}.{file_format}"
            filepath = os.path.join(data_folder, filename)
            
            # 保存數據
            if file_format == 'parquet':
                df.to_parquet(filepath, compression=compression, index=False)
            elif file_format == 'csv':
                df.to_csv(filepath, index=False, encoding='utf-8-sig')
            elif file_format == 'excel':
                df.to_excel(filepath, index=False)
            
            self.logger.info(f"💾 數據已保存: {filepath}")
            
            # 創建備份
            self.create_backup(filepath, query_name)
            
            return True
            
        except Exception as e:
            self.logger.error(f"❌ 數據保存失敗: {e}")
            return False
    
    def create_backup(self, filepath: str, query_name: str):
        """創建數據備份"""
        try:
            backup_folder = self.config['output']['backup_folder']
            os.makedirs(backup_folder, exist_ok=True)
            
            # 保留最近7天的備份
            backup_path = os.path.join(backup_folder, f"{query_name}_backup")
            os.makedirs(backup_path, exist_ok=True)
            
            # 複製文件到備份目錄
            import shutil
            backup_file = os.path.join(backup_path, os.path.basename(filepath))
            shutil.copy2(filepath, backup_file)
            
            # 清理舊備份
            self.cleanup_old_backups(backup_path, days=7)
            
        except Exception as e:
            self.logger.warning(f"⚠️ 備份創建失敗: {e}")
    
    def cleanup_old_backups(self, backup_path: str, days: int = 7):
        """清理舊備份文件"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            for filename in os.listdir(backup_path):
                filepath = os.path.join(backup_path, filename)
                file_time = datetime.fromtimestamp(os.path.getctime(filepath))
                
                if file_time < cutoff_date:
                    os.remove(filepath)
                    self.logger.info(f"🗑️ 已刪除舊備份: {filename}")
                    
        except Exception as e:
            self.logger.warning(f"⚠️ 清理舊備份失敗: {e}")
    
    def run_scheduled_query(self, query_name: str):
        """執行預定查詢"""
        try:
            query_config = self.config['queries'][query_name]
            
            # 設置默認參數
            params = {}
            if 'start_date' in query_config['params']:
                params['start_date'] = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            if 'end_date' in query_config['params']:
                params['end_date'] = datetime.now().strftime('%Y-%m-%d')
            
            # 執行查詢
            df = self.execute_query(query_name, params)
            
            if df is not None and not df.empty:
                # 保存數據
                if self.save_data(df, query_name):
                    self.logger.info(f"✅ 預定查詢完成: {query_config['name']}")
                else:
                    self.logger.error(f"❌ 數據保存失敗: {query_config['name']}")
            else:
                self.logger.warning(f"⚠️ 查詢返回空數據: {query_config['name']}")
                
        except Exception as e:
            self.logger.error(f"❌ 預定查詢執行失敗: {e}")
    
    def setup_scheduler(self):
        """設置定時任務"""
        for query_name, query_config in self.config['queries'].items():
            schedule_type = query_config['schedule']
            schedule_time = query_config['time']
            
            if schedule_type == 'daily':
                schedule.every().day.at(schedule_time).do(self.run_scheduled_query, query_name)
                self.logger.info(f"📅 設置每日任務: {query_config['name']} at {schedule_time}")
            elif schedule_type == 'weekly':
                day, time = schedule_time.split()
                if day == 'monday':
                    schedule.every().monday.at(time).do(self.run_scheduled_query, query_name)
                elif day == 'tuesday':
                    schedule.every().tuesday.at(time).do(self.run_scheduled_query, query_name)
                # ... 其他星期
                self.logger.info(f"📅 設置每週任務: {query_config['name']} on {day} at {time}")
    
    def start_scheduler(self):
        """啟動定時任務"""
        self.logger.info("🚀 啟動SQL自動化調度器")
        self.setup_scheduler()
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # 每分鐘檢查一次
    
    def get_data_quality_report(self, df: pd.DataFrame) -> Dict:
        """生成數據質量報告"""
        report = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'missing_values': df.isnull().sum().to_dict(),
            'data_types': df.dtypes.to_dict(),
            'duplicate_rows': df.duplicated().sum(),
            'memory_usage': df.memory_usage(deep=True).sum() / 1024 / 1024  # MB
        }
        
        # 數值列統計
        numeric_cols = df.select_dtypes(include=['number']).columns
        if len(numeric_cols) > 0:
            report['numeric_stats'] = df[numeric_cols].describe().to_dict()
        
        return report
    
    def monitor_performance(self):
        """監控系統性能"""
        try:
            # 檢查數據庫連接
            if self.connection:
                cursor = self.connection.cursor()
                cursor.execute("SELECT @@VERSION")
                version = cursor.fetchone()
                self.logger.info(f"📊 數據庫版本: {version[0]}")
            
            # 檢查磁盤空間
            data_folder = self.config['output']['data_folder']
            if os.path.exists(data_folder):
                total_size = sum(os.path.getsize(os.path.join(data_folder, f)) 
                               for f in os.listdir(data_folder))
                self.logger.info(f"📊 數據文件夾大小: {total_size / 1024 / 1024:.2f} MB")
            
        except Exception as e:
            self.logger.error(f"❌ 性能監控失敗: {e}")

# ========== 使用示例 ==========

def main():
    """主函數"""
    print("🎯 SQL自動化系統啟動")
    
    # 初始化系統
    sql_auto = SQLAutomation()
    
    # 測試連接
    if sql_auto.create_connection():
        print("✅ 數據庫連接測試成功")
        
        # 執行測試查詢
        df = sql_auto.execute_query('main_query', {
            'start_date': '2024-01-01',
            'end_date': '2024-12-31'
        })
        
        if df is not None:
            print(f"📊 查詢結果: {len(df)}行數據")
            
            # 生成數據質量報告
            quality_report = sql_auto.get_data_quality_report(df)
            print("📋 數據質量報告:")
            print(f"  總行數: {quality_report['total_rows']}")
            print(f"  總列數: {quality_report['total_columns']}")
            print(f"  重複行: {quality_report['duplicate_rows']}")
            print(f"  內存使用: {quality_report['memory_usage']:.2f} MB")
            
            # 保存數據
            sql_auto.save_data(df, 'test_query')
        
        # 啟動定時任務
        print("🚀 啟動定時任務...")
        sql_auto.start_scheduler()
    else:
        print("❌ 無法連接到數據庫，請檢查配置")

if __name__ == "__main__":
    main() 