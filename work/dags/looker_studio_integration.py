# looker_studio_integration.py
import json
import pandas as pd
import gspread
from datetime import datetime
from google.oauth2.service_account import Credentials
import os

class LookerStudioManager:
    def __init__(self, credentials_path=None):
        """初始化 Looker Studio 管理器"""
        if credentials_path:
            self.credentials = Credentials.from_service_account_file(
                credentials_path,
                scopes=[
                    'https://www.googleapis.com/auth/spreadsheets',
                    'https://www.googleapis.com/auth/drive'
                ]
            )
        else:
            # 使用環境變量中的憑證
            creds_json = os.getenv('GOOGLE_CREDENTIALS_JSON')
            if creds_json:
                self.credentials = Credentials.from_service_account_info(
                    json.loads(creds_json),
                    scopes=[
                        'https://www.googleapis.com/auth/spreadsheets',
                        'https://www.googleapis.com/auth/drive'
                    ]
                )
            else:
                raise Exception("需要提供 Google 憑證")
        
        self.gc = gspread.authorize(self.credentials)
    
    def create_or_get_spreadsheet(self, spreadsheet_name):
        """創建或獲取 Google Sheets"""
        try:
            # 嘗試打開現有的 spreadsheet
            spreadsheet = self.gc.open(spreadsheet_name)
            print(f"✅ 找到現有的 Google Sheets: {spreadsheet_name}")
        except gspread.SpreadsheetNotFound:
            # 創建新的 spreadsheet
            spreadsheet = self.gc.create(spreadsheet_name)
            print(f"✅ 創建新的 Google Sheets: {spreadsheet_name}")
        
        return spreadsheet
    
    def update_worksheet(self, spreadsheet, worksheet_name, data_df, clear_existing=True):
        """更新工作表數據"""
        try:
            # 獲取或創建工作表
            try:
                worksheet = spreadsheet.worksheet(worksheet_name)
                print(f"✅ 找到工作表: {worksheet_name}")
            except gspread.WorksheetNotFound:
                worksheet = spreadsheet.add_worksheet(title=worksheet_name, rows=1000, cols=20)
                print(f"✅ 創建工作表: {worksheet_name}")
            
            # 清空現有數據
            if clear_existing:
                worksheet.clear()
            
            # 準備數據
            data_list = [data_df.columns.tolist()] + data_df.values.tolist()
            
            # 更新數據
            worksheet.update('A1', data_list)
            
            print(f"✅ 成功更新工作表 {worksheet_name}，共 {len(data_df)} 行數據")
            return True
            
        except Exception as e:
            print(f"❌ 更新工作表失敗: {str(e)}")
            return False
    
    def create_dashboard_sheets(self, spreadsheet_name):
        """創建 Looker Studio 儀表板所需的 Google Sheets"""
        try:
            spreadsheet = self.create_or_get_spreadsheet(spreadsheet_name)
            
            # 創建 4 個工作表
            worksheets = {}
            
            # 1. 模型性能對比
            model_performance_df = pd.DataFrame(columns=[
                '更新時間', '模型名稱', 'F1分數', '準確率', '精確率', '召回率', 'ROC_AUC', '訓練時間'
            ])
            self.update_worksheet(spreadsheet, '模型性能對比', model_performance_df)
            worksheets['model_performance'] = '模型性能對比'
            
            # 2. 客戶分析
            customer_analysis_df = pd.DataFrame(columns=[
                '更新時間', '客戶名稱', '訂單數量', '成功訂單', '成功率', '平均訂單金額', '平均包裹數量', '預測準確率'
            ])
            self.update_worksheet(spreadsheet, '客戶分析', customer_analysis_df)
            worksheets['customer_analysis'] = '客戶分析'
            
            # 3. 時間趨勢
            time_trends_df = pd.DataFrame(columns=[
                '更新時間', '日期', '訂單數量', '成功訂單', '成功率', '總金額', '平均準確率'
            ])
            self.update_worksheet(spreadsheet, '時間趨勢', time_trends_df)
            worksheets['time_trends'] = '時間趨勢'
            
            # 4. 執行狀態
            execution_status_df = pd.DataFrame(columns=[
                '執行時間', '任務名稱', '執行狀態', '執行時長', '數據量', '錯誤信息'
            ])
            self.update_worksheet(spreadsheet, '執行狀態', execution_status_df)
            worksheets['execution_status'] = '執行狀態'
            
            print(f"✅ 成功創建 Looker Studio 儀表板 Google Sheets: {spreadsheet_name}")
            return spreadsheet, worksheets
            
        except Exception as e:
            print(f"❌ 創建儀表板 Sheets 失敗: {str(e)}")
            return None, None

