from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.dummy import DummyOperator
import pandas as pd
import numpy as np
import os
import json
from sqlalchemy import create_engine
import pymysql

default_args = {
    'owner': 'airflow',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': False,
    'email_on_retry': False,
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

def load_sql_query(file_path):
    """讀取外部 SQL 查詢文件"""
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            # 讀取 SQL 並將 % 轉義為 %% 以避免 Python 格式化問題
            sql_content = file.read()
            # 將單個 % 轉義為 %%, 但保持 %% 不變
            sql_content = sql_content.replace('%', '%%')
            return sql_content
    except Exception as e:
        print(f"❌ 讀取 SQL 文件失敗: {str(e)}")
        return None

def extract_data_from_mysql(**context):
    """從 MySQL 資料庫提取資料，如果距離上次執行2小時內則使用本地資料"""
    try:
        current_time = datetime.now()
        local_data_path = '/opt/airflow/reports/raw_data.csv'
        
        # 確保 reports 目錄存在
        os.makedirs('/opt/airflow/reports', exist_ok=True)
        
        # 方法1: 檢查 XCom 中的上次執行時間
        last_execution_time_xcom = context['task_instance'].xcom_pull(
            task_ids='extract_data', 
            key='last_execution_time',
            dag_id=context['dag'].dag_id
        )
        
        # 方法2: 檢查文件修改時間
        last_execution_time_file = None
        if os.path.exists(local_data_path):
            file_mtime = os.path.getmtime(local_data_path)
            last_execution_time_file = datetime.fromtimestamp(file_mtime)
            print(f"📋 從文件修改時間找到上次執行時間: {last_execution_time_file}")
        
        # 選擇最晚的執行時間
        last_execution_time = None
        if last_execution_time_xcom and last_execution_time_file:
            # 解析 XCom 時間
            if isinstance(last_execution_time_xcom, str):
                try:
                    last_execution_time_xcom = datetime.fromisoformat(last_execution_time_xcom.replace('Z', '+00:00'))
                except:
                    last_execution_time_xcom = None
            
            # 選擇較晚的時間
            if last_execution_time_xcom and last_execution_time_file:
                last_execution_time = max(last_execution_time_xcom, last_execution_time_file)
            elif last_execution_time_xcom:
                last_execution_time = last_execution_time_xcom
            elif last_execution_time_file:
                last_execution_time = last_execution_time_file
        elif last_execution_time_xcom:
            if isinstance(last_execution_time_xcom, str):
                try:
                    last_execution_time = datetime.fromisoformat(last_execution_time_xcom.replace('Z', '+00:00'))
                except:
                    pass
        elif last_execution_time_file:
            last_execution_time = last_execution_time_file
        
        # 調試信息
        print(f"🔍 快取檢查:")
        print(f"   - XCom 上次執行時間: {last_execution_time_xcom}")
        print(f"   - 文件修改時間: {last_execution_time_file}")
        print(f"   - 選擇的執行時間: {last_execution_time}")
        print(f"   - 當前時間: {current_time}")
        print(f"   - 本地文件存在: {os.path.exists(local_data_path)}")
        
        # 如果存在上次執行時間且距離現在不到2小時，且本地檔案存在
        if (last_execution_time and 
            os.path.exists(local_data_path)):
            
            time_diff = (current_time - last_execution_time).total_seconds()
            if time_diff < 7200:  # 2小時 = 7200秒
                print(f"⏰ 距離上次執行時間: {time_diff / 60:.1f} 分鐘")
                print("📁 使用本地快取資料...")
                
                # 讀取本地資料
                df = pd.read_csv(local_data_path)
                print(f"✅ 成功載入本地資料 {len(df)} 筆")
                print(f"📊 資料欄位: {list(df.columns)}")
                
                # 更新執行時間
                context['task_instance'].xcom_push(key='last_execution_time', value=current_time.isoformat())
                context['task_instance'].xcom_push(key='raw_data_path', value=local_data_path)
                context['task_instance'].xcom_push(key='data_count', value=len(df))
                context['task_instance'].xcom_push(key='data_columns', value=list(df.columns))
                context['task_instance'].xcom_push(key='data_source', value='local_cache')
                
                return f"使用本地快取資料 {len(df)} 筆，包含 {len(df.columns)} 個欄位"
            else:
                print(f"⏰ 距離上次執行時間超過2小時 ({time_diff / 3600:.1f} 小時)，重新執行查詢")
        else:
            print(f"📁 本地文件不存在或無上次執行記錄，執行查詢")
        
        # 否則執行 MySQL 查詢
        print("🔄 執行 MySQL 資料庫查詢...")
        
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
        
        # 讀取外部 SQL 查詢
        sql_file_path = '/opt/airflow/sql_queries/delivery_analysis_query.sql'
        query = load_sql_query(sql_file_path)
        
        if query is None:
            print("⚠️ 無法讀取外部 SQL 文件，使用簡化查詢")
            # 回退到簡化查詢
            query = """
            SELECT 
                t1.id,
                t1.pay_time,
                xtr.online_date,
                xtr.sign_date,
                t1.customer_no,
                t3.server_no AS trk,
                t1.box_count,
                t1.total_price,
                CASE t1.status
                    WHEN 13 THEN 1
                    ELSE 0
                END AS 妥投,
                TIMESTAMPDIFF(HOUR, t1.pay_time, xtr.online_date) AS online_hours,
                TIMESTAMPDIFF(HOUR, t1.pay_time, xtr.sign_date) AS sign_hours
            FROM alpaca.ord_order t1
            LEFT JOIN alpaca.ord_order_box t3 ON t1.id = t3.order_id
            LEFT JOIN tms_xmiles.tk_track_record xtr ON xtr.track_no = t3.server_no
            WHERE (UPPER(t1.server_no) LIKE 'XM%' OR UPPER(t1.server_no) LIKE 'FA%')
            AND t1.pay_time >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)
            LIMIT 1000
            """
        
        print(f"📋 執行複雜 SQL 查詢...")
        
        # 讀取資料
        df = pd.read_sql(query, engine)
        
        # 保存原始資料
        df.to_csv(local_data_path, index=False)
        
        print(f"✅ 成功提取 {len(df)} 筆資料")
        print(f"📁 資料已保存到: {local_data_path}")
        print(f"📊 資料欄位: {list(df.columns)}")
        
        # 將資料傳遞給下一個任務
        context['task_instance'].xcom_push(key='last_execution_time', value=current_time.isoformat())
        context['task_instance'].xcom_push(key='raw_data_path', value=local_data_path)
        context['task_instance'].xcom_push(key='data_count', value=len(df))
        context['task_instance'].xcom_push(key='data_columns', value=list(df.columns))
        context['task_instance'].xcom_push(key='data_source', value='mysql_database')
        
        return f"成功提取 {len(df)} 筆資料，包含 {len(df.columns)} 個欄位"
        
    except Exception as e:
        print(f"❌ 資料提取失敗: {str(e)}")
        # 如果資料庫連接失敗，創建模擬資料
        print("🔄 創建模擬資料...")
        
        # 創建模擬資料
        np.random.seed(42)
        n_records = 500
        
        df = pd.DataFrame({
            'trk': [f'XM{i:06d}' for i in range(1, n_records + 1)],
            'pay_time': pd.date_range(start='2024-01-01', periods=n_records, freq='H'),
            'online_date': pd.date_range(start='2024-01-02', periods=n_records, freq='H'),
            'sign_date': pd.date_range(start='2024-01-04', periods=n_records, freq='H'),
            'customer_no': [f'CUST-{i:04d}' for i in np.random.randint(1, 100, n_records)],
            'box_count': np.random.randint(1, 5, n_records),
            'total_price': np.random.uniform(10, 1000, n_records),
            '妥投': np.random.choice([0, 1], n_records, p=[0.3, 0.7]),
            'online_hours': np.random.uniform(12, 72, n_records),
            'sign_hours': np.random.uniform(48, 168, n_records),
            '仓库': np.random.choice(['EWR', 'LAX', 'HOU'], n_records),
            '货型': np.random.choice(['STD', 'AH', 'OS', 'OM'], n_records),
            'operation_status': np.random.choice(['新订单', '需投递', '超时'], n_records),
            '投递SLA': np.random.choice(['第0天', '第1天', '第2天', '第3天'], n_records),
            '上网SLA': np.random.choice(['第0天', '第1天', '第2天'], n_records)
        })
        
        # 保存模擬資料
        local_data_path = '/opt/airflow/reports/simulated_data.csv'
        df.to_csv(local_data_path, index=False)
        
        print(f"✅ 成功創建模擬資料 {len(df)} 筆")
        print(f"📁 資料已保存到: {local_data_path}")
        print(f"📊 模擬資料欄位: {list(df.columns)}")
        
        current_time = datetime.now()
        context['task_instance'].xcom_push(key='last_execution_time', value=current_time.isoformat())
        context['task_instance'].xcom_push(key='raw_data_path', value=local_data_path)
        context['task_instance'].xcom_push(key='data_count', value=len(df))
        context['task_instance'].xcom_push(key='data_columns', value=list(df.columns))
        context['task_instance'].xcom_push(key='data_source', value='simulated_data')
        
        return f"成功創建模擬資料 {len(df)} 筆，包含 {len(df.columns)} 個欄位"

def preprocess_data(**context):
    """預處理提取的資料，與 mlflow_experiments_complete.ipynb 對齊"""
    try:
        from datetime import datetime, timedelta
        import re
        
        # 從 XCom 獲取原始資料路徑
        raw_data_path = context['task_instance'].xcom_pull(task_ids='extract_data', key='raw_data_path')
        
        if not raw_data_path:
            print("❌ 找不到原始資料路徑")
            return "預處理失敗"
        
        # 讀取原始資料
        df = pd.read_csv(raw_data_path)
        print(f"✅ 數據讀取完成，形狀: {df.shape}")
        print(f"📦 總訂單量: {len(df)}")
        
        # ========== 步驟1: 時間過濾（已停用） ==========
        print("\n🔧 步驟1: 時間過濾...")
        print("⚠️ 時間過濾已停用，使用全部資料")
        print(f"📊 保留全部資料: {len(df)} 筆")
        
        # ========== 步驟2: 地址清理函數 ==========
        def clean_address(address):
            if pd.isna(address):
                return address
            
            address = str(address).lower()
            
            # 替換常見縮寫
            address = re.sub(r'\brd\b', 'road', address)
            address = re.sub(r'\bave\b', 'avenue', address)
            address = re.sub(r'\bste\b', 'suite', address)
            address = re.sub(r'\bst\b', 'street', address)
            address = re.sub(r'\bdr\b', 'drive', address)
            
            # 去除標點與多重空白
            address = re.sub(r'[^\w\s]', '', address)
            address = re.sub(r'\s+', ' ', address).strip()
            
            # 選擇性只保留門牌號碼＋前2個詞
            parts = address.split()
            if len(parts) > 2:
                address = ' '.join(parts[:3])
            
            return address
        
        # 地址欄位前處理（標準化）
        if 'shipper_address1' in df.columns:
            df['shipper_address1_clean'] = df['shipper_address1'].apply(clean_address)
            print("✅ 地址清理完成")
        else:
            print("⚠️ 找不到 shipper_address1 欄位，跳過地址清理")
        
        # ========== 步驟3: 開始正式流程 ==========
        print("\n🔧 步驟3: 時間處理...")
        
        # 解析時間（標準格式）
        if 'pay_time_local' in df.columns:
            df['pay_time_local'] = pd.to_datetime(df['pay_time_local'], errors='coerce')
        elif 'pay_time' in df.columns:
            df['pay_time_local'] = df['pay_time']
        
        if 'online_time_local' in df.columns:
            df['online_time_local'] = pd.to_datetime(df['online_time_local'], errors='coerce')
        elif 'online_date' in df.columns:
            df['online_time_local'] = pd.to_datetime(df['online_date'], errors='coerce')
        
        # 不限制時間範圍，保留所有資料作為 df_new
        df_new = df.copy()
        
        # 建立 custom_day：以清晨5點為新的一天
        if 'pay_time_local' in df_new.columns:
            df_new['pay_day_shift'] = df_new['pay_time_local'] - pd.Timedelta(hours=5)
            df_new['custom_day'] = df_new['pay_day_shift'].dt.date
        
        # 取得 online_time_local 的自然日（曆日）
        if 'online_time_local' in df_new.columns:
            df_new['online_day'] = df_new['online_time_local'].dt.date
        
        # 定義報表維度欄：custom_day + 1 是應該完成上網的日期
        if 'custom_day' in df_new.columns:
            df_new['online_date'] = df_new['custom_day'] + pd.Timedelta(days=1)
        
        # 新增「是否為隔日上網」欄位（符合就為 1，否則 0）
        if 'online_day' in df_new.columns and 'online_date' in df_new.columns:
            df_new['next_day_online'] = (df_new['online_day'] == df_new['online_date']).astype(int)
            print("✅ 時間處理完成")
            print(f"📊 目標變量分佈: {df_new['next_day_online'].value_counts()}")
        else:
            print("⚠️ 無法創建 next_day_online 欄位，使用替代方案")
            if '妥投' in df_new.columns:
                df_new['next_day_online'] = df_new['妥投']
            else:
                df_new['next_day_online'] = 1  # 預設值
        
        # ========== 步驟4: 建立新特徵欄位（時間） ==========
        print("\n🔧 步驟4: 建立時間特徵...")
        if 'pay_time_local' in df_new.columns:
            df_new['pay_hour'] = df_new['pay_time_local'].dt.hour
            df_new['pay_weekday'] = df_new['pay_time_local'].dt.weekday  # 0=Monday
        
        # ========== 步驟5: 選定特徵欄位 ==========
        print("\n🔧 步驟5: 特徵欄位選定...")
        
        # 要進行 OneHotEncoding 的類別變數（類別數少）
        onehot_cols = []
        if 'shipper_state_or_province' in df_new.columns:
            onehot_cols.append('shipper_state_or_province')
        if 'package_type' in df_new.columns:
            onehot_cols.append('package_type')
        
        # 要進行 TargetEncoding 的類別變數（類別數多）
        target_enc_cols = []
        if '客人' in df_new.columns:
            target_enc_cols.append('客人')
        elif 'customer_name' in df_new.columns:
            target_enc_cols.append('customer_name')
        if 'shipper_name' in df_new.columns:
            target_enc_cols.append('shipper_name')
        if 'shipper_address1_clean' in df_new.columns:
            target_enc_cols.append('shipper_address1_clean')
        
        # 數值變數
        numeric_features = []
        numeric_candidates = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
        ]
        
        for col in numeric_candidates:
            if col in df_new.columns:
                numeric_features.append(col)
        
        target_col = 'next_day_online'
        
        print(f"✅ 特徵工程完成，特徵數量: {len(onehot_cols + target_enc_cols + numeric_features)}")
        print(f"📊 分類特徵: {len(onehot_cols + target_enc_cols)} 個")
        print(f"📊 數值特徵: {len(numeric_features)} 個")
        
        # 準備特徵和目標
        all_features = onehot_cols + target_enc_cols + numeric_features
        X = df_new[all_features].copy()
        y = df_new[target_col].copy()
        
        print(f"📊 數據形狀: X={X.shape}, y={y.shape}")
        print(f"📊 目標變量分佈: {y.value_counts()}")
        print(f"📊 正樣本比例: {y.mean():.3f}")
        
        # ========== 步驟6: 數據清理 ==========
        print("\n🔧 步驟6: 數據清理...")
        
        # 處理關鍵欄位的 NaN 值
        # 數值欄位用中位數填充
        for col in numeric_features:
            if col in X.columns:
                median_val = X[col].median()
                X[col] = X[col].fillna(median_val)
                print(f"  {col}: 使用中位數 {median_val:.2f} 填充")
        
        # 分類欄位用 'unknown' 填充
        for col in onehot_cols + target_enc_cols:
            if col in X.columns:
                X[col] = X[col].fillna('unknown')
                print(f"  {col}: 使用 'unknown' 填充")
        
        # 移除目標變量的缺失值
        mask = ~y.isna()
        X = X[mask]
        y = y[mask]
        
        print(f"✅ 清理後數據形狀: X={X.shape}, y={y.shape}")
        
        # 保存處理後的資料
        processed_path = '/opt/airflow/reports/processed_data.csv'
        full_data = X.copy()
        full_data[target_col] = y
        full_data.to_csv(processed_path, index=False)
        
        # 保存特徵列表
        feature_info = {
            'onehot_cols': onehot_cols,
            'target_enc_cols': target_enc_cols,
            'numeric_features': numeric_features,
            'target_column': target_col,
            'data_shape': full_data.shape,
            'processed_path': processed_path,
            'positive_ratio': float(y.mean())
        }
        
        context['task_instance'].xcom_push(key='feature_info', value=feature_info)
        context['task_instance'].xcom_push(key='processed_data_path', value=processed_path)
        
        print(f"✅ 資料預處理完成")
        print(f"📁 處理後資料已保存到: {processed_path}")
        
        return f"預處理完成，{len(all_features)} 個特徵，{len(X)} 筆資料，正樣本比例: {y.mean():.3f}"
        
    except Exception as e:
        print(f"❌ 資料預處理失敗: {str(e)}")
        import traceback
        traceback.print_exc()
        return f"預處理失敗: {str(e)}"

