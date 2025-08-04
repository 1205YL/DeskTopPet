# Meta Data Workshop

一款专业的数据库元数据处理工具，帮助用户高效处理数据库DDL语句文件，实现元数据提取、字段管理、SQL批量生成等自动化操作。

## 主要功能

### 1. 元数据提取与导出
- 支持读取DDL语句文件（TXT、SQL、SP格式）
- 自动解析数据库结构（Database/Schema/Table/Column）
- 支持全量合并导出和分层导出
- 多种导出格式：Excel、CSV、JSON

### 2. 系统字段批量添加
- 批量为表添加系统字段（创建时间、更新时间等）
- 支持自定义字段规则和正则表达式
- 可选择添加位置和字段类型

### 3. 字段类型批量转换
- 内置主流数据库类型映射规则
- 支持自定义类型转换规则
- 批量转换并对比差异

### 4. SQL语句批量生成
- 生成INSERT...SELECT语句（含CASE条件）
- 生成DROP TABLE语句
- 支持批量生成和自定义格式

## 安装说明

1. 安装Python依赖：
```bash
pip install -r requirements.txt
```

2. 运行程序：
```bash
python src/main.py
```

3. 打包为可执行文件：
```bash
python build.py
```

## 使用方法

1. 启动程序后选择功能模块
2. 上传DDL文件
3. 配置处理选项
4. 执行操作并导出结果

## 支持的数据库

- MySQL
- Oracle
- SQL Server
- PostgreSQL
- Amazon Redshift

## 版本信息

当前版本：1.0.0