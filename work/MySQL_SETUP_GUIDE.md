# MySQL安裝和設置指南

## 🔍 當前狀態檢查

根據測試結果，您的系統上**沒有安裝MySQL**或MySQL服務沒有運行。

## 📥 MySQL安裝選項

### **選項1：安裝MySQL Server（推薦）**

#### 1. 下載MySQL
- 訪問：https://dev.mysql.com/downloads/mysql/
- 下載 "MySQL Community Server"
- 選擇 Windows (x86, 64-bit) 版本

#### 2. 安裝步驟
```bash
# 1. 運行安裝程序
# 2. 選擇 "Developer Default" 或 "Server only"
# 3. 設置root密碼（請記住這個密碼）
# 4. 完成安裝
```

#### 3. 啟動MySQL服務
```bash
# 方法1：使用服務管理器
services.msc
# 找到 "MySQL80" 服務，右鍵啟動

# 方法2：使用命令行
net start MySQL80
```

### **選項2：使用XAMPP（簡單快速）**

#### 1. 下載XAMPP
- 訪問：https://www.apachefriends.org/
- 下載XAMPP for Windows

#### 2. 安裝和啟動
```bash
# 1. 安裝XAMPP
# 2. 啟動XAMPP Control Panel
# 3. 點擊 "Start" 按鈕啟動MySQL
```

#### 3. 設置密碼
```bash
# 1. 打開 http://localhost/phpmyadmin
# 2. 點擊 "User accounts"
# 3. 為root用戶設置密碼
```

### **選項3：使用Docker（開發環境）**

#### 1. 安裝Docker Desktop
- 下載：https://www.docker.com/products/docker-desktop

#### 2. 運行MySQL容器
```bash
# 拉取MySQL鏡像
docker pull mysql:8.0

# 運行MySQL容器
docker run --name mysql-delivery -e MYSQL_ROOT_PASSWORD=password -e MYSQL_DATABASE=delivery_db -p 3306:3306 -d mysql:8.0

# 檢查容器狀態
docker ps
```

## 🔧 安裝後的設置

### **1. 創建資料庫和表**

無論使用哪種安裝方式，都需要創建資料庫和表：

```sql
-- 連接到MySQL
mysql -u root -p

-- 創建資料庫
CREATE DATABASE delivery_db;
USE delivery_db;

-- 創建orders表
CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id VARCHAR(100),
    shipper_name VARCHAR(200),
    shipper_address1 TEXT,
    shipper_state_or_province VARCHAR(50),
    package_type VARCHAR(50),
    box_count INT,
    total_price DECIMAL(10,2),
    insurance_value DECIMAL(10,2),
    declared_value DECIMAL(10,2),
    box_weight DECIMAL(10,2),
    box_volume_cbft DECIMAL(10,2),
    pay_time DATETIME,
    online_time_local DATETIME,
    online_date DATE,
    pay_time_local DATETIME,
    INDEX idx_pay_time (pay_time),
    INDEX idx_customer_id (customer_id)
);

-- 插入示例數據
INSERT INTO orders (
    customer_id, shipper_name, shipper_address1, shipper_state_or_province,
    package_type, box_count, total_price, insurance_value, declared_value,
    box_weight, box_volume_cbft, pay_time, online_time_local, online_date, pay_time_local
) VALUES 
('COSTWAY', 'Costway Inc', '123 Main St, New York, NY', 'NY', 'Standard', 2, 150.00, 10.00, 160.00, 25.5, 2.5, '2024-01-15 14:30:00', '2024-01-16 09:15:00', '2024-01-16', '2024-01-15 14:30:00'),
('艾威克斯', '艾威克斯公司', '456 Oak Ave, Los Angeles, CA', 'CA', 'Express', 1, 89.99, 5.00, 94.99, 12.3, 1.2, '2024-01-15 10:15:00', '2024-01-15 16:45:00', '2024-01-15', '2024-01-15 10:15:00'),
('BG棒谷', 'BG棒谷貿易', '789 Pine Rd, Chicago, IL', 'IL', 'Standard', 3, 299.99, 20.00, 319.99, 45.7, 4.8, '2024-01-15 16:45:00', '2024-01-17 11:30:00', '2024-01-17', '2024-01-15 16:45:00');
```

### **2. 更新環境變數**

