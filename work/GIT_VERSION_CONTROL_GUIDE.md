# Git 版本控制完整指南

## 🎯 **為什麼需要版本控制？**

### 實際場景對比

**沒有版本控制的情況：**
```
Day 1: 寫了 delivery_prediction_working.py
Day 2: 修改了代碼，但改壞了，想回到 Day 1 的版本 → 無法恢復！
Day 3: 同事也在修改同一個文件 → 互相覆蓋！
Day 4: 不知道誰改動了什麼 → 無法追責！
```

**有版本控制的情況：**
```
Day 1: 提交了 delivery_prediction_working.py (commit: abc123)
Day 2: 修改代碼，改壞了 → git reset --hard abc123 (立即恢復)
Day 3: 同事修改 → 各自在分支上工作，最後合併
Day 4: git log 查看完整修改歷史
```

## 🚀 **Git 基礎操作**

### 1. **初始化項目**

```bash
# 進入項目目錄
cd C:\awesung\work

# 初始化 Git 倉庫
git init

# 查看狀態
git status
```

### 2. **第一次提交**

```bash
# 添加所有文件到暫存區
git add .

# 或者添加特定文件
git add dags/delivery_prediction_working.py
git add docker-compose-working.yml

# 提交到本地倉庫
git commit -m "feat: 初始化送貨預測項目

- 添加 Airflow DAG 文件
- 配置 Docker Compose
- 添加 SQL 查詢文件
- 設置基礎環境"
```

### 3. **查看提交歷史**

```bash
# 查看簡短歷史
git log --oneline

# 查看詳細歷史
git log

# 查看特定文件的歷史
git log --follow dags/delivery_prediction_working.py
```

## 🌿 **分支管理策略**

### 分支策略圖解

```
main (生產環境)
├── develop (開發環境)
│   ├── feature/data-extraction (數據工程師)
│   ├── feature/feature-engineering (數據科學家)
│   └── feature/model-training (ML 工程師)
└── hotfix/urgent-fix (緊急修復)
```

### 實際操作示例

```bash
# 1. 創建並切換到開發分支
git checkout -b develop

# 2. 數據工程師創建功能分支
git checkout -b feature/data-extraction

# 3. 修改代碼後提交
git add dags/delivery_prediction_collaborative.py
git commit -m "feat: 添加數據提取功能

- 實現 MySQL 數據提取
- 添加數據快取機制
- 完善錯誤處理"

# 4. 推送到遠程倉庫
git push origin feature/data-extraction

# 5. 創建 Pull Request (在 GitHub/GitLab 上)
# 6. 代碼審查後合併到 develop
# 7. 測試通過後合併到 main
```

## 📁 **您的項目版本控制實戰**

### 步驟 1: 初始化項目

```bash
# 在您的項目根目錄執行
cd C:\awesung\work

# 初始化 Git
git init

# 創建 .gitignore 文件
echo "# Python
__pycache__/
*.py[cod]
*$py.class

# Airflow
airflow.cfg
airflow.db
logs/

# Docker
.dockerignore

# IDE
.vscode/
.idea/

# 環境文件
.env
*.env

# 日誌文件
*.log

# 數據文件
*.csv
*.json
reports/

# 配置文件（包含敏感信息）
config/config_production.yaml" > .gitignore
```

### 步驟 2: 第一次提交

```bash
# 添加所有文件
git add .

# 提交
git commit -m "feat: 初始化送貨預測 Airflow 項目

- 添加 delivery_prediction_working.py DAG
- 配置 docker-compose-working.yml
- 添加 SQL 查詢文件
- 創建協作版 DAG 和配置文件
- 添加團隊協作指南"
```

### 步驟 3: 創建功能分支

```bash
# 創建並切換到開發分支
git checkout -b develop

# 數據工程師分支
git checkout -b feature/data-extraction

# 修改數據提取功能
# ... 修改代碼 ...

# 提交修改
git add dags/delivery_prediction_collaborative.py
git commit -m "feat: 改進數據提取功能

- 添加數據快取機制
- 完善錯誤處理
- 添加詳細日誌"
```

## 🔄 **日常開發流程**

### 每日工作流程

```bash
# 1. 開始工作前，更新代碼
git checkout develop
git pull origin develop

# 2. 創建功能分支
git checkout -b feature/your-feature-name

# 3. 開發功能
# ... 編寫代碼 ...

# 4. 提交代碼
git add .
git commit -m "feat: 添加新功能

- 具體改動描述
- 影響範圍
- 測試情況"

# 5. 推送到遠程
git push origin feature/your-feature-name

# 6. 創建 Pull Request
# 在 GitHub/GitLab 上創建 PR
```

### 提交信息規範

