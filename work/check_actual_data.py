# 檢查實際數據中的客戶名稱
import pandas as pd
import numpy as np
import mlflow.utils.validation

print("🔍 檢查實際數據中的客戶名稱...")

# 嘗試讀取實際數據
try:
    df = pd.read_excel('costway_data.xlsx')
    print(f"✅ 成功讀取 'costway_data.xlsx'，形狀: {df.shape}")
    
    if '客人' in df.columns:
        print(f"\n📋 客戶名稱統計:")
        customer_counts = df['客人'].value_counts()
        print(f"總客戶數量: {len(customer_counts)}")
        
        print(f"\n🔍 所有客戶名稱:")
        for i, (customer, count) in enumerate(customer_counts.items()):
            print(f"  {i+1:2d}. '{customer}' ({count}筆)")
            
            # 檢查客戶名稱是否包含特殊字符
            if pd.isna(customer):
                print(f"      ❌ 空值")
            elif not isinstance(customer, str):
                print(f"      ❌ 非字符串類型: {type(customer)}")
            else:
                # 檢查是否包含特殊字符
                special_chars = []
                for char in customer:
                    if ord(char) > 127 or char in [' ', '\t', '\n', '\r']:
                        special_chars.append(char)
                
                if special_chars:
                    print(f"      ⚠️ 包含特殊字符: {special_chars}")
                else:
                    print(f"      ✅ 正常")
        
        # 測試權重計算邏輯
        print(f"\n🧪 測試權重計算邏輯:")
        total_orders = len(df)
        customer_weights = {}
        customer_mapping = {}
        
        for i, (customer, count) in enumerate(customer_counts.items()):
            customer_id = f"customer_{i+1:03d}"
            customer_mapping[customer] = customer_id
            
            weight = min(5.0, max(1.0, (count / total_orders) * 20))
            customer_weights[customer_id] = weight
            
            print(f"  {customer_id}: '{customer}' (權重: {weight:.2f}, 訂單量: {count})")
            
            # 測試參數名稱
            param_name = f"weight_{customer_id}"
            try:
                mlflow.utils.validation._validate_param_name(param_name, "test")
                print(f"      ✅ 參數名稱有效: '{param_name}'")
            except Exception as e:
                print(f"      ❌ 參數名稱無效: '{param_name}' - {e}")
            
            # 測試標籤名稱
            tag_name = f"customer_mapping_{customer_id}"
            try:
                mlflow.utils.validation._validate_param_name(tag_name, "test")
                print(f"      ✅ 標籤名稱有效: '{tag_name}'")
            except Exception as e:
                print(f"      ❌ 標籤名稱無效: '{tag_name}' - {e}")
    
    else:
        print("❌ 數據中沒有 '客人' 欄位")
        print(f"可用欄位: {list(df.columns)}")
        
except Exception as e:
    print(f"❌ 讀取數據失敗: {e}")
    import traceback
    traceback.print_exc() 