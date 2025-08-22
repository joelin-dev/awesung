# ms_xmiles.od_onfleet_task_d 表关系分析工具

这个工具集用于分析 `ms_xmiles.od_onfleet_task_d` 表与其他表的互动关系。

## 📁 文件说明

### 1. `analyze_onfleet_table_relationships.sql`
- **用途**: 完整的SQL查询集合，用于分析表结构、关系和数据
- **包含内容**:
  - 表结构分析
  - 外键约束检查
  - 索引信息查看
  - 相关表查找
  - 样本数据查看

### 2. `analyze_onfleet_relationships.py`
- **用途**: Python脚本，自动化分析表关系并生成可视化报告
- **功能**:
  - 自动连接数据库
  - 生成详细的分析报告
  - 创建可视化图表
  - 保存分析结果到文件

### 3. `quick_onfleet_analysis.sql`
- **用途**: 简化的SQL查询，用于快速检查表关系
- **特点**: 查询简单，执行快速，适合初步分析

## 🚀 使用方法

### 方法一：使用SQL查询（推荐初学者）

1. **连接到MySQL数据库**
   ```bash
   mysql -h your_host -u your_username -p your_database
   ```

2. **执行快速分析查询**
   ```sql
   source quick_onfleet_analysis.sql;
   ```

3. **查看结果**
   - 检查表是否存在
   - 查看表结构
   - 分析外键关系
   - 查找相关表

### 方法二：使用Python脚本（推荐高级用户）

1. **安装依赖**
   ```bash
   pip install mysql-connector-python pandas matplotlib seaborn
   ```

2. **修改数据库连接参数**
   编辑 `analyze_onfleet_relationships.py` 中的 `db_config`：
   ```python
   db_config = {
       'host': 'your_database_host',
       'database': 'ms_xmiles',
       'user': 'your_username',
       'password': 'your_password',
       'port': 3306
   }
   ```

3. **运行分析脚本**
   ```bash
   python analyze_onfleet_relationships.py
   ```

4. **查看结果**
   - 控制台输出详细分析
   - 生成 `onfleet_table_analysis.png` 可视化图表
   - 保存 `onfleet_analysis_report_YYYYMMDD_HHMMSS.txt` 报告文件

## 📊 分析内容

### 1. 表结构分析
- 列名、数据类型、是否可空
- 主键、外键、索引信息
- 表注释和列注释

### 2. 关系分析
- 明确的外键约束
- 潜在的关联关系（通过列名匹配）
- 相关表的识别

### 3. 数据质量分析
- 表大小和行数统计
- 样本数据查看
- 数据完整性检查

### 4. 可视化报告
- 数据类型分布饼图
- 相关表分布柱状图
- 索引类型分布
- 潜在关系网络图

## 🔍 预期发现

通过分析，你可能会发现以下关系：

### 1. 直接关系
- 外键约束指向的其他表
- 通过索引关联的表

### 2. 间接关系
- 通过列名模式匹配的相关表
- 业务逻辑相关的表

### 3. 常见关联表
基于现有代码分析，可能的相关表包括：
- `tms_xmiles.tk_track_record` - 追踪记录表
- `tms_xmiles.tk_track_record_detail` - 追踪记录详情表
- `alpaca.ord_order` - 订单表
- `alpaca.ord_order_box` - 订单包裹表
- `alpaca.oms_user` - 用户表

## ⚠️ 注意事项

1. **数据库权限**
   - 确保有足够的权限访问 `INFORMATION_SCHEMA`
   - 需要 `SELECT` 权限访问目标表

2. **连接安全**
   - 使用安全的数据库连接
   - 不要在代码中硬编码密码

3. **数据量考虑**
   - 大表查询可能需要较长时间
   - 考虑在非高峰期执行分析

4. **结果解释**
   - 潜在关系需要进一步验证
   - 建议结合业务逻辑理解关系

## 🛠️ 故障排除

### 常见问题

1. **表不存在**
   ```
   ERROR 1146 (42S02): Table 'ms_xmiles.od_onfleet_task_d' doesn't exist
   ```
   - 检查表名是否正确
   - 确认数据库名称

2. **权限不足**
   ```
   ERROR 1142 (42000): SELECT command denied
   ```
   - 检查用户权限
   - 联系数据库管理员

3. **连接失败**
   ```
   ERROR 2003 (HY000): Can't connect to MySQL server
   ```
   - 检查主机地址和端口
   - 确认网络连接

### 调试建议

1. **逐步执行**
   - 先执行简单的查询确认连接
   - 逐步增加查询复杂度

2. **检查日志**
   - 查看MySQL错误日志
   - 检查Python脚本输出

3. **简化查询**
   - 使用 `LIMIT` 限制结果集
   - 分步执行复杂查询

## 📞 支持

如果遇到问题，请：
1. 检查错误信息
2. 确认数据库连接参数
3. 验证表名和权限
4. 查看相关文档

---

**最后更新**: 2024年1月
**版本**: 1.0
