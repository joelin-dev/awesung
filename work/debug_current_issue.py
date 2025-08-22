# 調試當前的 MLflow 問題
import pandas as pd
import numpy as np
import re
import mlflow.utils.validation

print("🔍 調試當前的 MLflow 問題...")

# 創建測試資料
np.random.seed(42)
n_samples = 100

test_data = pd.DataFrame({
    'shipper_address1_clean': np.random.choice(['address1', 'address2'], n_samples),
    'shipper_state_or_province': np.random.choice(['CA', 'NJ'], n_samples),
    '客人': np.random.choice(['COSTWAY', 'Customer_B', 'Customer_C'], n_samples),
    'package_type': np.random.choice(['type1', 'type2'], n_samples),
    'shipper_name': np.random.choice(['shipper1', 'shipper2'], n_samples),
    'box_count': np.random.randint(1, 5, n_samples),
    'total_price': np.random.uniform(10, 500, n_samples),
    'insurance_value': np.random.uniform(0, 200, n_samples),
    'declared_value': np.random.uniform(0, 500, n_samples),
    'box_weight': np.random.uniform(1, 20, n_samples),
    'box_volume_cbft': np.random.uniform(0.1, 5, n_samples),
    'pay_hour': np.random.randint(0, 24, n_samples),
    'pay_weekday': np.random.randint(0, 7, n_samples),
    'next_day_online': np.random.choice([0, 1], n_samples),
    'trk': [f'trk_{i}' for i in range(n_samples)],
    'online_date': pd.date_range('2025-01-01', periods=n_samples, freq='D')
})

print(f"測試資料形狀: {test_data.shape}")
print(f"客戶分佈: {test_data['客人'].value_counts().to_dict()}")

# 模擬權重計算邏輯
customer_counts = test_data['客人'].value_counts()
total_orders = len(test_data)

customer_weights = {}
customer_mapping = {}

for i, (customer, count) in enumerate(customer_counts.items()):
    customer_id = f"customer_{i+1:03d}"
    customer_mapping[customer] = customer_id
    
    weight = min(5.0, max(1.0, (count / total_orders) * 20))
    customer_weights[customer_id] = weight

print(f"\n📊 客戶權重計算結果:")
for customer, customer_id in customer_mapping.items():
    weight = customer_weights[customer_id]
    print(f"  {customer_id}: {customer} (權重: {weight:.2f})")

# 測試所有參數名稱
print(f"\n🔍 測試所有參數名稱:")
all_param_names = []

# 基本參數
all_param_names.extend([
    "model_type",
    "customer_weighting", 
    "customer_order_features",
    "weight_calculation_method"
])

# 權重參數
for customer_id, weight in customer_weights.items():
    param_name = f"weight_{customer_id}"
    all_param_names.append(param_name)

# 客戶映射標籤
for customer, customer_id in customer_mapping.items():
    tag_name = f"customer_mapping_{customer_id}"
    all_param_names.append(tag_name)

print(f"總共 {len(all_param_names)} 個參數名稱:")
for i, param_name in enumerate(all_param_names):
    try:
        mlflow.utils.validation._validate_param_name(param_name, "test")
        print(f"  {i+1:2d}. ✅ '{param_name}'")
    except Exception as e:
        print(f"  {i+1:2d}. ❌ '{param_name}' - {e}")

print(f"\n💡 可能的原因:")
print("1. 參數名稱太長")
print("2. 包含特殊字符")
print("3. 以數字開頭")
print("4. 包含空格或其他無效字符") 