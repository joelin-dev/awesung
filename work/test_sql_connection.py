#!/usr/bin/env python3
"""
SQL連接測試腳本
用於測試資料庫連接和查詢功能
"""

import pandas as pd
from sqlalchemy import create_engine, text
import logging
import sys
import os

# 添加當前目錄到Python路徑
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from sql_queries_config import DATABASE_CONFIG, QUERY_CONFIG
except ImportError:
    print("❌ 無法導入 sql_queries_config.py")
    print("請確保該文件存在且配置正確")
    sys.exit(1)

# 設置日誌
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_database_connection():
    """測試資料庫連接"""
    try:
        logger.info("🔍 開始測試資料庫連接...")
        
        # 創建連接字符串
        connection_string = f"postgresql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        
        logger.info(f"📡 連接字符串: postgresql://{DATABASE_CONFIG['username']}:***@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}")
        
        # 創建引擎
        engine = create_engine(connection_string)
        
        # 測試連接
        with engine.connect() as conn:
            # 測試基本連接
            result = conn.execute(text("SELECT 1 as test"))
            test_value = result.fetchone()[0]
            
            if test_value == 1:
                logger.info("✅ 資料庫連接成功")
            else:
                logger.error("❌ 連接測試失敗")
                return False
            
            # 測試PostgreSQL版本
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            logger.info(f"📊 PostgreSQL版本: {version}")
            
            return True
            
    except Exception as e:
        logger.error(f"❌ 資料庫連接失敗: {e}")
        return False

def test_main_data_query():
    """測試主要數據查詢"""
    try:
        logger.info("🔍 測試主要數據查詢...")
        
        connection_string = f"postgresql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            # 執行主要查詢
            df = pd.read_sql(text(QUERY_CONFIG['main_data']['query']), conn)
            
            logger.info(f"✅ 主要查詢成功，返回 {len(df)} 條記錄")
            logger.info(f"📊 數據形狀: {df.shape}")
            logger.info(f"📊 列名: {list(df.columns)}")
            
            # 檢查預期的列是否存在
            expected_columns = QUERY_CONFIG['main_data']['expected_columns']
            missing_columns = [col for col in expected_columns if col not in df.columns]
            
            if missing_columns:
                logger.warning(f"⚠️ 缺少預期列: {missing_columns}")
            else:
                logger.info("✅ 所有預期列都存在")
            
            # 顯示數據摘要
            if len(df) > 0:
                if 'pay_time' in df.columns:
                    logger.info(f"📅 數據範圍: {df['pay_time'].min()} 到 {df['pay_time'].max()}")
                
                if 'next_day_online' in df.columns:
                    target_dist = df['next_day_online'].value_counts()
                    logger.info(f"🎯 目標變數分布: {target_dist.to_dict()}")
                
                if '客人' in df.columns:
                    logger.info(f"👥 唯一客戶數: {df['客人'].nunique()}")
            
            return True
            
    except Exception as e:
        logger.error(f"❌ 主要查詢失敗: {e}")
        return False

def test_all_queries():
    """測試所有查詢"""
    try:
        logger.info("🔍 測試所有查詢...")
        
        connection_string = f"postgresql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        engine = create_engine(connection_string)
        
        success_count = 0
        total_count = len(QUERY_CONFIG)
        
        with engine.connect() as conn:
            for query_name, config in QUERY_CONFIG.items():
                logger.info(f"🔍 測試查詢: {query_name} - {config['description']}")
                try:
                    df = pd.read_sql(text(config['query']), conn)
                    logger.info(f"✅ {query_name}: {len(df)} 條記錄")
                    success_count += 1
                    
                    # 檢查預期列
                    if 'expected_columns' in config:
                        expected_columns = config['expected_columns']
                        missing_columns = [col for col in expected_columns if col not in df.columns]
                        if missing_columns:
                            logger.warning(f"⚠️ {query_name} 缺少列: {missing_columns}")
                    
                except Exception as e:
                    logger.error(f"❌ {query_name}: {e}")
        
        logger.info(f"📊 查詢測試結果: {success_count}/{total_count} 成功")
        return success_count == total_count
        
    except Exception as e:
        logger.error(f"❌ 查詢測試失敗: {e}")
        return False

def test_table_structure():
    """測試表結構"""
    try:
        logger.info("🔍 檢查表結構...")
        
        connection_string = f"postgresql://{DATABASE_CONFIG['username']}:{DATABASE_CONFIG['password']}@{DATABASE_CONFIG['host']}:{DATABASE_CONFIG['port']}/{DATABASE_CONFIG['database']}"
        engine = create_engine(connection_string)
        
        with engine.connect() as conn:
            # 檢查orders表是否存在
            result = conn.execute(text("""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_schema = 'public' 
                    AND table_name = 'orders'
                )
            """))
            
            if result.fetchone()[0]:
                logger.info("✅ orders表存在")
                
                # 獲取表結構
                result = conn.execute(text("""
                    SELECT column_name, data_type, is_nullable
                    FROM information_schema.columns 
                    WHERE table_name = 'orders'
                    ORDER BY ordinal_position
                """))
                
                columns = result.fetchall()
                logger.info(f"📊 orders表結構 ({len(columns)} 列):")
                for col in columns:
                    nullable = "NULL" if col[2] == "YES" else "NOT NULL"
                    logger.info(f"   {col[0]}: {col[1]} ({nullable})")
                
                return True
            else:
                logger.error("❌ orders表不存在")
                return False
                
    except Exception as e:
        logger.error(f"❌ 表結構檢查失敗: {e}")
        return False

def main():
    """主函數"""
    print("🧪 SQL連接測試開始")
    print("=" * 50)
    
    # 顯示配置信息
    logger.info("📋 配置信息:")
    logger.info(f"   主機: {DATABASE_CONFIG['host']}")
    logger.info(f"   端口: {DATABASE_CONFIG['port']}")
    logger.info(f"   資料庫: {DATABASE_CONFIG['database']}")
    logger.info(f"   用戶: {DATABASE_CONFIG['username']}")
    logger.info(f"   查詢數量: {len(QUERY_CONFIG)}")
    
    print()
    
    # 測試連接
    if not test_database_connection():
        logger.error("❌ 基本連接失敗，停止測試")
        return False
    
    print()
    
    # 測試表結構
    if not test_table_structure():
        logger.warning("⚠️ 表結構檢查失敗，但繼續測試查詢")
    
    print()
    
    # 測試主要查詢
    if not test_main_data_query():
        logger.error("❌ 主要查詢失敗")
        return False
    
    print()
    
    # 測試所有查詢
    if not test_all_queries():
        logger.warning("⚠️ 部分查詢失敗")
    
    print()
    print("=" * 50)
    logger.info("✅ SQL連接測試完成")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        logger.info("⏹️ 測試被用戶中斷")
        sys.exit(1)
    except Exception as e:
        logger.error(f"❌ 測試過程中發生錯誤: {e}")
        sys.exit(1) 