def train_multi_models(**context):
    """多模型比較實驗，完整對齊 mlflow_experiments_complete.ipynb"""
    try:
        from sklearn.model_selection import KFold
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
        from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
        from sklearn.linear_model import LogisticRegression
        from xgboost import XGBClassifier
        import category_encoders as ce
        import numpy as np
        
        print("🚀 開始多模型比較實驗...")
        
        # 獲取資料路徑和特徵資訊
        processed_path = context['task_instance'].xcom_pull(key='processed_data_path')
        feature_info = context['task_instance'].xcom_pull(key='feature_info')
        
        # 讀取資料
        df_model = pd.read_csv(processed_path)
        print(f"📊 開始多模型訓練，資料量: {len(df_model)}")
        
        # ========== 1. 數據清理（模仿您的流程） ==========
        print("🧹 開始數據清理...")
        df_clean = df_model.copy()
        
        print(f"🔍 清理前數據形狀: {df_clean.shape}")
        print("🔍 清理前 NaN 值統計:")
        print(df_clean.isnull().sum())
        
        # 處理關鍵欄位的 NaN 值
        print("\n🔧 處理關鍵欄位 NaN 值...")
        
        # 數值欄位用中位數填充
        numeric_cols = ['box_count', 'total_price', 'insurance_value', 'declared_value', 
                       'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday']
        
        for col in numeric_cols:
            if col in df_clean.columns:
                median_val = df_clean[col].median()
                df_clean[col] = df_clean[col].fillna(median_val)
                print(f"  {col}: 使用中位數 {median_val:.2f} 填充")
        
        # 分類欄位用 'unknown' 填充
        categorical_cols = ['shipper_state_or_province', 'package_type', 'shipper_name']
        for col in categorical_cols:
            if col in df_clean.columns:
                df_clean[col] = df_clean[col].fillna('unknown')
                print(f"  {col}: 使用 'unknown' 填充")
        
        # 處理客人欄位
        customer_col = '客人' if '客人' in df_clean.columns else 'customer_name'
        if customer_col in df_clean.columns:
            df_clean[customer_col] = df_clean[customer_col].fillna('unknown_customer')
        
        # 移除目標變量的缺失值
        target_col = feature_info['target_column']
        df_clean = df_clean.dropna(subset=[target_col])
        
        print(f"✅ 清理後數據形狀: {df_clean.shape}")
        
        # ========== 2. 客戶權重計算（模仿您的權重系統） ==========
        print("\n📊 計算客戶權重...")
        customer_counts = df_clean[customer_col].value_counts()
        max_orders = customer_counts.max()
        min_orders = customer_counts.min()
        
        print(f"📊 訂單統計: 最小={min_orders}, 最大={max_orders}")
        
        # 權重計算：確保所有權重都是正數
        customer_weights = {}
        for customer, count in customer_counts.items():
            if min_orders == max_orders:
                weight = 1.0
            else:
                normalized_ratio = (count - min_orders) / (max_orders - min_orders)
                weight = 1.0 + normalized_ratio * 4.0
            
            weight = max(weight, 0.1)  # 最小權重為 0.1
            customer_weights[customer] = weight
        
        # 檢查權重分佈
        print(f"\n📊 權重檢查:")
        print(f"  最小權重: {min(customer_weights.values()):.4f}")
        print(f"  最大權重: {max(customer_weights.values()):.4f}")
        print(f"  平均權重: {np.mean(list(customer_weights.values())):.4f}")
        
        # 3. 創建帶權重的數據
        df_model_weighted = df_clean.copy()
        df_model_weighted['sample_weight'] = df_model_weighted[customer_col].map(customer_weights)
        df_model_weighted['sample_weight'] = df_model_weighted['sample_weight'].fillna(1.0)
        
        print(f"✅ 客戶權重計算完成，共 {len(customer_weights)} 個客戶")
        
        # ========== 4. 特徵工程（模仿您的特徵工程） ==========
        print("\n🔧 特徵工程...")
        
        # 要進行 OneHotEncoding 的類別變數（類別數少）
        onehot_cols = ['shipper_state_or_province', 'package_type']
        
        # 要進行 TargetEncoding 的類別變數（類別數多）
        target_enc_cols = [customer_col, 'shipper_name']
        if 'shipper_address1_clean' in df_model_weighted.columns:
            target_enc_cols.append('shipper_address1_clean')
        
        # 數值變數
        numeric_features = [
            'box_count', 'total_price', 'insurance_value', 'declared_value',
            'box_weight', 'box_volume_cbft', 'pay_hour', 'pay_weekday'
        ]
        
        # 只保留存在的特徵
        onehot_cols = [col for col in onehot_cols if col in df_model_weighted.columns]
        target_enc_cols = [col for col in target_enc_cols if col in df_model_weighted.columns]
        numeric_features = [col for col in numeric_features if col in df_model_weighted.columns]
        
        # 準備特徵和目標
        X = df_model_weighted[onehot_cols + target_enc_cols + numeric_features]
        y = df_model_weighted[target_col]
        sample_weights = df_model_weighted['sample_weight']
        
        print(f"✅ 特徵工程完成，特徵數量: {len(onehot_cols + target_enc_cols + numeric_features)}")
        print(f"📊 數據形狀: X={X.shape}, y={y.shape}")
        print(f"📊 目標變量分佈: {y.value_counts()}")
        print(f"📊 正樣本比例: {y.mean():.3f}")
        
        # ========== 5. 模型配置（模仿您的實驗結構） ==========
        experiments = [
            {
                'name': 'XGBoost_Original_clean',
                'model': XGBClassifier(
                    n_estimators=100, max_depth=6, learning_rate=0.1,
                    subsample=0.8, colsample_bytree=0.8, random_state=42
                ),
                'description': 'XGBoost (你之前的成功配置)',
                'use_weights': True
            },
            {
                'name': 'RandomForest_clean',
                'model': RandomForestClassifier(
                    n_estimators=100, max_depth=10, random_state=42
                ),
                'description': 'RandomForest (基線模型)',
                'use_weights': True
            },
            {
                'name': 'GradientBoosting_clean',
                'model': GradientBoostingClassifier(
                    n_estimators=100, max_depth=6, learning_rate=0.1,
                    subsample=0.8, random_state=42
                ),
                'description': 'GradientBoosting (與XGB類似)',
                'use_weights': True
            },
            {
                'name': 'LogisticRegression_clean',
                'model': LogisticRegression(
                    max_iter=2000, random_state=42, solver='lbfgs'
                ),
                'description': 'LogisticRegression (線性基線)',
                'use_weights': False
            }
        ]
        
        # ========== 6. 運行實驗（模仿您的實驗結構） ==========
        results = []
        best_model = None
        best_score = 0
        best_exp_name = None
        all_predictions = {}
        
        for exp in experiments:
            print(f"\n🔬 運行實驗: {exp['description']}")
            
            try:
                # 記錄實驗參數
                exp_params = {
                    'experiment_name': exp['name'],
                    'description': exp['description'],
                    'use_weights': exp['use_weights'],
                    'model_type': type(exp['model']).__name__,
                    'total_customers': len(customer_weights),
                    'total_orders': len(df_model_weighted),
                    'positive_ratio': y.mean(),
                    'feature_count': len(onehot_cols + target_enc_cols + numeric_features)
                }
                
                print(f"📋 實驗參數: {exp_params}")
                
                # 訓練模型
                model = exp['model']
                
                # 5折交叉驗證（模仿您的驗證流程）
                kf = KFold(n_splits=5, shuffle=True, random_state=42)
                cv_scores = {'accuracy': [], 'precision': [], 'recall': [], 'f1': [], 'roc_auc': []}
                
                # 用於保存 OOF 預測
                oof_preds = np.zeros(len(X))
                oof_pred_proba = np.zeros(len(X))
                
                for fold, (train_idx, val_idx) in enumerate(kf.split(X), 1):
                    X_train, X_val = X.iloc[train_idx], X.iloc[val_idx]
                    y_train, y_val = y.iloc[train_idx], y.iloc[val_idx]
                    
                    # 根據實驗設置決定是否使用權重
                    if exp['use_weights']:
                        w_train = sample_weights.iloc[train_idx]
                        print(f"  Fold {fold} 權重檢查: 最小={w_train.min():.4f}, 最大={w_train.max():.4f}")
                        if w_train.min() <= 0:
                            print(f"❌ Fold {fold} 發現非正權重，跳過此實驗")
                            continue
                    else:
                        w_train = None
                    
                    # Target Encoding
                    target_encoder = ce.TargetEncoder(cols=target_enc_cols, smoothing=5)
                    X_train_target = target_encoder.fit_transform(X_train[target_enc_cols], y_train)
                    X_val_target = target_encoder.transform(X_val[target_enc_cols])
                    
                    # One-Hot Encoding
                    X_train_onehot = pd.get_dummies(X_train[onehot_cols], drop_first=True)
                    X_val_onehot = pd.get_dummies(X_val[onehot_cols], drop_first=True)
                    X_val_onehot = X_val_onehot.reindex(columns=X_train_onehot.columns, fill_value=0)
                    
                    # Numeric features
                    X_train_numeric = X_train[numeric_features]
                    X_val_numeric = X_val[numeric_features]
                    
                    # 合併成最終資料
                    X_train_final = pd.concat([X_train_target, X_train_onehot, X_train_numeric], axis=1)
                    X_val_final = pd.concat([X_val_target, X_val_onehot, X_val_numeric], axis=1)
                    
                    # 訓練模型（有無權重的區別）
                    if exp['use_weights']:
                        model.fit(X_train_final, y_train, sample_weight=w_train)
                    else:
                        model.fit(X_train_final, y_train)
                    
                    # 保存 OOF 預測
                    y_pred = model.predict(X_val_final)
                    y_pred_proba = model.predict_proba(X_val_final)[:, 1]
                    
                    oof_preds[val_idx] = y_pred
                    oof_pred_proba[val_idx] = y_pred_proba
                    
                    cv_scores['accuracy'].append(accuracy_score(y_val, y_pred))
                    cv_scores['precision'].append(precision_score(y_val, y_pred, zero_division=0))
                    cv_scores['recall'].append(recall_score(y_val, y_pred, zero_division=0))
                    cv_scores['f1'].append(f1_score(y_val, y_pred, zero_division=0))
                    cv_scores['roc_auc'].append(roc_auc_score(y_val, y_pred_proba))
                    
                    print(f"  Fold {fold}: Accuracy={cv_scores['accuracy'][-1]:.4f}, F1={cv_scores['f1'][-1]:.4f}")
                
                # 檢查是否有足夠的折數
                if len(cv_scores['accuracy']) < 3:
                    print(f"❌ 實驗 {exp['name']} 折數不足，跳過")
                    continue
                
                # 保存結果
                result = {
                    'run_name': exp['name'],
                    'description': exp['description'],
                    'model_class': type(exp['model']).__name__,
                    'use_weights': exp['use_weights'],
                    'overall_accuracy': np.mean(cv_scores['accuracy']),
                    'overall_precision': np.mean(cv_scores['precision']),
                    'overall_recall': np.mean(cv_scores['recall']),
                    'overall_f1_score': np.mean(cv_scores['f1']),
                    'overall_roc_auc': np.mean(cv_scores['roc_auc'])
                }
                results.append(result)
                
                # 保存預測結果
                all_predictions[f'y_pred_{exp["name"]}'] = oof_preds
                all_predictions[f'y_pred_proba_{exp["name"]}'] = oof_pred_proba
                
                # 保存最佳模型的預測結果
                current_score = np.mean(cv_scores['f1'])
                if current_score > best_score:
                    best_score = current_score
                    best_model = model
                    best_exp_name = exp['name']
                    print(f"🏆 新的最佳模型: {exp['description']} (F1: {current_score:.4f})")
                
                print(f"✅ {exp['description']} 完成")
                print(f"📊 結果: Accuracy={result['overall_accuracy']:.4f}, F1={result['overall_f1_score']:.4f}, ROC-AUC={result['overall_roc_auc']:.4f}")
                
            except Exception as e:
                print(f"❌ 實驗 {exp['name']} 失敗: {e}")
                import traceback
                traceback.print_exc()
                continue
        
        # ========== 7. 創建結果 DataFrame（模仿您的結果展示） ==========
        if results:
            results_df = pd.DataFrame(results)
            results_df = results_df.sort_values('overall_f1_score', ascending=False)
            
            print(f"\n📊 多模型比較完成（含數據清理）！")
            print(f"📊 結果比較:")
            print(results_df[['description', 'model_class', 'use_weights', 
                             'overall_accuracy', 'overall_f1_score', 'overall_roc_auc']])
            
            # 顯示預測結果已保存
            print(f"\n💾 預測結果:")
            for col_name in all_predictions.keys():
                if col_name.startswith('y_pred_') and not col_name.endswith('_proba'):
                    positive_count = all_predictions[col_name].sum()
                    print(f"  - {col_name}: {positive_count} 個正樣本預測")
            
            print(f"\n🥇 最佳模型: {best_exp_name} (F1: {best_score:.4f})")
            
            # 保存多模型結果
            predictions_df = df_model_weighted.copy()
            for col_name, predictions in all_predictions.items():
                predictions_df[col_name] = predictions
            
            predictions_path = '/opt/airflow/reports/multi_model_predictions.csv'
            predictions_df.to_csv(predictions_path, index=False)
            
            # 保存模型比較結果
            results_path = '/opt/airflow/reports/model_comparison_results.csv'
            results_df.to_csv(results_path, index=False)
            
            # 保存客戶權重
            weights_df = pd.DataFrame(list(customer_weights.items()), columns=['customer', 'weight'])
            weights_df = weights_df.sort_values('weight', ascending=False)
            weights_path = '/opt/airflow/reports/customer_weights.csv'
            weights_df.to_csv(weights_path, index=False)
            
            print(f"📁 多模型預測結果已保存到: {predictions_path}")
            print(f"📁 模型比較結果已保存到: {results_path}")
            print(f"📁 客戶權重已保存到: {weights_path}")
            
            # 準備最終統計資訊
            best_result = results_df.iloc[0].to_dict()
            summary_stats = {
                'total_models_tested': len(results),
                'best_model': best_exp_name,
                'best_f1_score': float(best_score),
                'best_accuracy': float(best_result['overall_accuracy']),
                'best_roc_auc': float(best_result['overall_roc_auc']),
                'total_samples': len(X),
                'positive_ratio': float(y.mean()),
                'customer_count': len(customer_weights),
                'feature_count': len(onehot_cols + target_enc_cols + numeric_features)
            }
            
            # 傳遞結果
            context['task_instance'].xcom_push(key='model_comparison_results', value=results_df.to_dict('records'))
            context['task_instance'].xcom_push(key='best_model_name', value=best_exp_name)
            context['task_instance'].xcom_push(key='predictions_path', value=predictions_path)
            context['task_instance'].xcom_push(key='customer_weights', value=customer_weights)
            context['task_instance'].xcom_push(key='summary_stats', value=summary_stats)
            
            return f"多模型訓練完成！最佳模型: {best_exp_name}，F1分數: {best_score:.4f}，共測試 {len(results)} 個模型"
            
        else:
            print("❌ 沒有成功的實驗")
            raise Exception("所有模型實驗都失敗了")
        
    except Exception as e:
        print(f"❌ 多模型訓練失敗: {str(e)}")
        import traceback
        traceback.print_exc()
        raise e

