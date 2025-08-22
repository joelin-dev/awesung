#!/usr/bin/env python3
"""
MLflow UI 服務器啟動腳本
讓您的MLflow實驗可以展示給別人看
"""

import subprocess
import sys
import time
import webbrowser
from pathlib import Path

def start_mlflow_server(host="0.0.0.0", port=5000, backend_store_uri=None):
    """
    啟動MLflow UI服務器
    
    Args:
        host: 主機地址，0.0.0.0表示允許外部訪問
        port: 端口號
        backend_store_uri: MLflow存儲URI，默認為本地mlruns目錄
    """
    
    # 設置默認的backend_store_uri
    if backend_store_uri is None:
        current_dir = Path.cwd()
        backend_store_uri = f"file:///{current_dir}/mlruns"
    
    print("🚀 啟動MLflow UI服務器...")
    print(f"📁 數據存儲位置: {backend_store_uri}")
    print(f"🌐 服務器地址: http://{host}:{port}")
    print(f"🔗 本地訪問: http://localhost:{port}")
    print(f"🌍 外部訪問: http://[您的IP地址]:{port}")
    print("\n" + "="*50)
    
    # 構建命令
    cmd = [
        "mlflow", "ui",
        "--host", host,
        "--port", str(port),
        "--backend-store-uri", backend_store_uri
    ]
    
    try:
        # 啟動服務器
        print("正在啟動服務器...")
        process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        
        # 等待服務器啟動
        time.sleep(3)
        
        # 檢查服務器是否成功啟動
        if process.poll() is None:
            print("✅ MLflow UI服務器已成功啟動！")
            print(f"📊 請在瀏覽器中打開: http://localhost:{port}")
            print("💡 其他人可以通過 http://[您的IP地址]:{port} 訪問")
            print("\n按 Ctrl+C 停止服務器")
            
            # 自動打開瀏覽器
            try:
                webbrowser.open(f"http://localhost:{port}")
            except:
                pass
            
            # 等待用戶停止
            try:
                process.wait()
            except KeyboardInterrupt:
                print("\n🛑 正在停止服務器...")
                process.terminate()
                process.wait()
                print("✅ 服務器已停止")
        else:
            stdout, stderr = process.communicate()
            print("❌ 服務器啟動失敗:")
            print(f"錯誤信息: {stderr.decode()}")
            
    except FileNotFoundError:
        print("❌ 找不到mlflow命令")
        print("請確保已安裝MLflow: pip install mlflow")
    except Exception as e:
        print(f"❌ 啟動失敗: {e}")

def get_local_ip():
    """獲取本地IP地址"""
    import socket
    try:
        # 連接到外部地址來獲取本地IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "localhost"

if __name__ == "__main__":
    # 獲取本地IP
    local_ip = get_local_ip()
    
    print("🔧 MLflow UI 服務器啟動工具")
    print("="*50)
    print(f"📍 您的本地IP地址: {local_ip}")
    print("="*50)
    
    # 檢查參數
    host = "0.0.0.0"
    port = 5000
    
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
    
    if len(sys.argv) > 2:
        host = sys.argv[2]
    
    # 啟動服務器
    start_mlflow_server(host=host, port=port) 