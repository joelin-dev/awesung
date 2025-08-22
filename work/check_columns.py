import pandas as pd

# 檢查 df_onfleet_expanded 的欄位名稱
print("df_onfleet_expanded 的欄位名稱:")
print("=" * 50)
try:
    print(df_onfleet_expanded.columns.tolist())
    print(f"\n總共有 {len(df_onfleet_expanded.columns)} 個欄位")
    
    # 顯示前幾行資料
    print("\n前5行資料:")
    print("=" * 50)
    print(df_onfleet_expanded.head())
    
    # 檢查是否有包含 'tracking' 或 'number' 的欄位
    tracking_related_cols = [col for col in df_onfleet_expanded.columns 
                           if 'tracking' in col.lower() or 'number' in col.lower() or 'trk' in col.lower()]
    if tracking_related_cols:
        print(f"\n可能的追蹤號碼欄位: {tracking_related_cols}")
    
except NameError:
    print("❌ 錯誤：df_onfleet_expanded 未定義")
    print("請確保您已經載入或定義了 df_onfleet_expanded dataframe") 