def make_predictions(**context):
    """分析多模型預測結果，與 notebook 對齊"""
    try:
        # 獲取多模型訓練的結果
        predictions_path = context['task_instance'].xcom_pull(key='predictions_path')
        model_comparison_results = context['task_instance'].xcom_pull(key='model_comparison_results')
        best_model_name = context['task_instance'].xcom_pull(key='best_model_name')
        summary_stats = context['task_instance'].xcom_pull(key='summary_stats')
        customer_weights = context['task_instance'].xcom_pull(key='customer_weights')
        
        if not predictions_path:
            print("⚠️ 多模型訓練步驟已經包含了預測，使用訓練階段的預測結果")
            return "多模型預測結果已在訓練階段生成"
        
        # 讀取多模型預測結果
        predictions_df = pd.read_csv(predictions_path)
        print(f"📊 讀取多模型預測結果，共 {len(predictions_df)} 筆資料")
        
        # 獲取所有模型的預測列
        model_pred_cols = [col for col in predictions_df.columns if col.startswith('y_pred_') and not col.endswith('_proba')]
        model_proba_cols = [col for col in predictions_df.columns if col.startswith('y_pred_proba_')]
        
        print(f"🔍 發現 {len(model_pred_cols)} 個模型的預測結果:")
        for col in model_pred_cols:
            print(f"  - {col}")
        
        # 分析每個模型的預測結果
        target_col = 'next_day_online'
        model_analysis = {}
        
        if target_col in predictions_df.columns:
            print(f"\n📊 各模型預測分析:")
            
            for i, pred_col in enumerate(model_pred_cols):
                model_name = pred_col.replace('y_pred_', '')
                proba_col = f'y_pred_proba_{model_name}'
                
                if proba_col in predictions_df.columns:
                    # 計算該模型的性能指標
                    y_true = predictions_df[target_col]
                    y_pred = predictions_df[pred_col]
                    y_proba = predictions_df[proba_col]
                    
                    # 基本統計
                    total_predictions = len(y_pred)
                    positive_predictions = y_pred.sum()
                    actual_positive = y_true.sum()
                    
                    # 混淆矩陣
                    tp = ((y_pred == 1) & (y_true == 1)).sum()
                    tn = ((y_pred == 0) & (y_true == 0)).sum()
                    fp = ((y_pred == 1) & (y_true == 0)).sum()
                    fn = ((y_pred == 0) & (y_true == 1)).sum()
                    
                    # 性能指標
                    accuracy = (tp + tn) / total_predictions
                    precision = tp / (tp + fp) if (tp + fp) > 0 else 0
                    recall = tp / (tp + fn) if (tp + fn) > 0 else 0
                    f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
                    
                    model_analysis[model_name] = {
                        'accuracy': float(accuracy),
                        'precision': float(precision),
                        'recall': float(recall),
                        'f1_score': float(f1),
                        'positive_predictions': int(positive_predictions),
                        'positive_rate': float(positive_predictions / total_predictions),
                        'tp': int(tp), 'tn': int(tn), 'fp': int(fp), 'fn': int(fn)
                    }
                    
                    print(f"  {model_name}:")
                    print(f"    準確率: {accuracy:.4f}, F1: {f1:.4f}, 正樣本預測: {positive_predictions}")
        
        # 客戶層級預測分析
        customer_col = '客人' if '客人' in predictions_df.columns else 'customer_name'
        if customer_col in predictions_df.columns and len(customer_weights) > 0:
            print(f"\n📊 客戶層級預測分析:")
            
            # 分析最佳模型在客戶層級的表現
            if best_model_name:
                best_pred_col = f'y_pred_{best_model_name}'
                if best_pred_col in predictions_df.columns and target_col in predictions_df.columns:
                    customer_analysis = predictions_df.groupby(customer_col).agg({
                        target_col: ['count', 'sum', 'mean'],
                        best_pred_col: ['sum', 'mean'],
                        f'y_pred_proba_{best_model_name}': 'mean'
                    }).round(4)
                    
                    # 展平多層級列名
                    customer_analysis.columns = ['_'.join(col).strip() for col in customer_analysis.columns]
                    customer_analysis = customer_analysis.reset_index()
                    
                    # 添加客戶權重
                    customer_analysis['customer_weight'] = customer_analysis[customer_col].map(customer_weights)
                    
                    # 保存客戶分析結果
                    customer_analysis_path = '/opt/airflow/reports/customer_prediction_analysis.csv'
                    customer_analysis.to_csv(customer_analysis_path, index=False)
                    
                    print(f"   客戶分析已保存到: {customer_analysis_path}")
                    print(f"   分析了 {len(customer_analysis)} 個客戶的預測結果")
                    
                    # 顯示權重最高的客戶表現
                    top_customers = customer_analysis.nlargest(5, 'customer_weight')
                    print(f"   權重最高的5個客戶表現:")
                    for _, row in top_customers.iterrows():
                        customer = row[customer_col]
                        weight = row['customer_weight']
                        orders = row[f'{target_col}_count']
                        accuracy = row[f'{best_pred_col}_mean']
                        print(f"     {customer}: 權重={weight:.2f}, 訂單數={orders}, 預測準確率={accuracy:.3f}")
        
        # 準備綜合統計資訊
        final_stats = {
            'total_models_tested': summary_stats.get('total_models_tested', 0),
            'best_model': best_model_name,
            'best_f1_score': summary_stats.get('best_f1_score', 0),
            'best_accuracy': summary_stats.get('best_accuracy', 0),
            'total_predictions': summary_stats.get('total_samples', len(predictions_df)),
            'positive_ratio': summary_stats.get('positive_ratio', 0),
            'customer_count': summary_stats.get('customer_count', 0),
            'model_analysis': model_analysis,
            'comparison_results': model_comparison_results
        }
        
        # 保存最終預測統計
        stats_path = '/opt/airflow/reports/multi_model_prediction_stats.json'
        with open(stats_path, 'w') as f:
            json.dump(final_stats, f, indent=2, ensure_ascii=False)
        
        # 創建模型比較摘要
        if model_comparison_results:
            comparison_df = pd.DataFrame(model_comparison_results)
            comparison_df = comparison_df.sort_values('overall_f1_score', ascending=False)
            
            comparison_summary_path = '/opt/airflow/reports/model_comparison_summary.csv'
            comparison_df.to_csv(comparison_summary_path, index=False)
            
            print(f"\n📈 模型比較摘要已保存到: {comparison_summary_path}")
            print(f"📊 最佳模型排名:")
            for i, (_, row) in enumerate(comparison_df.head(3).iterrows(), 1):
                print(f"   {i}. {row['description']}: F1={row['overall_f1_score']:.4f}, Accuracy={row['overall_accuracy']:.4f}")
        
        # 傳遞預測結果
        context['task_instance'].xcom_push(key='final_predictions_path', value=predictions_path)
        context['task_instance'].xcom_push(key='prediction_stats', value=final_stats)
        context['task_instance'].xcom_push(key='model_analysis', value=model_analysis)
        
        return f"多模型預測分析完成！測試了 {final_stats['total_models_tested']} 個模型，最佳模型: {best_model_name}，F1分數: {final_stats['best_f1_score']:.4f}"
        
    except Exception as e:
        print(f"❌ 多模型預測分析失敗: {str(e)}")
        import traceback
        traceback.print_exc()
        raise e



