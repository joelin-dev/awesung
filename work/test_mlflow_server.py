#!/usr/bin/env python3
"""
MLflow 服務器測試和報告生成腳本
"""

import mlflow
import pandas as pd
import os
import requests
import socket
from pathlib import Path
import json

def check_mlflow_server(host="localhost", port=5000):
    """檢查MLflow服務器是否運行"""
    try:
        response = requests.get(f"http://{host}:{port}", timeout=5)
        if response.status_code == 200:
            return True, "服務器正在運行"
        else:
            return False, f"服務器響應異常: {response.status_code}"
    except requests.exceptions.ConnectionError:
        return False, "無法連接到服務器"
    except Exception as e:
        return False, f"檢查失敗: {e}"

def get_local_ip():
    """獲取本地IP地址"""
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

def analyze_mlflow_experiments():
    """分析MLflow實驗"""
    try:
        # 獲取所有實驗
        experiments = mlflow.search_experiments()
        
        if not experiments:
            return "沒有找到實驗"
        
        analysis_results = []
        
        for exp in experiments:
            try:
                # 獲取實驗運行
                runs = mlflow.search_runs(experiment_ids=[exp.experiment_id])
                
                if len(runs) == 0:
                    continue
                
                # 分析指標
                metrics = ['metrics.overall_accuracy', 'metrics.overall_f1_score', 
                          'metrics.overall_roc_auc', 'metrics.overall_precision', 
                          'metrics.overall_recall']
                
                exp_summary = {
                    'experiment_name': exp.name,
                    'experiment_id': exp.experiment_id,
                    'total_runs': len(runs),
                    'best_f1': runs['metrics.overall_f1_score'].max() if 'metrics.overall_f1_score' in runs.columns else None,
                    'best_accuracy': runs['metrics.overall_accuracy'].max() if 'metrics.overall_accuracy' in runs.columns else None,
                    'best_roc_auc': runs['metrics.overall_roc_auc'].max() if 'metrics.overall_roc_auc' in runs.columns else None,
                    'latest_run': runs['start_time'].max() if 'start_time' in runs.columns else None
                }
                
                analysis_results.append(exp_summary)
                
            except Exception as e:
                print(f"分析實驗 {exp.name} 時出錯: {e}")
                continue
        
        return analysis_results
        
    except Exception as e:
        return f"分析實驗時出錯: {e}"

