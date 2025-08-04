"""
DDL解析器模块
支持解析多种数据库的DDL语句，提取元数据信息
"""

import re
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from collections import defaultdict

@dataclass
class ColumnInfo:
    """字段信息类"""
    name: str
    data_type: str
    length: Optional[int] = None
    precision: Optional[int] = None
    scale: Optional[int] = None
    nullable: bool = True
    default_value: Optional[str] = None
    comment: Optional[str] = None
    constraints: List[str] = None
    
    def __post_init__(self):
        if self.constraints is None:
            self.constraints = []

@dataclass
class TableInfo:
    """表信息类"""
    database: str
    schema: str
    name: str
    columns: List[ColumnInfo]
    primary_keys: List[str] = None
    foreign_keys: List[Dict] = None
    indexes: List[Dict] = None
    comment: Optional[str] = None
    
    def __post_init__(self):
        if self.primary_keys is None:
            self.primary_keys = []
        if self.foreign_keys is None:
            self.foreign_keys = []
        if self.indexes is None:
            self.indexes = []

class DDLParser:
    """DDL解析器主类"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.setup_patterns()
    
    def setup_patterns(self):
        """设置解析所需的正则表达式模式"""
        # 表创建语句模式 - 支持多种数据库语法
        self.create_table_patterns = [
            # Standard CREATE TABLE
            r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:(\w+)\.)?(?:(\w+)\.)?(\w+)\s*\((.*?)\)(?:\s*DISTSTYLE.*?)?(?:\s*SORTKEY.*?)?(?:\s*;|\s*$)',
            # CREATE TABLE with schema
            r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?(?:`?(\w+)`?\.)?(?:`?(\w+)`?\.)?`?(\w+)`?\s*\((.*?)\)',
            # Quoted identifiers
            r'CREATE\s+TABLE\s+(?:IF\s+NOT\s+EXISTS\s+)?"(\w+)"\."(\w+)"\s*\((.*?)\)',
        ]
        
        # 字段定义模式
        self.column_pattern = r'''
            (?:^|\s+)                          # 行开始或空格
            (?:`?"?(\w+)"?`?)                   # 字段名 (可能带引号或反引号)
            \s+                                # 空格
            (\w+(?:\([^)]*\))?)                # 数据类型 (可能带参数)
            (?:\s+(NOT\s+NULL|NULL))?          # NULL约束
            (?:\s+DEFAULT\s+([^,\s]+))?        # 默认值
            (?:\s+COMMENT\s+['"](.*?)['"])?    # 注释
            (?:\s*,\s*|\s*$)                   # 逗号分隔或行结束
        '''
        
        # 主键模式
        self.primary_key_patterns = [
            r'PRIMARY\s+KEY\s*\(\s*([^)]+)\s*\)',
            r'CONSTRAINT\s+\w+\s+PRIMARY\s+KEY\s*\(\s*([^)]+)\s*\)',
        ]
        
        # 外键模式
        self.foreign_key_pattern = r'FOREIGN\s+KEY\s*\(\s*([^)]+)\s*\)\s+REFERENCES\s+(\w+(?:\.\w+)?)\s*\(\s*([^)]+)\s*\)'
    
    def parse_file(self, file_path: str, encoding: str = 'utf-8') -> List[TableInfo]:
        """解析DDL文件，返回表信息列表"""
        try:
            with open(file_path, 'r', encoding=encoding) as file:
                content = file.read()
            return self.parse_content(content)
        except UnicodeDecodeError:
            # 尝试其他编码
            try:
                with open(file_path, 'r', encoding='gbk') as file:
                    content = file.read()
                return self.parse_content(content)
            except:
                with open(file_path, 'r', encoding='latin-1') as file:
                    content = file.read()
                return self.parse_content(content)
    
    def parse_content(self, content: str) -> List[TableInfo]:
        """解析DDL内容字符串"""
        tables = []
        
        # 预处理内容：移除注释
        content = self._remove_comments(content)
        
        # 查找所有CREATE TABLE语句
        for pattern in self.create_table_patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE | re.DOTALL)
            
            for match in matches:
                try:
                    table_info = self._parse_create_table(match)
                    if table_info:
                        tables.append(table_info)
                except Exception as e:
                    self.logger.warning(f"解析表定义时出错: {e}")
                    continue
        
        return tables
    
    def _remove_comments(self, content: str) -> str:
        """移除SQL注释"""
        # 移除单行注释 --
        content = re.sub(r'--.*$', '', content, flags=re.MULTILINE)
        
        # 移除多行注释 /* */
        content = re.sub(r'/\*.*?\*/', '', content, flags=re.DOTALL)
        
        return content
    
    def _parse_create_table(self, match) -> Optional[TableInfo]:
        """解析CREATE TABLE语句"""
        groups = match.groups()
        
        # 确定数据库、模式和表名
        if len(groups) >= 4:
            if groups[0] and groups[1]:  # db.schema.table
                database, schema, table_name, columns_def = groups[0], groups[1], groups[2], groups[3]
            elif groups[0]:  # schema.table
                database, schema, table_name, columns_def = 'default', groups[0], groups[1], groups[2]
            else:  # table only
                database, schema, table_name, columns_def = 'default', 'public', groups[0], groups[1]
        else:
            return None
        
        # 解析字段定义
        columns = self._parse_columns(columns_def)
        
        # 查找主键
        primary_keys = self._extract_primary_keys(columns_def)
        
        return TableInfo(
            database=database,
            schema=schema,
            name=table_name,
            columns=columns,
            primary_keys=primary_keys
        )
    
    def _parse_columns(self, columns_def: str) -> List[ColumnInfo]:
        """解析字段定义"""
        columns = []
        
        # 按行分割，处理嵌套括号
        lines = self._split_column_definitions(columns_def)
        
        for line in lines:
            line = line.strip()
            if not line or self._is_constraint_line(line):
                continue
            
            column = self._parse_single_column(line)
            if column:
                columns.append(column)
        
        return columns
    
    def _split_column_definitions(self, columns_def: str) -> List[str]:
        """智能分割字段定义，处理嵌套括号"""
        lines = []
        current_line = ""
        paren_depth = 0
        
        for char in columns_def:
            if char == '(':
                paren_depth += 1
                current_line += char
            elif char == ')':
                paren_depth -= 1
                current_line += char
            elif char == ',' and paren_depth == 0:
                if current_line.strip():
                    lines.append(current_line.strip())
                current_line = ""
            else:
                current_line += char
        
        if current_line.strip():
            lines.append(current_line.strip())
        
        return lines
    
    def _is_constraint_line(self, line: str) -> bool:
        """判断是否为约束定义行"""
        line_upper = line.upper().strip()
        constraint_keywords = [
            'PRIMARY KEY', 'FOREIGN KEY', 'CONSTRAINT', 'UNIQUE',
            'CHECK', 'INDEX', 'KEY'
        ]
        
        for keyword in constraint_keywords:
            if line_upper.startswith(keyword):
                return True
        return False
    
    def _parse_single_column(self, line: str) -> Optional[ColumnInfo]:
        """解析单个字段定义"""
        # 使用正则表达式解析字段信息
        pattern = r'''
            (?:`?"?(\w+)"?`?)                    # 字段名
            \s+                                  # 空格
            (\w+(?:\([^)]*\))?)                  # 数据类型
            (?:\s+(NOT\s+NULL|NULL))?            # NULL约束
            (?:\s+DEFAULT\s+([^,\s]+))?          # 默认值
            (?:\s+COMMENT\s+['"](.*?)['"])?      # 注释
        '''
        
        match = re.search(pattern, line, re.IGNORECASE | re.VERBOSE)
        if not match:
            # 简化模式
            simple_pattern = r'(\w+)\s+(\w+(?:\([^)]*\))?)'
            simple_match = re.search(simple_pattern, line, re.IGNORECASE)
            if simple_match:
                name, data_type = simple_match.groups()
                return ColumnInfo(name=name, data_type=data_type)
            return None
        
        name, data_type, null_constraint, default_value, comment = match.groups()
        
        # 解析数据类型的长度和精度
        length, precision, scale = self._parse_data_type_params(data_type)
        
        # 确定是否可为空
        nullable = True
        if null_constraint and 'NOT NULL' in null_constraint.upper():
            nullable = False
        
        return ColumnInfo(
            name=name,
            data_type=data_type,
            length=length,
            precision=precision,
            scale=scale,
            nullable=nullable,
            default_value=default_value,
            comment=comment
        )
    
    def _parse_data_type_params(self, data_type: str) -> tuple:
        """解析数据类型参数（长度、精度、标度）"""
        length = precision = scale = None
        
        # 匹配类型参数 TYPE(p,s) 或 TYPE(n)
        param_match = re.search(r'(\w+)\(([^)]+)\)', data_type)
        if param_match:
            params = param_match.group(2).split(',')
            if len(params) == 1:
                try:
                    length = int(params[0].strip())
                except ValueError:
                    pass
            elif len(params) == 2:
                try:
                    precision = int(params[0].strip())
                    scale = int(params[1].strip())
                except ValueError:
                    pass
        
        return length, precision, scale
    
    def _extract_primary_keys(self, columns_def: str) -> List[str]:
        """提取主键字段"""
        primary_keys = []
        
        for pattern in self.primary_key_patterns:
            matches = re.finditer(pattern, columns_def, re.IGNORECASE)
            for match in matches:
                pk_columns = match.group(1)
                # 分割并清理字段名
                columns = [col.strip().strip('`"') for col in pk_columns.split(',')]
                primary_keys.extend(columns)
        
        return primary_keys
    
    def get_metadata_summary(self, tables: List[TableInfo]) -> Dict[str, Any]:
        """获取元数据汇总信息"""
        summary = {
            'total_tables': len(tables),
            'total_columns': sum(len(table.columns) for table in tables),
            'databases': set(),
            'schemas': set(),
            'column_types': defaultdict(int),
            'tables_by_schema': defaultdict(list)
        }
        
        for table in tables:
            summary['databases'].add(table.database)
            summary['schemas'].add(f"{table.database}.{table.schema}")
            summary['tables_by_schema'][f"{table.database}.{table.schema}"].append(table.name)
            
            for column in table.columns:
                # 标准化数据类型名称
                base_type = re.sub(r'\([^)]*\)', '', column.data_type).upper()
                summary['column_types'][base_type] += 1
        
        # 转换set为list以便JSON序列化
        summary['databases'] = list(summary['databases'])
        summary['schemas'] = list(summary['schemas'])
        summary['column_types'] = dict(summary['column_types'])
        summary['tables_by_schema'] = dict(summary['tables_by_schema'])
        
        return summary