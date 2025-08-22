import sqlite3
import pandas as pd
import os
from sqlalchemy import create_engine, text

class XmilesSQLRunner:
    def __init__(self, db_path):
        self.db_path = db_path
        self.engine = None
    
    def connect(self):
        """連接到 SQLite 數據庫"""
        try:
            if not os.path.exists(self.db_path):
                print(f"⚠️ 數據庫文件不存在: {self.db_path}")
                print("請確認數據庫文件路徑是否正確")
                return False
            
            self.engine = create_engine(f'sqlite:///{self.db_path}')
            
            # 測試連接
            with self.engine.connect() as conn:
                result = conn.execute(text("SELECT 1"))
                print(f"✅ 成功連接到 SQLite 數據庫: {self.db_path}")
                return True
                
        except Exception as e:
            print(f"❌ 連接失敗: {e}")
            return False
    
    def convert_mysql_to_sqlite(self, sql_content):
        """將 MySQL 語法轉換為 SQLite 語法"""
        # 替換 MySQL 特有的函數
        sqlite_sql = sql_content
        
        # 替換 CONVERT_TZ 函數 (SQLite 不支持)
        sqlite_sql = sqlite_sql.replace("CONVERT_TZ(", "datetime(")
        sqlite_sql = sqlite_sql.replace("+08:00", "+08:00")
        
        # 替換 DATE_FORMAT 函數
        sqlite_sql = sqlite_sql.replace("DATE_FORMAT(", "strftime('%Y/%m/%d', ")
        sqlite_sql = sqlite_sql.replace("'%Y/%m/%d'", "'%Y/%m/%d'")
        sqlite_sql = sqlite_sql.replace("'%Y-%m-%d'", "'%Y-%m-%d'")
        sqlite_sql = sqlite_sql.replace("'%m-%d'", "'%m-%d'")
        
        # 替換 TIMESTAMPDIFF
        sqlite_sql = sqlite_sql.replace("TIMESTAMPDIFF(HOUR, ", "ROUND((julianday(")
        sqlite_sql = sqlite_sql.replace("TIMESTAMPDIFF(MINUTE, ", "ROUND((julianday(")
        sqlite_sql = sqlite_sql.replace(", ", ") - julianday(")
        sqlite_sql = sqlite_sql.replace(") AS ", ")) * 24 * 60) AS ")
        
        # 替換 CURRENT_DATE()
        sqlite_sql = sqlite_sql.replace("CURRENT_DATE()", "date('now')")
        
        # 替換 NOW()
        sqlite_sql = sqlite_sql.replace("NOW()", "datetime('now')")
        
        # 替換 WEEKDAY
        sqlite_sql = sqlite_sql.replace("WEEKDAY(", "strftime('%w', ")
        
        # 替換 DATEDIFF
        sqlite_sql = sqlite_sql.replace("DATEDIFF(DATE(", "julianday(date(")
        sqlite_sql = sqlite_sql.replace("), DATE(", ")) - julianday(date(")
        sqlite_sql = sqlite_sql.replace("))", "))")
        
        # 替換 DATE_SUB
        sqlite_sql = sqlite_sql.replace("DATE_SUB(", "date(")
        sqlite_sql = sqlite_sql.replace(", INTERVAL ", ", '-")
        sqlite_sql = sqlite_sql.replace(" DAY)", " days')")
        sqlite_sql = sqlite_sql.replace(" HOUR)", " hours')")
        sqlite_sql = sqlite_sql.replace(" MINUTE)", " minutes')")
        
        # 替換 DATE_ADD
        sqlite_sql = sqlite_sql.replace("DATE_ADD(", "date(")
        sqlite_sql = sqlite_sql.replace(", INTERVAL ", ", '+")
        sqlite_sql = sqlite_sql.replace(" DAY)", " days')")
        
        # 替換 IFNULL
        sqlite_sql = sqlite_sql.replace("IFNULL(", "COALESCE(")
        
        # 替換 IF
        sqlite_sql = sqlite_sql.replace("IF(", "CASE WHEN ")
        sqlite_sql = sqlite_sql.replace(", ", " THEN ")
        sqlite_sql = sqlite_sql.replace(", ", " ELSE ")
        sqlite_sql = sqlite_sql.replace(")", " END")
        
        # 替換 TIMESTAMP
        sqlite_sql = sqlite_sql.replace("TIMESTAMP(", "datetime(")
        
        # 替換 TIME
        sqlite_sql = sqlite_sql.replace("TIME(", "time(")
        
        # 替換 DATE
        sqlite_sql = sqlite_sql.replace("DATE(", "date(")
        
        # 替換 GREATEST
        sqlite_sql = sqlite_sql.replace("GREATEST(", "MAX(")
        
        # 替換 LENGTH
        sqlite_sql = sqlite_sql.replace("LENGTH(", "length(")
        
        # 替換 LEFT
        sqlite_sql = sqlite_sql.replace("LEFT(", "substr(")
        sqlite_sql = sqlite_sql.replace(", LENGTH(", ", 1, length(")
        
        # 替換 SUBSTRING_INDEX
        sqlite_sql = sqlite_sql.replace("SUBSTRING_INDEX(", "substr(")
        sqlite_sql = sqlite_sql.replace(", '-', 1)", ", 1, instr(")
        sqlite_sql = sqlite_sql.replace(", '-', 1)", ", '-') - 1)")
        
        # 替換 CONCAT
        sqlite_sql = sqlite_sql.replace("CONCAT(", "(")
        sqlite_sql = sqlite_sql.replace(", '')", " || '')")
        
        # 替換 CAST
        sqlite_sql = sqlite_sql.replace("CAST(", "CAST(")
        sqlite_sql = sqlite_sql.replace("AS CHAR)", "AS TEXT)")
        
        # 替換 UPPER
        sqlite_sql = sqlite_sql.replace("UPPER(", "upper(")
        
        return sqlite_sql
    
    def execute_sql_file(self, sql_file_path):
        """執行 SQL 文件"""
        try:
            # 讀取 SQL 文件
            with open(sql_file_path, 'r', encoding='utf-8') as f:
                mysql_sql = f.read()
            
            print("📖 讀取 SQL 文件成功")
            
            # 轉換為 SQLite 語法
            sqlite_sql = self.convert_mysql_to_sqlite(mysql_sql)
            
            print("🔄 轉換為 SQLite 語法完成")
            
            # 執行查詢
            with self.engine.connect() as conn:
                result = conn.execute(text(sqlite_sql))
                df = pd.DataFrame(result.fetchall(), columns=result.keys())
                print(f"✅ 查詢成功，返回 {len(df)} 行數據")
                return df
                
        except Exception as e:
            print(f"❌ 執行失敗: {e}")
            return None
    
    def close(self):
        """關閉連接"""
        if self.engine:
            self.engine.dispose()
            print("✅ 數據庫連接已關閉")

def main():
    """主函數"""
    print("🚀 開始運行 Xmiles SQL 查詢...")
    
    # 設置數據庫路徑
    db_path = input("請輸入 SQLite 數據庫文件路徑 (例如: data.db): ").strip()
    
    if not db_path:
        db_path = "data.db"  # 默認路徑
    
    # 創建運行器
    runner = XmilesSQLRunner(db_path)
    
    # 連接數據庫
    if not runner.connect():
        return
    
    # 執行 SQL 查詢
    df = runner.execute_sql_file('xmiles.sql')
    
    if df is not None:
        print(f"\n📊 數據預覽:")
        print(df.head())
        print(f"\n📈 數據形狀: {df.shape}")
        print(f"\n📋 列名: {list(df.columns)}")
        
        # 保存結果
        output_file = "xmiles_result.xlsx"
        df.to_excel(output_file, index=False)
        print(f"\n💾 結果已保存到: {output_file}")
    
    # 關閉連接
    runner.close()

if __name__ == "__main__":
    main() 