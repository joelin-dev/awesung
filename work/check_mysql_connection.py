#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MySQL連接檢查腳本
檢查MySQL服務、資料庫、表和權限
"""

import os
import sys
from dotenv import load_dotenv
import sqlalchemy
from sqlalchemy import create_engine, text
import pandas as pd

def check_mysql_connection():
    """檢查MySQL連接"""
    print("🔍 開始檢查MySQL連接...")
    
    # 載入環境變數
    load_dotenv()
    
    # 獲取資料庫配置
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'database': os.getenv('DB_NAME', 'delivery_db'),
        'username': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', 'password')
    }
    
    print(f"📋 資料庫配置:")
    print(f"  主機: {db_config['host']}")
    print(f"  端口: {db_config['port']}")
    print(f"  資料庫: {db_config['database']}")
    print(f"  用戶: {db_config['username']}")
    print(f"  密碼: {'*' * len(db_config['password']) if db_config['password'] else '未設置'}")
    
    try:
        # 1. 檢查基本連接（不指定資料庫）
        print("\n1️⃣ 檢查MySQL服務連接...")
        basic_connection_string = f"mysql+pymysql://{db_config['username']}:{db_config['password']}@{db_config['host']}:{db_config['port']}"
        basic_engine = create_engine(basic_connection_string)
        
        with basic_engine.connect() as conn:
            result = conn.execute(text("SELECT VERSION() as version"))
            version = result.fetchone()[0]
            print(f"   ✅ MySQL服務連接成功")
            print(f"   📊 MySQL版本: {version}")
        
        # 2. 檢查資料庫是否存在
        print("\n2️⃣ 檢查資料庫是否存在...")
        with basic_engine.connect() as conn:
            result = conn.execute(text(f"SHOW DATABASES LIKE '{db_config['database']}'"))
            db_exists = result.fetchone()
            
            if db_exists:
                print(f"   ✅ 資料庫 '{db_config['database']}' 存在")
            else:
                print(f"   ❌ 資料庫 '{db_config['database']}' 不存在")
                print(f"   💡 需要創建資料庫: CREATE DATABASE {db_config['database']};")
                return False
        
        # 3. 連接到指定資料庫
        print("\n3️⃣ 連接到指定資料庫...")
        connection_string = f"mysql+pymysql://{db_config['username']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['database']}"
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            print(f"   ✅ 成功連接到資料庫 '{db_config['database']}'")
        
        # 4. 檢查orders表是否存在
        print("\n4️⃣ 檢查orders表是否存在...")
        with engine.connect() as conn:
            result = conn.execute(text("SHOW TABLES LIKE 'orders'"))
            table_exists = result.fetchone()
            
            if table_exists:
                print(f"   ✅ 表 'orders' 存在")
                
                # 檢查表結構
                result = conn.execute(text("DESCRIBE orders"))
                columns = result.fetchall()
                print(f"   📋 表結構 ({len(columns)} 列):")
                for col in columns:
                    print(f"     - {col[0]} ({col[1]})")
                
                # 檢查記錄數
                result = conn.execute(text("SELECT COUNT(*) as count FROM orders"))
                count = result.fetchone()[0]
                print(f"   📊 記錄數: {count}")
                
            else:
                print(f"   ❌ 表 'orders' 不存在")
                print(f"   💡 需要創建orders表")
                return False
        
        # 5. 檢查用戶權限
        print("\n5️⃣ 檢查用戶權限...")
        with basic_engine.connect() as conn:
            result = conn.execute(text(f"SHOW GRANTS FOR '{db_config['username']}'@'{db_config['host']}'"))
            grants = result.fetchall()
            
            print(f"   📋 用戶權限:")
            for grant in grants:
                print(f"     - {grant[0]}")
            
            # 檢查是否有SELECT權限
            has_select = any('SELECT' in str(grant) for grant in grants)
            if has_select:
                print(f"   ✅ 有SELECT權限")
            else:
                print(f"   ⚠️  可能缺少SELECT權限")
        
        # 6. 測試查詢
        print("\n6️⃣ 測試基本查詢...")
        with engine.connect() as conn:
            # 測試簡單查詢
            result = conn.execute(text("SELECT COUNT(*) as total FROM orders LIMIT 1"))
            total = result.fetchone()[0]
            print(f"   ✅ 查詢測試成功，總記錄數: {total}")
            
            # 測試日期查詢
            result = conn.execute(text("SELECT MIN(pay_time) as min_date, MAX(pay_time) as max_date FROM orders"))
            date_range = result.fetchone()
            print(f"   📅 日期範圍: {date_range[0]} 到 {date_range[1]}")
        
        print("\n🎉 所有檢查完成！MySQL資料庫狀態正常")
        return True
        
    except Exception as e:
        print(f"\n❌ 檢查失敗: {e}")
        print(f"🔧 錯誤類型: {type(e).__name__}")
        
        # 提供解決方案
        if "Access denied" in str(e):
            print("\n💡 解決方案:")
            print("   1. 檢查用戶名和密碼是否正確")
            print("   2. 確認用戶是否有連接權限")
            print("   3. 嘗試使用root用戶連接")
        elif "Can't connect" in str(e):
            print("\n💡 解決方案:")
            print("   1. 確認MySQL服務正在運行")
            print("   2. 檢查主機和端口是否正確")
            print("   3. 檢查防火牆設置")
        elif "Unknown database" in str(e):
            print("\n💡 解決方案:")
            print("   1. 創建資料庫: CREATE DATABASE delivery_db;")
            print("   2. 確認資料庫名稱是否正確")
        
        return False

def create_sample_data():
    """創建示例數據（如果需要）"""
    print("\n🔧 創建示例數據...")
    
    load_dotenv()
    db_config = {
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', 3306)),
        'database': os.getenv('DB_NAME', 'delivery_db'),
        'username': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', 'password')
    }
    
    try:
        connection_string = f"mysql+pymysql://{db_config['username']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['database']}"
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            # 創建orders表
            create_table_sql = """
            CREATE TABLE IF NOT EXISTS orders (
                order_id INT PRIMARY KEY AUTO_INCREMENT,
                customer_id VARCHAR(100),
                shipper_name VARCHAR(200),
                shipper_address1 TEXT,
                shipper_state_or_province VARCHAR(50),
                package_type VARCHAR(50),
                box_count INT,
                total_price DECIMAL(10,2),
                insurance_value DECIMAL(10,2),
                declared_value DECIMAL(10,2),
                box_weight DECIMAL(10,2),
                box_volume_cbft DECIMAL(10,2),
                pay_time DATETIME,
                online_time_local DATETIME,
                online_date DATE,
                pay_time_local DATETIME,
                INDEX idx_pay_time (pay_time),
                INDEX idx_customer_id (customer_id)
            )
            """
            conn.execute(text(create_table_sql))
            conn.commit()
            print("   ✅ orders表創建成功")
            
            # 插入示例數據
            sample_data_sql = """
            INSERT INTO orders (
                customer_id, shipper_name, shipper_address1, shipper_state_or_province,
                package_type, box_count, total_price, insurance_value, declared_value,
                box_weight, box_volume_cbft, pay_time, online_time_local, online_date, pay_time_local
            ) VALUES 
            ('COSTWAY', 'Costway Inc', '123 Main St, New York, NY', 'NY', 'Standard', 2, 150.00, 10.00, 160.00, 25.5, 2.5, '2024-01-15 14:30:00', '2024-01-16 09:15:00', '2024-01-16', '2024-01-15 14:30:00'),
            ('艾威克斯', '艾威克斯公司', '456 Oak Ave, Los Angeles, CA', 'CA', 'Express', 1, 89.99, 5.00, 94.99, 12.3, 1.2, '2024-01-15 10:15:00', '2024-01-15 16:45:00', '2024-01-15', '2024-01-15 10:15:00'),
            ('BG棒谷', 'BG棒谷貿易', '789 Pine Rd, Chicago, IL', 'IL', 'Standard', 3, 299.99, 20.00, 319.99, 45.7, 4.8, '2024-01-15 16:45:00', '2024-01-17 11:30:00', '2024-01-17', '2024-01-15 16:45:00')
            """
            conn.execute(text(sample_data_sql))
            conn.commit()
            print("   ✅ 示例數據插入成功")
            
    except Exception as e:
        print(f"   ❌ 創建示例數據失敗: {e}")

if __name__ == "__main__":
    print("=" * 60)
    print("🔍 MySQL資料庫狀態檢查")
    print("=" * 60)
    
    # 檢查連接
    success = check_mysql_connection()
    
    if not success:
        print("\n" + "=" * 60)
        print("❌ 檢查失敗，可能需要設置資料庫")
        print("💡 是否要創建示例數據？(y/n): ", end="")
        
        # 這裡可以手動輸入，或者直接創建
        create_sample_data()
    
    print("\n" + "=" * 60)
    print("✅ 檢查完成")
    print("=" * 60) 