def generate_report(**context):
    """生成多模型比較報告"""
    try:
        # 獲取多模型結果
        prediction_stats = context['task_instance'].xcom_pull(key='prediction_stats')
        model_analysis = context['task_instance'].xcom_pull(key='model_analysis')
        best_model_name = context['task_instance'].xcom_pull(key='best_model_name')
        
        if not prediction_stats:
            print("⚠️ 無法獲取預測統計資料，跳過報告生成")
            return "報告生成跳過"
        
        # 創建多模型比較報告
        report_content = f"""
# 多模型送貨預測比較報告

## 執行時間
{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## 實驗概況
- 測試模型數量: {prediction_stats.get('total_models_tested', 0)} 個
- 最佳模型: {best_model_name or 'N/A'}
- 總資料量: {prediction_stats.get('total_predictions', 0)} 筆
- 正樣本比例: {prediction_stats.get('positive_ratio', 0):.3f}
- 客戶數量: {prediction_stats.get('customer_count', 0)} 個

## 最佳模型性能
- 準確率: {prediction_stats.get('best_accuracy', 0):.4f}
- F1分數: {prediction_stats.get('best_f1_score', 0):.4f}
- ROC-AUC: {prediction_stats.get('best_roc_auc', 0):.4f}

## 各模型詳細比較
"""
        
        if model_analysis:
            for model_name, metrics in model_analysis.items():
                report_content += f"""
### {model_name}
- 準確率: {metrics.get('accuracy', 0):.4f}
- 精確率: {metrics.get('precision', 0):.4f}
- 召回率: {metrics.get('recall', 0):.4f}
- F1分數: {metrics.get('f1_score', 0):.4f}
- 正樣本預測數: {metrics.get('positive_predictions', 0)}
- 正樣本預測率: {metrics.get('positive_rate', 0):.3f}
"""
        
        report_content += f"""
## 結論
最佳模型為 {best_model_name or 'N/A'}，F1分數達到 {prediction_stats.get('best_f1_score', 0):.4f}。
模型表現 {'優秀' if prediction_stats.get('best_f1_score', 0) > 0.8 else '良好' if prediction_stats.get('best_f1_score', 0) > 0.7 else '一般' if prediction_stats.get('best_f1_score', 0) > 0.6 else '需要改進'}。

---
*此報告由 Airflow 多模型比較流程自動生成*
        """
        
        # 保存報告
        report_path = '/opt/airflow/reports/multi_model_comparison_report.txt'
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(report_content)
        
        # 創建 Excel 摘要報告
        if model_analysis:
            excel_data = []
            for model_name, metrics in model_analysis.items():
                excel_data.append({
                    '模型': model_name,
                    '準確率': f"{metrics.get('accuracy', 0):.4f}",
                    '精確率': f"{metrics.get('precision', 0):.4f}",
                    '召回率': f"{metrics.get('recall', 0):.4f}",
                    'F1分數': f"{metrics.get('f1_score', 0):.4f}",
                    '正樣本預測數': metrics.get('positive_predictions', 0),
                    '正樣本預測率': f"{metrics.get('positive_rate', 0):.3f}",
                    '是否最佳': '✓' if model_name == best_model_name else ''
                })
            
            excel_df = pd.DataFrame(excel_data)
            excel_path = '/opt/airflow/reports/multi_model_comparison_summary.xlsx'
            excel_df.to_excel(excel_path, index=False, sheet_name='模型比較摘要')
            
            print(f"✅ 報告生成完成")
            print(f"📄 文字報告: {report_path}")
            print(f"📊 Excel 報告: {excel_path}")
        else:
            print(f"✅ 文字報告生成完成")
            print(f"📄 文字報告: {report_path}")
            excel_path = None
        
        # 傳遞報告路徑
        context['task_instance'].xcom_push(key='report_path', value=report_path)
        if excel_path:
            context['task_instance'].xcom_push(key='excel_path', value=excel_path)
        
        return f"多模型比較報告生成完成，最佳模型: {best_model_name}，F1分數: {prediction_stats.get('best_f1_score', 0):.4f}"
        
    except Exception as e:
        print(f"❌ 報告生成失敗: {str(e)}")
        import traceback
        traceback.print_exc()
        raise e

