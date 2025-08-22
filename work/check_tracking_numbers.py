import pandas as pd

# 要檢查的單號
tracking_numbers = [
    'FA795319702RP',
    'FA584116801RP', 
    'XM0157748055500897',
    'XM0194214357402575',
    'XM0157520571758866'
]

# 假設您已經有 df_onfleet_expanded，請在這裡載入或定義它
# 例如：df_onfleet_expanded = your_existing_dataframe

# 檢查每個單號是否存在
print("檢查結果:")
print("=" * 50)

# 檢查 df_onfleet_expanded 是否存在
try:
    # 檢查在 FA 欄位中搜尋
    for tracking_number in tracking_numbers:
        # 在 FA 欄位中搜尋
        found_in_fa = df_onfleet_expanded['FA'].str.contains(tracking_number, na=False).any()
        
        if found_in_fa:
            print(f"✅ {tracking_number} - 在 df_onfleet_expanded 中找到")
            # 顯示找到的記錄
            found_records = df_onfleet_expanded[df_onfleet_expanded['FA'].str.contains(tracking_number, na=False)]
            print(f"   找到 {len(found_records)} 筆記錄")
            print(f"   記錄內容:")
            for idx, record in found_records.iterrows():
                print(f"   - 索引 {idx}: {record['FA']}")
        else:
            print(f"❌ {tracking_number} - 在 df_onfleet_expanded 中未找到")

    print("\n" + "=" * 50)
    print(f"總共檢查了 {len(tracking_numbers)} 個單號")
    print(f"df_onfleet_expanded 總共有 {len(df_onfleet_expanded)} 筆記錄")
    
except NameError:
    print("❌ 錯誤：df_onfleet_expanded 未定義")
    print("請確保您已經載入或定義了 df_onfleet_expanded dataframe")
    print("\n您可以在 Jupyter notebook 中執行以下代碼來檢查：")
    print("=" * 50)
    print("for tracking_number in tracking_numbers:")
    print("    found = df_onfleet_expanded['FA'].str.contains(tracking_number, na=False).any()")
    print("    print(f'{tracking_number}: {\"找到\" if found else \"未找到\"}')") 