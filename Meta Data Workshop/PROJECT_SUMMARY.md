# Meta Data Workshop 项目摘要

## 🎯 项目概述

**Meta Data Workshop** 是一款专业的数据库元数据处理工具，旨在帮助数据库开发者和运维人员高效处理DDL语句文件，实现元数据提取、字段管理、SQL批量生成等自动化操作。

## 📁 项目结构

```
Meta Data Workshop/
├── src/                           # 源代码目录
│   ├── core/                      # 核心功能模块
│   │   ├── ddl_parser.py         # DDL解析器
│   │   ├── metadata_exporter.py  # 元数据导出器
│   │   ├── field_manager.py      # 字段管理器
│   │   └── sql_generator.py      # SQL生成器
│   ├── gui/                       # GUI界面模块
│   │   └── main_window.py        # 主窗口
│   └── main.py                   # 程序入口
├── data/                         # 数据文件
│   ├── templates/                # 字段模板
│   └── rules/                    # 转换规则
├── tests/                        # 测试文件
│   ├── sample_ddl.sql           # MySQL示例DDL
│   └── redshift_sample.sql      # Redshift示例DDL
├── requirements.txt              # Python依赖
├── build.py                     # 打包脚本
├── test_tool.py                 # 功能测试脚本
├── run.bat                      # Windows运行脚本
├── run.sh                       # Linux/Mac运行脚本
└── README.md                    # 项目说明
```

## ⭐ 核心功能

### 1. DDL文件解析 (`ddl_parser.py`)
- **支持多种数据库**: MySQL、Oracle、SQL Server、PostgreSQL、Amazon Redshift
- **智能编码检测**: 自动处理UTF-8、GBK、Latin-1等编码
- **完整结构解析**: 提取数据库、模式、表名、字段信息、主键约束
- **容错性强**: 处理各种DDL语法变体和注释

### 2. 元数据导出 (`metadata_exporter.py`)
- **多格式支持**: Excel、CSV、JSON
- **灵活导出模式**:
  - 合并导出：所有数据合并到一个文件
  - 按模式分组：每个schema一个文件/Sheet
  - 按表分组：每个表一个Sheet
- **丰富统计信息**: 自动生成数据统计和汇总

### 3. 系统字段管理 (`field_manager.py`)
- **内置模板**:
  - 基础审计字段 (created_at, updated_at, created_by, updated_by)
  - 扩展审计字段 (id, version, is_deleted, tenant_id)
  - 数据仓库字段 (etl_date, source_system, batch_id, load_timestamp)
- **自定义模板**: 支持创建和保存自定义字段模板
- **批量添加**: 可对指定表批量添加系统字段
- **位置控制**: 字段可插入到表开始、结束或指定位置

### 4. 字段类型转换 (`field_manager.py`)
- **内置转换规则**:
  - MySQL ↔ Oracle
  - PostgreSQL → MySQL
  - 标准化规则
- **自定义规则**: 支持正则表达式匹配和替换
- **批量转换**: 一键转换所有表的字段类型
- **差异对比**: 显示转换前后的详细差异

### 5. SQL语句生成 (`sql_generator.py`)
- **DROP TABLE语句**: 支持IF EXISTS、注释、按模式分组
- **CREATE TABLE语句**: 根据元数据重新生成建表语句
- **INSERT...SELECT语句**: 智能生成数据迁移SQL，支持CASE WHEN条件转换
- **数据验证SQL**: 生成数据完整性检查SQL

### 6. 图形用户界面 (`main_window.py`)
- **标签页设计**: 功能模块清晰分离
- **实时反馈**: 进度条、状态提示、操作日志
- **文件管理**: 支持单文件/多文件处理、历史记录
- **配置保存**: 自动保存用户设置和偏好

## 🚀 使用方法

### 1. 快速启动
```bash
# Windows
run.bat

# Linux/Mac
./run.sh

# 直接运行
python src/main.py
```

### 2. 功能测试
```bash
python test_tool.py
```

### 3. 打包为可执行文件
```bash
python build.py
```

## 📦 依赖管理

### 核心依赖
- **pandas**: 数据处理和导出
- **openpyxl**: Excel文件操作
- **tkinter**: GUI界面（Python内置）

### 开发依赖
- **pyinstaller**: 打包工具
- **regex**: 高级正则表达式支持

## 🛠️ 技术特点

### 1. 模块化设计
- 核心功能与GUI分离
- 每个模块职责单一、接口清晰
- 便于扩展和维护

### 2. 异常处理
- 完整的错误捕获和处理
- 详细的日志记录
- 用户友好的错误提示

### 3. 性能优化
- 多线程处理避免界面阻塞
- 大文件分块处理
- 内存使用优化

### 4. 可扩展性
- 插件式的模板和规则管理
- 支持自定义数据库解析器
- 易于添加新的导出格式

## 💡 使用场景

### 1. 数据库迁移
- 解析源数据库DDL
- 转换字段类型适配目标数据库
- 生成迁移SQL和验证脚本

### 2. 数据治理
- 提取数据库元数据
- 生成数据字典文档
- 标准化表结构设计

### 3. 开发规范
- 批量添加审计字段
- 统一字段命名规范
- 生成标准建表语句

### 4. 文档生成
- 自动生成数据库文档
- 导出表结构清单
- 创建字段映射表

## 🔄 开发计划

### 下个版本 (v1.1.0)
- [ ] 支持更多数据库 (SQLite, MongoDB)
- [ ] 表关系图生成
- [ ] 批量文件处理优化
- [ ] Web界面版本

### 长期规划
- [ ] 插件系统
- [ ] 云端配置同步
- [ ] 协作功能
- [ ] API接口

## 📄 许可证

本项目采用 MIT 许可证，详见 LICENSE 文件。

## 🤝 贡献

欢迎提交 Issue 和 Pull Request 来改进这个工具！

---

**Meta Data Workshop** - 让数据库元数据处理变得简单高效！