創建 `.env` 文件（如果還沒有）：

```env
# MySQL資料庫連接配置
DB_HOST=localhost
DB_PORT=3306
DB_NAME=delivery_db
DB_USER=root
DB_PASSWORD=your_actual_password
MYSQL_CONN_ID=mysql_default

# Airflow配置
AIRFLOW_HOME=C:\awesung\work\airflow
```

### **3. 測試連接**

安裝完成後，運行測試：

```bash
python check_mysql_connection.py
```

## 🚀 快速安裝腳本

如果您選擇Docker方式，可以使用以下腳本：

```bash
# 創建docker-compose.yml
cat > docker-compose.yml << EOF
version: '3.8'
services:
  mysql:
    image: mysql:8.0
    container_name: mysql-delivery
    environment:
      MYSQL_ROOT_PASSWORD: password
      MYSQL_DATABASE: delivery_db
    ports:
      - "3306:3306"
    volumes:
      - mysql_data:/var/lib/mysql
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql
    restart: unless-stopped

volumes:
  mysql_data:
EOF

# 創建初始化SQL文件
cat > init.sql << EOF
USE delivery_db;

CREATE TABLE orders (
    order_id INT PRIMARY KEY AUTO_INCREMENT,
    customer_id VARCHAR(100),
    shipper_name VARCHAR(200),
    shipper_address1 TEXT,
    shipper_state_or_province VARCHAR(50),
    package_type VARCHAR(50),
    box_count INT,
    total_price DECIMAL(10,2),
    insurance_value DECIMAL(10,2),
    declared_value DECIMAL(10,2),
    box_weight DECIMAL(10,2),
    box_volume_cbft DECIMAL(10,2),
    pay_time DATETIME,
    online_time_local DATETIME,
    online_date DATE,
    pay_time_local DATETIME,
    INDEX idx_pay_time (pay_time),
    INDEX idx_customer_id (customer_id)
);

INSERT INTO orders (
    customer_id, shipper_name, shipper_address1, shipper_state_or_province,
    package_type, box_count, total_price, insurance_value, declared_value,
    box_weight, box_volume_cbft, pay_time, online_time_local, online_date, pay_time_local
) VALUES 
('COSTWAY', 'Costway Inc', '123 Main St, New York, NY', 'NY', 'Standard', 2, 150.00, 10.00, 160.00, 25.5, 2.5, '2024-01-15 14:30:00', '2024-01-16 09:15:00', '2024-01-16', '2024-01-15 14:30:00'),
('艾威克斯', '艾威克斯公司', '456 Oak Ave, Los Angeles, CA', 'CA', 'Express', 1, 89.99, 5.00, 94.99, 12.3, 1.2, '2024-01-15 10:15:00', '2024-01-15 16:45:00', '2024-01-15', '2024-01-15 10:15:00'),
('BG棒谷', 'BG棒谷貿易', '789 Pine Rd, Chicago, IL', 'IL', 'Standard', 3, 299.99, 20.00, 319.99, 45.7, 4.8, '2024-01-15 16:45:00', '2024-01-17 11:30:00', '2024-01-17', '2024-01-15 16:45:00');
EOF

# 啟動MySQL
docker-compose up -d

# 等待MySQL啟動
sleep 30

# 測試連接
python check_mysql_connection.py
```

## 📋 檢查清單

安裝完成後，請確認：

- [ ] MySQL服務正在運行
- [ ] 可以連接到MySQL（端口3306）
- [ ] delivery_db資料庫存在
- [ ] orders表存在且有數據
- [ ] 用戶權限正確
- [ ] 環境變數設置正確

## 🆘 常見問題

### **1. 端口被佔用**
```bash
# 檢查端口使用情況
netstat -ano | findstr :3306

# 如果被佔用，可以更改端口
# 在.env文件中設置：DB_PORT=3307
```

### **2. 權限問題**
```sql
-- 授予所有權限
GRANT ALL PRIVILEGES ON delivery_db.* TO 'root'@'localhost';
FLUSH PRIVILEGES;
```

### **3. 防火牆問題**
- 確保Windows防火牆允許MySQL連接
- 或暫時關閉防火牆進行測試

---

**建議：** 如果您是開發環境，推薦使用Docker方式，簡單快速且不會影響系統。 