def export_to_looker_studio(**context):
    """Airflow 任務：將數據推送到 Looker Studio"""
    try:
        import os
        from datetime import datetime
        
        print("📊 開始推送數據到 Looker Studio...")
        
        # 獲取配置
        credentials_path = os.getenv('GOOGLE_CREDENTIALS_PATH')
        spreadsheet_name = os.getenv('LOOKER_STUDIO_SPREADSHEET_NAME', '送貨預測儀表板')
        
        # 初始化 Looker Studio 管理器
        looker_manager = LookerStudioManager(credentials_path)
        
        # 創建或獲取 Google Sheets
        spreadsheet, worksheets = looker_manager.create_dashboard_sheets(spreadsheet_name)
        
        if not spreadsheet:
            raise Exception("無法創建 Google Sheets")
        
        execution_time = datetime.now()
        
        # 1. 上傳模型性能數據
        if 'model_performance' in worksheets:
            excel_path = context['task_instance'].xcom_pull(key='excel_path')
            if excel_path and os.path.exists(excel_path):
                print("📊 上傳模型性能數據...")
                model_performance = pd.read_excel(excel_path)
                
                # 添加更新時間列
                model_performance['更新時間'] = execution_time
                
                # 重新排列列順序
                columns_order = ['更新時間', '模型名稱', 'F1分數', '準確率', '精確率', '召回率', 'ROC_AUC', '訓練時間']
                model_performance = model_performance[columns_order]
                
                looker_manager.update_worksheet(
                    spreadsheet, 
                    worksheets['model_performance'], 
                    model_performance
                )
        
        # 2. 上傳客戶分析數據
        if 'customer_analysis' in worksheets:
            predictions_path = context['task_instance'].xcom_pull(key='predictions_path')
            if predictions_path and os.path.exists(predictions_path):
                print("👥 上傳客戶分析數據...")
                predictions_df = pd.read_csv(predictions_path)
                
                # 客戶層級摘要
                customer_col = '客人' if '客人' in predictions_df.columns else 'customer_name'
                if customer_col in predictions_df.columns:
                    customer_summary = predictions_df.groupby(customer_col).agg({
                        'next_day_online': ['count', 'sum', 'mean'],
                        'total_price': ['mean', 'sum'],
                        'box_count': ['mean', 'sum']
                    }).round(4)
                    
                    customer_summary.columns = ['_'.join(col).strip() for col in customer_summary.columns]
                    customer_summary = customer_summary.reset_index()
                    
                    # 重命名列
                    customer_summary = customer_summary.rename(columns={
                        customer_col: '客戶名稱',
                        'next_day_online_count': '訂單數量',
                        'next_day_online_sum': '成功訂單',
                        'next_day_online_mean': '成功率',
                        'total_price_mean': '平均訂單金額',
                        'total_price_sum': '總金額',
                        'box_count_mean': '平均包裹數量'
                    })
                    
                    # 添加更新時間
                    customer_summary['更新時間'] = execution_time
                    
                    # 重新排列列順序
                    columns_order = ['更新時間', '客戶名稱', '訂單數量', '成功訂單', '成功率', '平均訂單金額', '平均包裹數量']
                    customer_summary = customer_summary[columns_order]
                    
                    looker_manager.update_worksheet(
                        spreadsheet, 
                        worksheets['customer_analysis'], 
                        customer_summary
                    )
        
        # 3. 上傳時間趨勢數據
        if 'time_trends' in worksheets:
            if predictions_path and os.path.exists(predictions_path):
                print("📈 上傳時間趨勢數據...")
                predictions_df = pd.read_csv(predictions_path)
                
                if 'pay_time_local' in predictions_df.columns:
                    # 按日期統計
                    predictions_df['date'] = pd.to_datetime(predictions_df['pay_time_local']).dt.date
                    daily_stats = predictions_df.groupby('date').agg({
                        'next_day_online': ['count', 'sum', 'mean'],
                        'total_price': 'sum',
                        'box_count': 'sum'
                    }).round(4)
                    
                    daily_stats.columns = ['_'.join(col).strip() for col in daily_stats.columns]
                    daily_stats = daily_stats.reset_index()
                    
                    # 重命名列
                    daily_stats = daily_stats.rename(columns={
                        'date': '日期',
                        'next_day_online_count': '訂單數量',
                        'next_day_online_sum': '成功訂單',
                        'next_day_online_mean': '成功率',
                        'total_price_sum': '總金額',
                        'box_count_sum': '總包裹數'
                    })
                    
                    # 添加更新時間
                    daily_stats['更新時間'] = execution_time
                    
                    # 重新排列列順序
                    columns_order = ['更新時間', '日期', '訂單數量', '成功訂單', '成功率', '總金額']
                    daily_stats = daily_stats[columns_order]
                    
                    looker_manager.update_worksheet(
                        spreadsheet, 
                        worksheets['time_trends'], 
                        daily_stats
                    )
        
        # 4. 上傳執行狀態
        if 'execution_status' in worksheets:
            print("📋 上傳執行狀態...")
            execution_data = pd.DataFrame([{
                '執行時間': execution_time,
                '任務名稱': '送貨預測完整流程',
                '執行狀態': '成功',
                '執行時長': 0,  # 可以從 context 獲取實際時長
                '數據量': len(predictions_df) if 'predictions_df' in locals() else 0,
                '錯誤信息': ''
            }])
            
            looker_manager.update_worksheet(
                spreadsheet, 
                worksheets['execution_status'], 
                execution_data
            )
        
        # 獲取 Google Sheets URL
        spreadsheet_url = f"https://docs.google.com/spreadsheets/d/{spreadsheet.id}"
        
        print("✅ Looker Studio 數據推送完成")
        print(f" Google Sheets URL: {spreadsheet_url}")
        
        # 傳遞結果
        context['task_instance'].xcom_push(key='looker_studio_updated', value=True)
        context['task_instance'].xcom_push(key='spreadsheet_url', value=spreadsheet_url)
        context['task_instance'].xcom_push(key='spreadsheet_id', value=spreadsheet.id)
        
        return f"Looker Studio 數據推送成功，Google Sheets URL: {spreadsheet_url}"
        
    except Exception as e:
        print(f"❌ Looker Studio 推送失敗: {str(e)}")
        import traceback
        traceback.print_exc()
        raise e