```bash
# 格式：type(scope): description

# 新功能
git commit -m "feat(data-extraction): 添加數據快取機制"

# 修復 bug
git commit -m "fix(model-training): 修復 XGBoost 導入錯誤"

# 文檔更新
git commit -m "docs: 更新團隊協作指南"

# 配置變更
git commit -m "config: 更新 Docker Compose 配置"

# 重構
git commit -m "refactor: 重構數據預處理邏輯"
```

## 🛡️ **版本控制最佳實踐**

### 1. **提交頻率**

```bash
# ✅ 好的做法：小步提交
git commit -m "feat: 添加數據驗證"
git commit -m "feat: 添加錯誤處理"
git commit -m "test: 添加單元測試"

# ❌ 不好的做法：大塊提交
git commit -m "feat: 完成整個數據管道"
```

### 2. **分支命名規範**

```bash
# 功能分支
feature/data-extraction
feature/model-training
feature/error-handling

# 修復分支
hotfix/critical-bug
hotfix/security-fix

# 發布分支
release/v1.0.0
release/v1.1.0
```

### 3. **合併策略**

```bash
# 使用 merge commit（保留分支歷史）
git checkout develop
git merge feature/data-extraction

# 使用 squash merge（壓縮提交歷史）
git checkout develop
git merge --squash feature/data-extraction
git commit -m "feat: 合併數據提取功能"
```

## 🔍 **常用 Git 命令**

### 查看狀態和歷史

```bash
# 查看工作區狀態
git status

# 查看修改內容
git diff

# 查看提交歷史
git log --oneline -10

# 查看特定文件的歷史
git log --follow dags/delivery_prediction_working.py
```

### 分支操作

```bash
# 查看所有分支
git branch -a

# 創建並切換分支
git checkout -b feature/new-feature

# 切換分支
git checkout develop

# 刪除分支
git branch -d feature/old-feature
```

### 撤銷和回滾

```bash
# 撤銷工作區修改
git checkout -- dags/delivery_prediction_working.py

# 撤銷暫存區修改
git reset HEAD dags/delivery_prediction_working.py

# 回滾到上一個提交
git reset --hard HEAD~1

# 回滾到特定提交
git reset --hard abc123
```

## 🌐 **遠程倉庫操作**

### 設置遠程倉庫

```bash
# 添加遠程倉庫
git remote add origin https://github.com/your-username/delivery-prediction.git

# 查看遠程倉庫
git remote -v

# 推送到遠程
git push -u origin main

# 拉取更新
git pull origin develop
```

### 協作流程

```bash
# 1. 克隆項目
git clone https://github.com/your-username/delivery-prediction.git

# 2. 創建功能分支
git checkout -b feature/your-feature

# 3. 開發並提交
git add .
git commit -m "feat: 你的功能描述"

# 4. 推送分支
git push origin feature/your-feature

# 5. 創建 Pull Request
# 在 GitHub/GitLab 上操作
```

## 📋 **您的項目具體操作**

### 立即開始版本控制

```bash
# 1. 初始化
cd C:\awesung\work
git init

# 2. 創建 .gitignore
echo "# 忽略文件
__pycache__/
*.pyc
logs/
*.log
.env
reports/
config/config_production.yaml" > .gitignore

# 3. 第一次提交
git add .
git commit -m "feat: 初始化送貨預測項目

- 添加 Airflow DAG 文件
- 配置 Docker Compose
- 添加協作版配置
- 創建團隊協作指南"

# 4. 創建開發分支
git checkout -b develop

# 5. 創建功能分支
git checkout -b feature/improve-data-extraction
```

### 日常開發示例

```bash
# 修改數據提取功能
# 編輯 dags/delivery_prediction_collaborative.py

# 查看修改
git diff

# 提交修改
git add dags/delivery_prediction_collaborative.py
git commit -m "feat: 改進數據提取功能

- 添加數據快取機制（30分鐘）
- 完善錯誤處理和日誌
- 添加配置外部化支持"

# 推送到遠程
git push origin feature/improve-data-extraction
```

## 🎯 **版本控制的好處**

### 1. **安全性**
- 代碼改壞了可以立即恢復
- 不會丟失重要修改

### 2. **協作性**
- 多人可以同時開發
- 避免代碼衝突

### 3. **可追溯性**
- 知道每次修改的內容
- 知道誰修改了什麼

### 4. **實驗性**
- 可以大膽嘗試新功能
- 失敗了可以輕鬆回滾

---

**立即行動：**
1. 在您的項目目錄執行 `git init`
2. 創建 `.gitignore` 文件
3. 執行第一次提交
4. 開始使用分支進行開發

這樣您就可以安全地進行代碼開發和團隊協作了！


