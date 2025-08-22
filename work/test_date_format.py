#!/usr/bin/env python3
"""
測試日期格式腳本
檢查數據中的日期格式，確定是否需要使用 dayfirst=True
"""

import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import pymysql

def test_date_formats():
    """測試不同的日期解析方式"""
    
    print("🔍 檢查日期格式...")
    
    # 資料庫連接配置
    db_config = {
        'host': 'rm-wz94hmxo9919c7rc3ko.mysql.rds.aliyuncs.com',
        'port': 3306,
        'user': 'awedata',
        'password': 'A8#b2D!f9K&l',
        'database': 'alpaca'
    }
    
    # 創建資料庫連接
    connection_string = f"mysql+pymysql://{db_config['user']}:{db_config['password']}@{db_config['host']}:{db_config['port']}/{db_config['database']}"
    engine = create_engine(connection_string)
    
    # 簡單查詢，只取幾筆資料來檢查日期格式
    query = """
    SELECT 
        pay_time,
        online_date,
        sign_date,
        DATE_FORMAT(pay_time, '%Y-%m-%d %H:%i:%s') AS pay_time_fmt,
        DATE_FORMAT(online_date, '%Y-%m-%d %H:%i:%s') AS online_date_fmt,
        DATE_FORMAT(sign_date, '%Y-%m-%d %H:%i:%s') AS sign_date_fmt
    FROM alpaca.ord_order t1
    LEFT JOIN alpaca.ord_order_box t3 ON t1.id = t3.order_id
    LEFT JOIN tms_xmiles.tk_track_record xtr ON xtr.track_no = t3.server_no
    WHERE (UPPER(t1.server_no) LIKE 'XM%' OR UPPER(t1.server_no) LIKE 'FA%')
    AND t1.pay_time >= DATE_SUB(CURDATE(), INTERVAL 7 DAY)
    LIMIT 10
    """
    
    try:
        df = pd.read_sql(query, engine)
        print(f"✅ 成功提取 {len(df)} 筆資料")
        
        print("\n📊 原始日期格式檢查:")
        print("=" * 60)
        
        for i, row in df.iterrows():
            print(f"記錄 {i+1}:")
            print(f"  pay_time: {row['pay_time']} (類型: {type(row['pay_time'])})")
            print(f"  online_date: {row['online_date']} (類型: {type(row['online_date'])})")
            print(f"  sign_date: {row['sign_date']} (類型: {type(row['sign_date'])})")
            print(f"  pay_time_fmt: {row['pay_time_fmt']}")
            print(f"  online_date_fmt: {row['online_date_fmt']}")
            print(f"  sign_date_fmt: {row['sign_date_fmt']}")
            print("-" * 40)
        
        # 測試不同的解析方式
        print("\n🧪 測試不同的日期解析方式:")
        print("=" * 60)
        
        # 取第一筆資料進行測試
        test_row = df.iloc[0]
        
        # 測試1: 默認解析
        try:
            test1 = pd.to_datetime(test_row['pay_time'])
            print(f"✅ 默認解析: {test1}")
        except Exception as e:
            print(f"❌ 默認解析失敗: {e}")
        
        # 測試2: dayfirst=True
        try:
            test2 = pd.to_datetime(test_row['pay_time'], dayfirst=True)
            print(f"✅ dayfirst=True: {test2}")
        except Exception as e:
            print(f"❌ dayfirst=True 失敗: {e}")
        
        # 測試3: dayfirst=False
        try:
            test3 = pd.to_datetime(test_row['pay_time'], dayfirst=False)
            print(f"✅ dayfirst=False: {test3}")
        except Exception as e:
            print(f"❌ dayfirst=False 失敗: {e}")
        
        # 測試4: 使用格式化字符串
        try:
            test4 = pd.to_datetime(test_row['pay_time_fmt'])
            print(f"✅ 格式化字符串: {test4}")
        except Exception as e:
            print(f"❌ 格式化字符串失敗: {e}")
        
        print("\n📋 結論:")
        print("=" * 60)
        
        # 檢查日期格式
        if test_row['pay_time_fmt']:
            date_parts = test_row['pay_time_fmt'].split(' ')[0].split('-')
            year, month, day = date_parts[0], date_parts[1], date_parts[2]
            
            print(f"📅 日期格式分析:")
            print(f"  年份: {year}")
            print(f"  月份: {month}")
            print(f"  日期: {day}")
            
            # 判斷是否需要 dayfirst
            if int(day) <= 12 and int(month) > 12:
                print("⚠️  檢測到可能的 DD/MM/YYYY 格式，建議使用 dayfirst=True")
                print("💡 建議: 使用 dayfirst=True")
            else:
                print("✅ 檢測到標準的 YYYY-MM-DD 格式，不需要 dayfirst=True")
                print("💡 建議: 不使用 dayfirst=True")
        
    except Exception as e:
        print(f"❌ 查詢失敗: {e}")
        
        # 創建模擬數據進行測試
        print("\n🔄 創建模擬數據進行測試...")
        
        # 模擬 MySQL 日期格式
        test_dates = [
            '2024-01-15 10:30:00',
            '2024-02-20 14:45:00',
            '2024-03-10 09:15:00'
        ]
        
        print("\n🧪 模擬數據測試:")
        for date_str in test_dates:
            print(f"\n測試日期: {date_str}")
            
            try:
                test1 = pd.to_datetime(date_str)
                print(f"✅ 默認解析: {test1}")
            except Exception as e:
                print(f"❌ 默認解析失敗: {e}")
            
            try:
                test2 = pd.to_datetime(date_str, dayfirst=True)
                print(f"✅ dayfirst=True: {test2}")
            except Exception as e:
                print(f"❌ dayfirst=True 失敗: {e}")
        
        print("\n💡 對於標準的 YYYY-MM-DD 格式，建議不使用 dayfirst=True")

if __name__ == "__main__":
    test_date_formats()