def generate_html_report(analysis_results, local_ip):
    """生成HTML報告"""
    
    if isinstance(analysis_results, str):
        # 錯誤情況
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>MLflow 狀態報告</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                .header {{ background-color: #2196F3; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
                .status {{ padding: 15px; border-radius: 5px; margin: 10px 0; }}
                .success {{ background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }}
                .error {{ background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }}
                .info {{ background-color: #d1ecf1; color: #0c5460; border: 1px solid #bee5eb; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #f2f2f2; font-weight: bold; }}
                .metric {{ font-weight: bold; color: #2196F3; }}
                .link {{ color: #2196F3; text-decoration: none; }}
                .link:hover {{ text-decoration: underline; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 MLflow 狀態報告</h1>
                    <p>生成時間: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="status error">
                    <h3>❌ 分析失敗</h3>
                    <p>{analysis_results}</p>
                </div>
                
                <div class="status info">
                    <h3>📋 訪問信息</h3>
                    <p><strong>本地訪問:</strong> <a href="http://localhost:5000" class="link">http://localhost:5000</a></p>
                    <p><strong>外部訪問:</strong> <a href="http://{local_ip}:5000" class="link">http://{local_ip}:5000</a></p>
                </div>
            </div>
        </body>
        </html>
        """
    else:
        # 成功情況
        experiments_table = ""
        if analysis_results:
            experiments_table = """
            <table>
                <tr>
                    <th>實驗名稱</th>
                    <th>運行次數</th>
                    <th>最佳F1分數</th>
                    <th>最佳準確率</th>
                    <th>最佳ROC-AUC</th>
                    <th>最新運行</th>
                </tr>
            """
            
            for exp in analysis_results:
                experiments_table += f"""
                <tr>
                    <td>{exp['experiment_name']}</td>
                    <td>{exp['total_runs']}</td>
                                    <td class="metric">{f"{exp['best_f1']:.4f}" if exp['best_f1'] is not None else 'N/A'}</td>
                <td class="metric">{f"{exp['best_accuracy']:.4f}" if exp['best_accuracy'] is not None else 'N/A'}</td>
                <td class="metric">{f"{exp['best_roc_auc']:.4f}" if exp['best_roc_auc'] is not None else 'N/A'}</td>
                    <td>{exp['latest_run'] if exp['latest_run'] else 'N/A'}</td>
                </tr>
                """
            
            experiments_table += "</table>"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>MLflow 狀態報告</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                .header {{ background-color: #2196F3; color: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; }}
                .status {{ padding: 15px; border-radius: 5px; margin: 10px 0; }}
                .success {{ background-color: #d4edda; color: #155724; border: 1px solid #c3e6cb; }}
                .error {{ background-color: #f8d7da; color: #721c24; border: 1px solid #f5c6cb; }}
                .info {{ background-color: #d1ecf1; color: #0c5460; border: 1px solid #bee5eb; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th, td {{ border: 1px solid #ddd; padding: 12px; text-align: left; }}
                th {{ background-color: #f2f2f2; font-weight: bold; }}
                .metric {{ font-weight: bold; color: #2196F3; }}
                .link {{ color: #2196F3; text-decoration: none; }}
                .link:hover {{ text-decoration: underline; }}
                .summary {{ display: flex; justify-content: space-around; margin: 20px 0; }}
                .summary-item {{ text-align: center; padding: 20px; background-color: #f8f9fa; border-radius: 5px; flex: 1; margin: 0 10px; }}
                .summary-number {{ font-size: 2em; font-weight: bold; color: #2196F3; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 MLflow 狀態報告</h1>
                    <p>生成時間: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="summary">
                    <div class="summary-item">
                        <div class="summary-number">{len(analysis_results)}</div>
                        <div>實驗數量</div>
                    </div>
                    <div class="summary-item">
                        <div class="summary-number">{sum(exp['total_runs'] for exp in analysis_results)}</div>
                        <div>總運行次數</div>
                    </div>
                    <div class="summary-item">
                        <div class="summary-number">{f"{max(exp['best_f1'] for exp in analysis_results if exp['best_f1'] is not None):.4f}" if any(exp['best_f1'] is not None for exp in analysis_results) else 'N/A'}</div>
                        <div>最佳F1分數</div>
                    </div>
                </div>
                
                <div class="status info">
                    <h3>📋 訪問信息</h3>
                    <p><strong>本地訪問:</strong> <a href="http://localhost:5000" class="link">http://localhost:5000</a></p>
                    <p><strong>外部訪問:</strong> <a href="http://{local_ip}:5000" class="link">http://{local_ip}:5000</a></p>
                </div>
                
                <h2>📊 實驗概覽</h2>
                {experiments_table}
                
                <div class="status success">
                    <h3>✅ 系統狀態</h3>
                    <p>MLflow實驗系統運行正常，可以開始展示您的實驗結果！</p>
                </div>
            </div>
        </body>
        </html>
        """
    
    return html_content

def main():
    """主函數"""
    print("🔍 MLflow 服務器狀態檢查...")
    print("="*50)
    
    # 獲取本地IP
    local_ip = get_local_ip()
    print(f"📍 您的本地IP地址: {local_ip}")
    
    # 檢查服務器狀態
    server_running, server_status = check_mlflow_server()
    print(f"🌐 服務器狀態: {'✅ 運行中' if server_running else '❌ 未運行'}")
    print(f"📋 狀態詳情: {server_status}")
    
    # 分析實驗
    print("\n📊 分析MLflow實驗...")
    analysis_results = analyze_mlflow_experiments()
    
    # 生成報告
    print("\n📝 生成HTML報告...")
    html_content = generate_html_report(analysis_results, local_ip)
    
    # 保存報告
    report_file = "mlflow_status_report.html"
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    print(f"✅ HTML報告已生成: {report_file}")
    
    # 顯示摘要
    print("\n📋 摘要:")
    if isinstance(analysis_results, list):
        print(f"  - 實驗數量: {len(analysis_results)}")
        print(f"  - 總運行次數: {sum(exp['total_runs'] for exp in analysis_results)}")
        if any(exp['best_f1'] is not None for exp in analysis_results):
            best_f1 = max(exp['best_f1'] for exp in analysis_results if exp['best_f1'] is not None)
            print(f"  - 最佳F1分數: {best_f1:.4f}")
    
    print(f"  - 本地訪問: http://localhost:5000")
    print(f"  - 外部訪問: http://{local_ip}:5000")
    
    if not server_running:
        print("\n💡 建議:")
        print("  1. 運行 'start_mlflow.bat' 啟動服務器")
        print("  2. 或運行 'python start_mlflow_server.py'")
        print("  3. 或手動執行: mlflow ui --host 0.0.0.0 --port 5000")
    
    print(f"\n📄 詳細報告: {report_file}")

if __name__ == "__main__":
    main() 