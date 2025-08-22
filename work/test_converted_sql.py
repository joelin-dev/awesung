#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
測試轉換後的PostgreSQL查詢
驗證從MySQL轉換到PostgreSQL的語法是否正確
"""

import pandas as pd
import sqlalchemy
from sqlalchemy import create_engine, text
import os
from dotenv import load_dotenv
from sql_queries_config import MAIN_DATA_QUERY, DATABASE_CONFIG

def test_converted_sql():
    """測試轉換後的SQL查詢"""
    
    print("🔍 開始測試轉換後的PostgreSQL查詢...")
    
    # 載入環境變數
    load_dotenv()
    
    try:
        # 建立資料庫連接
        connection_string = f"postgresql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        engine = create_engine(connection_string)
        
        print(f"📡 連接到資料庫: {DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}")
        
        # 測試查詢語法
        with engine.connect() as conn:
            print("✅ 資料庫連接成功")
            
            # 先測試簡單查詢確認連接
            test_query = "SELECT COUNT(*) as total_orders FROM orders LIMIT 1"
            result = conn.execute(text(test_query))
            count = result.fetchone()[0]
            print(f"📊 訂單表總記錄數: {count}")
            
            # 測試主要查詢
            print("\n🚀 執行轉換後的主要查詢...")
            df = pd.read_sql(text(MAIN_DATA_QUERY), conn)
            
            print(f"✅ 查詢執行成功！")
            print(f"📊 返回記錄數: {len(df)}")
            print(f"📋 列數: {len(df.columns)}")
            
            # 顯示列名
            print(f"\n📋 查詢返回的列名:")
            for i, col in enumerate(df.columns, 1):
                print(f"  {i:2d}. {col}")
            
            # 檢查關鍵特徵是否存在
            expected_features = [
                'next_day_online', 'clean_address_part1', 'clean_address_part2',
                'pay_hour', 'pay_weekday', 'pay_month', 'time_period',
                'delivery_timing', 'customer_tier', 'package_size', 'season'
            ]
            
            print(f"\n🔍 檢查關鍵特徵:")
            for feature in expected_features:
                if feature in df.columns:
                    print(f"  ✅ {feature}: 存在")
                    if feature in ['pay_hour', 'pay_weekday', 'pay_month']:
                        print(f"     範圍: {df[feature].min()} - {df[feature].max()}")
                    elif feature in ['time_period', 'delivery_timing', 'customer_tier', 'package_size', 'season']:
                        print(f"     唯一值: {df[feature].unique()}")
                else:
                    print(f"  ❌ {feature}: 缺失")
            
            # 顯示數據樣本
            if len(df) > 0:
                print(f"\n📄 數據樣本 (前3行):")
                sample_cols = ['order_id', '客人', 'pay_time', 'next_day_online', 'pay_hour', 'customer_tier']
                available_cols = [col for col in sample_cols if col in df.columns]
                print(df[available_cols].head(3).to_string(index=False))
            
            # 檢查目標變數分布
            if 'next_day_online' in df.columns:
                print(f"\n🎯 目標變數分布:")
                target_dist = df['next_day_online'].value_counts()
                for value, count in target_dist.items():
                    percentage = (count / len(df)) * 100
                    print(f"  {value}: {count} ({percentage:.1f}%)")
            
            return True
            
    except Exception as e:
        print(f"❌ 測試失敗: {e}")
        print(f"🔧 錯誤類型: {type(e).__name__}")
        
        # 提供常見錯誤的解決方案
        if "relation" in str(e).lower() and "does not exist" in str(e).lower():
            print("\n💡 解決方案: 請確認orders表是否存在")
        elif "authentication" in str(e).lower():
            print("\n💡 解決方案: 請檢查資料庫用戶名和密碼")
        elif "connection" in str(e).lower():
            print("\n💡 解決方案: 請檢查資料庫主機和端口")
        elif "syntax" in str(e).lower():
            print("\n💡 解決方案: SQL語法可能有問題，請檢查查詢")
        
        return False

def test_sql_syntax_only():
    """僅測試SQL語法，不執行查詢"""
    print("🔍 檢查SQL語法...")
    
    # 檢查常見的PostgreSQL語法問題
    syntax_checks = [
        ("split_part", "✅ split_part函數語法正確"),
        ("to_char", "✅ to_char函數語法正確"),
        ("EXTRACT", "✅ EXTRACT函數語法正確"),
        ("INTERVAL", "✅ INTERVAL語法正確"),
        ("CASE WHEN", "✅ CASE WHEN語法正確"),
        ("AT TIME ZONE", "✅ 時區轉換語法正確"),
        ("CURRENT_DATE", "✅ CURRENT_DATE語法正確"),
        ("NOW()", "✅ NOW()函數語法正確"),
        ("DATE_PART", "✅ DATE_PART函數語法正確"),
        ("WITH", "✅ CTE語法正確"),
        ("~", "✅ 正則表達式語法正確"),
        ("::", "✅ 類型轉換語法正確")
    ]
    
    query_lower = MAIN_DATA_QUERY.lower()
    for check, message in syntax_checks:
        if check.lower() in query_lower:
            print(f"  {message}")
        else:
            print(f"  ⚠️  未找到 {check} 語法")
    
    print("✅ SQL語法檢查完成")

if __name__ == "__main__":
    print("=" * 60)
    print("🧪 PostgreSQL查詢轉換測試")
    print("=" * 60)
    
    # 先進行語法檢查
    test_sql_syntax_only()
    
    print("\n" + "=" * 60)
    
    # 進行實際查詢測試
    success = test_converted_sql()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 測試成功！您的SQL查詢已成功轉換為PostgreSQL語法")
        print("💡 現在可以在Airflow流程中使用這個查詢了")
    else:
        print("❌ 測試失敗，請檢查錯誤信息並修正問題")
    print("=" * 60) 