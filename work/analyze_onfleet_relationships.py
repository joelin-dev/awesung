#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
分析 ms_xmiles.od_onfleet_task_d 表与其他表的互动关系
"""

import pandas as pd
import mysql.connector
from mysql.connector import Error
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

class OnfleetTableAnalyzer:
    def __init__(self, host, database, user, password, port=3306):
        """初始化数据库连接"""
        self.connection_params = {
            'host': host,
            'database': database,
            'user': user,
            'password': password,
            'port': port
        }
        self.connection = None
        
    def connect(self):
        """建立数据库连接"""
        try:
            self.connection = mysql.connector.connect(**self.connection_params)
            print("✅ 数据库连接成功")
            return True
        except Error as e:
            print(f"❌ 数据库连接失败: {e}")
            return False
    
    def disconnect(self):
        """关闭数据库连接"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("🔌 数据库连接已关闭")
    
    def execute_query(self, query):
        """执行SQL查询并返回结果"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query)
            result = cursor.fetchall()
            cursor.close()
            return result
        except Error as e:
            print(f"❌ 查询执行失败: {e}")
            return []
    
    def get_table_structure(self):
        """获取表结构信息"""
        query = """
        SELECT 
            COLUMN_NAME,
            DATA_TYPE,
            IS_NULLABLE,
            COLUMN_DEFAULT,
            COLUMN_KEY,
            EXTRA,
            COLUMN_COMMENT
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_SCHEMA = 'ms_xmiles' 
            AND TABLE_NAME = 'od_onfleet_task_d'
        ORDER BY ORDINAL_POSITION
        """
        return self.execute_query(query)
    
    def get_table_info(self):
        """获取表基本信息"""
        query = """
        SELECT 
            TABLE_NAME,
            TABLE_ROWS,
            AVG_ROW_LENGTH,
            DATA_LENGTH,
            INDEX_LENGTH,
            AUTO_INCREMENT,
            CREATE_TIME,
            UPDATE_TIME,
            TABLE_COMMENT
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_SCHEMA = 'ms_xmiles' 
            AND TABLE_NAME = 'od_onfleet_task_d'
        """
        return self.execute_query(query)
    
    def get_foreign_keys(self):
        """获取外键约束信息"""
        query = """
        SELECT 
            CONSTRAINT_NAME,
            COLUMN_NAME,
            REFERENCED_TABLE_NAME,
            REFERENCED_COLUMN_NAME
        FROM INFORMATION_SCHEMA.KEY_COLUMN_USAGE 
        WHERE TABLE_SCHEMA = 'ms_xmiles' 
            AND TABLE_NAME = 'od_onfleet_task_d'
            AND REFERENCED_TABLE_NAME IS NOT NULL
        """
        return self.execute_query(query)
    
    def get_indexes(self):
        """获取索引信息"""
        query = """
        SELECT 
            INDEX_NAME,
            COLUMN_NAME,
            NON_UNIQUE,
            SEQ_IN_INDEX
        FROM INFORMATION_SCHEMA.STATISTICS 
        WHERE TABLE_SCHEMA = 'ms_xmiles' 
            AND TABLE_NAME = 'od_onfleet_task_d'
        ORDER BY INDEX_NAME, SEQ_IN_INDEX
        """
        return self.execute_query(query)
    
    def get_related_tables(self):
        """查找相关的表"""
        query = """
        SELECT 
            TABLE_NAME,
            COLUMN_NAME
        FROM INFORMATION_SCHEMA.COLUMNS 
        WHERE TABLE_SCHEMA = 'ms_xmiles' 
            AND (
                COLUMN_NAME LIKE '%onfleet%' 
                OR COLUMN_NAME LIKE '%task%'
                OR COLUMN_NAME LIKE '%track%'
                OR COLUMN_NAME LIKE '%delivery%'
                OR COLUMN_NAME LIKE '%order%'
                OR COLUMN_NAME LIKE '%customer%'
            )
            AND TABLE_NAME != 'od_onfleet_task_d'
        ORDER BY TABLE_NAME, COLUMN_NAME
        """
        return self.execute_query(query)
    
    def get_all_tables(self):
        """获取数据库中所有表"""
        query = """
        SELECT 
            TABLE_NAME,
            TABLE_ROWS,
            TABLE_COMMENT
        FROM INFORMATION_SCHEMA.TABLES 
        WHERE TABLE_SCHEMA = 'ms_xmiles'
        ORDER BY TABLE_NAME
        """
        return self.execute_query(query)
    
    def get_sample_data(self, limit=10):
        """获取样本数据"""
        query = f"SELECT * FROM ms_xmiles.od_onfleet_task_d LIMIT {limit}"
        return self.execute_query(query)
    
    def get_potential_relationships(self):
        """查找潜在的关系"""
        query = """
        SELECT 
            t1.TABLE_NAME as source_table,
            t1.COLUMN_NAME as source_column,
            t2.TABLE_NAME as target_table,
            t2.COLUMN_NAME as target_column
        FROM INFORMATION_SCHEMA.COLUMNS t1
        JOIN INFORMATION_SCHEMA.COLUMNS t2 
            ON t1.COLUMN_NAME = t2.COLUMN_NAME 
            AND t1.TABLE_NAME != t2.TABLE_NAME
        WHERE t1.TABLE_SCHEMA = 'ms_xmiles' 
            AND t2.TABLE_SCHEMA = 'ms_xmiles'
            AND t1.TABLE_NAME = 'od_onfleet_task_d'
            AND t1.COLUMN_NAME IN (
                SELECT COLUMN_NAME 
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_SCHEMA = 'ms_xmiles' 
                    AND TABLE_NAME = 'od_onfleet_task_d'
                    AND COLUMN_KEY IN ('PRI', 'MUL', 'UNI')
            )
        ORDER BY t2.TABLE_NAME, t2.COLUMN_NAME
        """
        return self.execute_query(query)
    
    def generate_report(self):
        """生成分析报告"""
        print("🔍 开始分析 ms_xmiles.od_onfleet_task_d 表...")
        
        # 获取表结构
        print("\n📋 1. 表结构信息:")
        structure = self.get_table_structure()
        if structure:
            df_structure = pd.DataFrame(structure)
            print(df_structure.to_string(index=False))
        
        # 获取表信息
        print("\n📊 2. 表基本信息:")
        table_info = self.get_table_info()
        if table_info:
            df_info = pd.DataFrame(table_info)
            print(df_info.to_string(index=False))
        
        # 获取外键信息
        print("\n🔗 3. 外键约束:")
        foreign_keys = self.get_foreign_keys()
        if foreign_keys:
            df_fk = pd.DataFrame(foreign_keys)
            print(df_fk.to_string(index=False))
        else:
            print("没有找到明确的外键约束")
        
        # 获取索引信息
        print("\n📈 4. 索引信息:")
        indexes = self.get_indexes()
        if indexes:
            df_idx = pd.DataFrame(indexes)
            print(df_idx.to_string(index=False))
        
        # 获取相关表
        print("\n🔍 5. 相关表:")
        related_tables = self.get_related_tables()
        if related_tables:
            df_related = pd.DataFrame(related_tables)
            print(df_related.to_string(index=False))
        
        # 获取潜在关系
        print("\n🔗 6. 潜在的表关系:")
        potential_rels = self.get_potential_relationships()
        if potential_rels:
            df_rels = pd.DataFrame(potential_rels)
            print(df_rels.to_string(index=False))
        
        # 获取样本数据
        print("\n📄 7. 样本数据:")
        sample_data = self.get_sample_data(5)
        if sample_data:
            df_sample = pd.DataFrame(sample_data)
            print(df_sample.to_string(index=False))
        
        # 生成可视化
        self.generate_visualizations()
        
        return {
            'structure': structure,
            'table_info': table_info,
            'foreign_keys': foreign_keys,
            'indexes': indexes,
            'related_tables': related_tables,
            'potential_relationships': potential_rels,
            'sample_data': sample_data
        }
    
    def generate_visualizations(self):
        """生成可视化图表"""
        try:
            # 设置中文字体
            plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS']
            plt.rcParams['axes.unicode_minus'] = False
            
            # 创建图表
            fig, axes = plt.subplots(2, 2, figsize=(15, 12))
            fig.suptitle('ms_xmiles.od_onfleet_task_d 表关系分析', fontsize=16)
            
            # 1. 表结构分布
            structure = self.get_table_structure()
            if structure:
                df_structure = pd.DataFrame(structure)
                data_types = df_structure['DATA_TYPE'].value_counts()
                axes[0, 0].pie(data_types.values, labels=data_types.index, autopct='%1.1f%%')
                axes[0, 0].set_title('数据类型分布')
            
            # 2. 相关表数量
            related_tables = self.get_related_tables()
            if related_tables:
                df_related = pd.DataFrame(related_tables)
                table_counts = df_related['TABLE_NAME'].value_counts().head(10)
                axes[0, 1].bar(range(len(table_counts)), table_counts.values)
                axes[0, 1].set_xticks(range(len(table_counts)))
                axes[0, 1].set_xticklabels(table_counts.index, rotation=45, ha='right')
                axes[0, 1].set_title('相关表分布')
                axes[0, 1].set_ylabel('相关列数量')
            
            # 3. 索引类型分布
            indexes = self.get_indexes()
            if indexes:
                df_idx = pd.DataFrame(indexes)
                index_types = df_idx['INDEX_NAME'].value_counts()
                axes[1, 0].bar(range(len(index_types)), index_types.values)
                axes[1, 0].set_xticks(range(len(index_types)))
                axes[1, 0].set_xticklabels(index_types.index, rotation=45, ha='right')
                axes[1, 0].set_title('索引分布')
                axes[1, 0].set_ylabel('列数量')
            
            # 4. 潜在关系网络
            potential_rels = self.get_potential_relationships()
            if potential_rels:
                df_rels = pd.DataFrame(potential_rels)
                relationship_counts = df_rels['target_table'].value_counts().head(10)
                axes[1, 1].bar(range(len(relationship_counts)), relationship_counts.values)
                axes[1, 1].set_xticks(range(len(relationship_counts)))
                axes[1, 1].set_xticklabels(relationship_counts.index, rotation=45, ha='right')
                axes[1, 1].set_title('潜在关系表分布')
                axes[1, 1].set_ylabel('关系数量')
            
            plt.tight_layout()
            plt.savefig('onfleet_table_analysis.png', dpi=300, bbox_inches='tight')
            print("📊 可视化图表已保存为 onfleet_table_analysis.png")
            
        except Exception as e:
            print(f"❌ 生成可视化失败: {e}")

def main():
    """主函数"""
    print("🚀 开始分析 ms_xmiles.od_onfleet_task_d 表关系")
    
    # 数据库连接参数（需要根据实际情况修改）
    db_config = {
        'host': 'localhost',  # 修改为实际的数据库主机
        'database': 'ms_xmiles',  # 修改为实际的数据库名
        'user': 'your_username',  # 修改为实际的用户名
        'password': 'your_password',  # 修改为实际的密码
        'port': 3306
    }
    
    # 创建分析器实例
    analyzer = OnfleetTableAnalyzer(**db_config)
    
    # 连接数据库
    if analyzer.connect():
        try:
            # 生成分析报告
            report = analyzer.generate_report()
            
            # 保存报告到文件
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"onfleet_analysis_report_{timestamp}.txt"
            
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write("ms_xmiles.od_onfleet_task_d 表关系分析报告\n")
                f.write("=" * 50 + "\n")
                f.write(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # 写入表结构信息
                if report['structure']:
                    f.write("表结构信息:\n")
                    f.write(pd.DataFrame(report['structure']).to_string())
                    f.write("\n\n")
                
                # 写入外键信息
                if report['foreign_keys']:
                    f.write("外键约束:\n")
                    f.write(pd.DataFrame(report['foreign_keys']).to_string())
                    f.write("\n\n")
                
                # 写入相关表信息
                if report['related_tables']:
                    f.write("相关表:\n")
                    f.write(pd.DataFrame(report['related_tables']).to_string())
                    f.write("\n\n")
                
                # 写入潜在关系信息
                if report['potential_relationships']:
                    f.write("潜在表关系:\n")
                    f.write(pd.DataFrame(report['potential_relationships']).to_string())
                    f.write("\n\n")
            
            print(f"📄 分析报告已保存为: {report_file}")
            
        finally:
            analyzer.disconnect()
    else:
        print("❌ 无法连接到数据库，请检查连接参数")

if __name__ == "__main__":
    main()