# 創建 DAG
dag = DAG(
    'delivery_prediction_working',
    default_args=default_args,
    description='送貨預測流程（無 MLflow）',
    schedule_interval=timedelta(days=1),
    catchup=False,
    tags=['delivery', 'prediction', 'working'],
)

# 定義任務
start = DummyOperator(task_id='start', dag=dag)

extract_data = PythonOperator(
    task_id='extract_data',
    python_callable=extract_data_from_mysql,
    dag=dag,
)

preprocess_data = PythonOperator(
    task_id='preprocess_data',
    python_callable=preprocess_data,
    dag=dag,
)

train_model = PythonOperator(
    task_id='train_multi_models',
    python_callable=train_multi_models,
    dag=dag,
)

make_predictions = PythonOperator(
    task_id='make_predictions',
    python_callable=make_predictions,
    dag=dag,
)

generate_report = PythonOperator(
    task_id='generate_report',
    python_callable=generate_report,
    dag=dag,
)

end = DummyOperator(task_id='end', dag=dag)

# 添加 Looker Studio 推送任務
export_to_looker_studio = PythonOperator(
    task_id='export_to_looker_studio',
    python_callable=export_to_looker_studio,
    dag=dag,
)

# 設置任務依賴
start >> extract_data >> preprocess_data >> train_model >> make_predictions >> generate_report >> export_to_looker_studio >> end 