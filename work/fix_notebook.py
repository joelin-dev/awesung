# 修復 notebook 中的變數錯誤
# 這個腳本會幫助你修復 預測提貨.ipynb 中的問題

import pandas as pd

# 1. 首先載入資料
print("📁 載入資料...")
df = pd.read_excel(r"預測提貨\全數據_0724.xlsx")
print(f"原始資料形狀: {df.shape}")

# 2. 重新建立 df_model（按照 notebook 中的流程）
print("🔄 重新建立 df_model...")

# 地址清理函數
import re
def clean_address(address):
    if pd.isna(address):
        return address
    address = str(address).lower()
    address = re.sub(r'\brd\b', 'road', address)
    address = re.sub(r'\bave\b', 'avenue', address)
    address = re.sub(r'\bste\b', 'suite', address)
    address = re.sub(r'\bst\b', 'street', address)
    address = re.sub(r'\bdr\b', 'drive', address)
    address = re.sub(r'[^\w\s]', '', address)
    address = re.sub(r'\s+', ' ', address).strip()
    parts = address.split()
    if len(parts) > 2:
        address = ' '.join(parts[:3])
    return address

# 時間處理
df['pay_time_local'] = pd.to_datetime(df['pay_time_local'])
df['online_time_local'] = pd.to_datetime(df['online_time_local'])
df['shipper_address1_clean'] = df['shipper_address1'].apply(clean_address)

# 建立 df_new
df_new = df.copy()
df_new['pay_day_shift'] = df_new['pay_time_local'] - pd.Timedelta(hours=5)
df_new['custom_day'] = df_new['pay_day_shift'].dt.date
df_new['online_day'] = df_new['online_time_local'].dt.date
df_new['online_date'] = df_new['custom_day'] + pd.Timedelta(days=1)
df_new['next_day_online'] = (df_new['online_day'] == df_new['online_date']).astype(int)

# 建立 df_model
df_new['pay_hour'] = df_new['pay_time_local'].dt.hour
df_new['pay_weekday'] = df_new['pay_time_local'].dt.weekday

# 選定特徵欄位
categorical_features = [
    'shipper_address1_clean', 'shipper_state_or_province',
    'order_status', 'operation_status', '客人', 'package_type', 'shipper_name'
]

numeric_features = [
    'box_count', 'total_price', 'insurance_value', 'declared_value',
    'box_weight', 'box_volume_cbft', 'online_hours',
    'pay_hour', 'pay_weekday'
]

target_col = 'next_day_online'

# 建立 df_model
df_model = df_new[categorical_features + numeric_features + [target_col] + ['trk', 'online_date']].copy()

print(f"df_model 形狀: {df_model.shape}")
print(f"重要客戶數量: {df_model[df_model['客人'].isin(['COSTWAY', '艾威克斯', 'BG棒谷'])].shape[0]}")

# 3. 現在可以運行 MLflow 實驗
print("\n🚀 準備運行 MLflow 實驗...")
print("請在 notebook 中執行以下代碼：")
print("""
# ========== MLflow 實驗追蹤 ==========

# 1. 導入實驗模組
from run_experiments import run_mlflow_experiments, compare_experiments

# 2. 檢查資料
print("🔍 資料檢查:")
print(f"資料形狀: {df_model.shape}")
print(f"重要客戶數量: {df_model[df_model['客人'].isin(['COSTWAY', '艾威克斯', 'BG棒谷'])].shape[0]}")

# 3. 運行所有實驗
print("🚀 開始 MLflow 實驗...")
run_mlflow_experiments(df_model)

# 4. 比較實驗結果
print("📊 比較實驗結果...")
comparison_results = compare_experiments()

print("✅ 實驗完成！請查看 MLflow UI: http://localhost:5000")
""")

print("\n✅ 修復完成！現在你可以在 notebook 中使用 df_model 變數了。") 