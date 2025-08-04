"""
SQL语句生成器模块
支持生成INSERT...SELECT、DROP TABLE等SQL语句
"""

import re
import os
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from .ddl_parser import TableInfo, ColumnInfo


@dataclass
class ColumnMapping:
    """字段映射配置"""
    source_column: str
    target_column: str
    transformation: Optional[str] = None  # 转换表达式，如 CASE WHEN... END
    comment: Optional[str] = None


@dataclass
class TableMapping:
    """表映射配置"""
    source_database: str
    source_schema: str
    source_table: str
    target_database: str
    target_schema: str
    target_table: str
    column_mappings: List[ColumnMapping]
    where_condition: Optional[str] = None
    comment: Optional[str] = None


class SQLGenerator:
    """SQL语句生成器"""
    
    def __init__(self):
        self.generation_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    def generate_drop_table_statements(self, tables: List[TableInfo], 
                                     include_if_exists: bool = True,
                                     add_comments: bool = True,
                                     group_by_schema: bool = False) -> Dict[str, List[str]]:
        """生成DROP TABLE语句"""
        drop_statements = {}
        
        if group_by_schema:
            # 按schema分组
            from collections import defaultdict
            schema_groups = defaultdict(list)
            
            for table in tables:
                schema_key = f"{table.database}.{table.schema}"
                schema_groups[schema_key].append(table)
            
            for schema_key, schema_tables in schema_groups.items():
                statements = []
                
                if add_comments:
                    statements.append(f"-- Drop tables for schema: {schema_key}")
                    statements.append(f"-- Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                    statements.append("")
                
                for table in schema_tables:
                    stmt = self._generate_single_drop_statement(table, include_if_exists, add_comments)
                    statements.extend(stmt)
                    statements.append("")  # 空行分隔
                
                drop_statements[schema_key] = statements
        else:
            # 全部合并
            statements = []
            
            if add_comments:
                statements.append("-- Drop all tables")
                statements.append(f"-- Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
                statements.append(f"-- Total tables: {len(tables)}")
                statements.append("")
            
            for table in tables:
                stmt = self._generate_single_drop_statement(table, include_if_exists, add_comments)
                statements.extend(stmt)
                statements.append("")  # 空行分隔
            
            drop_statements['all'] = statements
        
        return drop_statements
    
    def _generate_single_drop_statement(self, table: TableInfo, 
                                      include_if_exists: bool = True,
                                      add_comments: bool = True) -> List[str]:
        """生成单个表的DROP语句"""
        statements = []
        
        if add_comments:
            statements.append(f"-- Drop table: {table.database}.{table.schema}.{table.name}")
            if table.comment:
                statements.append(f"-- Table comment: {table.comment}")
        
        # 构建DROP语句
        if_exists_clause = "IF EXISTS " if include_if_exists else ""
        full_table_name = f"{table.database}.{table.schema}.{table.name}"
        
        drop_sql = f"DROP TABLE {if_exists_clause}{full_table_name};"
        statements.append(drop_sql)
        
        return statements
    
    def generate_insert_select_statements(self, table_mappings: List[TableMapping],
                                        add_comments: bool = True,
                                        include_column_list: bool = True) -> Dict[str, List[str]]:
        """生成INSERT...SELECT语句"""
        insert_statements = {}
        
        for i, mapping in enumerate(table_mappings):
            statements = []
            
            if add_comments:
                statements.append(f"-- Insert data from {mapping.source_database}.{mapping.source_schema}.{mapping.source_table}")
                statements.append(f"-- to {mapping.target_database}.{mapping.target_schema}.{mapping.target_table}")
                if mapping.comment:
                    statements.append(f"-- {mapping.comment}")
                statements.append("")
            
            # 生成INSERT...SELECT语句
            insert_sql = self._generate_single_insert_select(mapping, include_column_list)
            statements.extend(insert_sql)
            statements.append("")
            
            key = f"mapping_{i+1}_{mapping.target_table}"
            insert_statements[key] = statements
        
        return insert_statements
    
    def _generate_single_insert_select(self, mapping: TableMapping, 
                                     include_column_list: bool = True) -> List[str]:
        """生成单个INSERT...SELECT语句"""
        statements = []
        
        # 构建目标表名
        target_table = f"{mapping.target_database}.{mapping.target_schema}.{mapping.target_table}"
        source_table = f"{mapping.source_database}.{mapping.source_schema}.{mapping.source_table}"
        
        # 构建字段列表
        if include_column_list:
            target_columns = []
            select_expressions = []
            
            for col_mapping in mapping.column_mappings:
                target_columns.append(col_mapping.target_column)
                
                if col_mapping.transformation:
                    # 使用自定义转换表达式
                    select_expressions.append(f"{col_mapping.transformation} AS {col_mapping.target_column}")
                else:
                    # 直接映射
                    select_expressions.append(f"{col_mapping.source_column}")
            
            # 构建完整的INSERT语句
            insert_clause = f"INSERT INTO {target_table} ({', '.join(target_columns)})"
            statements.append(insert_clause)
            
            select_clause = f"SELECT {', '.join(select_expressions)}"
            statements.append(select_clause)
            
            from_clause = f"FROM {source_table}"
            statements.append(from_clause)
            
            if mapping.where_condition:
                where_clause = f"WHERE {mapping.where_condition}"
                statements.append(where_clause)
            
            statements[-1] += ";"  # 在最后一行添加分号
        else:
            # 简化版本，不包含字段列表
            insert_sql = f"INSERT INTO {target_table}"
            select_sql = f"SELECT * FROM {source_table}"
            
            if mapping.where_condition:
                select_sql += f" WHERE {mapping.where_condition}"
            
            statements.append(insert_sql)
            statements.append(select_sql + ";")
        
        return statements
    
    def generate_case_when_mappings(self, source_table: TableInfo, 
                                  target_table: TableInfo,
                                  mapping_rules: Dict[str, Any]) -> List[ColumnMapping]:
        """生成包含CASE WHEN的字段映射"""
        column_mappings = []
        
        # 获取源表和目标表的字段信息
        source_columns = {col.name.lower(): col for col in source_table.columns}
        target_columns = {col.name.lower(): col for col in target_table.columns}
        
        for target_col_name, target_col in target_columns.items():
            mapping = None
            
            # 1. 优先使用自定义映射规则
            if target_col_name in mapping_rules.get('custom_mappings', {}):
                custom_rule = mapping_rules['custom_mappings'][target_col_name]
                transformation = custom_rule.get('transformation')
                source_col = custom_rule.get('source_column', target_col_name)
                
                mapping = ColumnMapping(
                    source_column=source_col,
                    target_column=target_col.name,
                    transformation=transformation,
                    comment=custom_rule.get('comment')
                )
            
            # 2. 直接字段名匹配
            elif target_col_name in source_columns:
                source_col = source_columns[target_col_name]
                transformation = self._generate_type_conversion_case(
                    source_col, target_col, mapping_rules.get('type_conversion_rules', {})
                )
                
                mapping = ColumnMapping(
                    source_column=source_col.name,
                    target_column=target_col.name,
                    transformation=transformation
                )
            
            # 3. 模糊匹配（名称相似）
            else:
                similar_source = self._find_similar_column(target_col_name, source_columns.keys())
                if similar_source:
                    source_col = source_columns[similar_source]
                    transformation = self._generate_type_conversion_case(
                        source_col, target_col, mapping_rules.get('type_conversion_rules', {})
                    )
                    
                    mapping = ColumnMapping(
                        source_column=source_col.name,
                        target_column=target_col.name,
                        transformation=transformation,
                        comment=f"Fuzzy matched from {source_col.name}"
                    )
            
            # 4. 使用默认值
            if not mapping:
                default_value = self._get_default_value_for_type(target_col.data_type)
                transformation = f"'{default_value}'" if isinstance(default_value, str) else str(default_value)
                
                mapping = ColumnMapping(
                    source_column='NULL',
                    target_column=target_col.name,
                    transformation=transformation,
                    comment="No matching source column, using default value"
                )
            
            if mapping:
                column_mappings.append(mapping)
        
        return column_mappings
    
    def _generate_type_conversion_case(self, source_col: ColumnInfo, 
                                     target_col: ColumnInfo,
                                     conversion_rules: Dict[str, Any]) -> Optional[str]:
        """生成类型转换的CASE WHEN表达式"""
        source_type = source_col.data_type.upper()
        target_type = target_col.data_type.upper()
        
        # 如果类型相同，不需要转换
        if self._normalize_type(source_type) == self._normalize_type(target_type):
            return None
        
        # 应用自定义转换规则
        rule_key = f"{source_type}_to_{target_type}"
        if rule_key in conversion_rules:
            rule = conversion_rules[rule_key]
            return rule.format(column=source_col.name)
        
        # 内置转换规则
        if self._is_numeric_type(source_type) and self._is_string_type(target_type):
            return f"CASE WHEN {source_col.name} IS NULL THEN NULL ELSE CAST({source_col.name} AS VARCHAR) END"
        
        elif self._is_string_type(source_type) and self._is_numeric_type(target_type):
            return f"""CASE 
                WHEN {source_col.name} IS NULL THEN NULL 
                WHEN {source_col.name} REGEXP '^[0-9]+(\.[0-9]+)?$' THEN CAST({source_col.name} AS DECIMAL)
                ELSE 0 
            END"""
        
        elif self._is_date_type(source_type) and self._is_string_type(target_type):
            return f"CASE WHEN {source_col.name} IS NULL THEN NULL ELSE DATE_FORMAT({source_col.name}, '%Y-%m-%d %H:%i:%s') END"
        
        elif self._is_string_type(source_type) and self._is_date_type(target_type):
            return f"CASE WHEN {source_col.name} IS NULL THEN NULL ELSE STR_TO_DATE({source_col.name}, '%Y-%m-%d %H:%i:%s') END"
        
        # 默认使用CAST转换
        return f"CAST({source_col.name} AS {target_type})"
    
    def _normalize_type(self, data_type: str) -> str:
        """标准化数据类型名称"""
        base_type = re.sub(r'\([^)]*\)', '', data_type).upper().strip()
        
        # 类型别名映射
        type_aliases = {
            'INTEGER': 'INT',
            'BOOLEAN': 'BOOL',
            'CHARACTER': 'CHAR',
            'DOUBLE PRECISION': 'DOUBLE',
            'TIMESTAMP WITHOUT TIME ZONE': 'TIMESTAMP'
        }
        
        return type_aliases.get(base_type, base_type)
    
    def _is_numeric_type(self, data_type: str) -> bool:
        """判断是否为数值类型"""
        numeric_types = {'INT', 'INTEGER', 'BIGINT', 'SMALLINT', 'TINYINT', 
                        'DECIMAL', 'NUMERIC', 'FLOAT', 'DOUBLE', 'REAL'}
        base_type = self._normalize_type(data_type)
        return base_type in numeric_types
    
    def _is_string_type(self, data_type: str) -> bool:
        """判断是否为字符串类型"""
        string_types = {'VARCHAR', 'CHAR', 'TEXT', 'LONGTEXT', 'MEDIUMTEXT', 'TINYTEXT',
                       'VARCHAR2', 'NVARCHAR', 'NCHAR', 'CLOB', 'NCLOB'}
        base_type = self._normalize_type(data_type)
        return base_type in string_types
    
    def _is_date_type(self, data_type: str) -> bool:
        """判断是否为日期时间类型"""
        date_types = {'DATE', 'TIME', 'DATETIME', 'TIMESTAMP', 'YEAR'}
        base_type = self._normalize_type(data_type)
        return base_type in date_types
    
    def _find_similar_column(self, target_name: str, source_names: List[str]) -> Optional[str]:
        """查找相似的字段名"""
        target_lower = target_name.lower()
        
        # 完全匹配（忽略大小写）
        for source_name in source_names:
            if source_name.lower() == target_lower:
                return source_name
        
        # 部分匹配
        for source_name in source_names:
            source_lower = source_name.lower()
            # 检查是否包含相同的词根
            if (target_lower in source_lower or source_lower in target_lower or
                self._calculate_similarity(target_lower, source_lower) > 0.7):
                return source_name
        
        return None
    
    def _calculate_similarity(self, str1: str, str2: str) -> float:
        """计算字符串相似度（简单版本）"""
        if not str1 or not str2:
            return 0.0
        
        # 使用最长公共子序列算法计算相似度
        m, n = len(str1), len(str2)
        dp = [[0] * (n + 1) for _ in range(m + 1)]
        
        for i in range(1, m + 1):
            for j in range(1, n + 1):
                if str1[i-1] == str2[j-1]:
                    dp[i][j] = dp[i-1][j-1] + 1
                else:
                    dp[i][j] = max(dp[i-1][j], dp[i][j-1])
        
        lcs_length = dp[m][n]
        return lcs_length / max(m, n)
    
    def _get_default_value_for_type(self, data_type: str):
        """根据数据类型获取默认值"""
        normalized_type = self._normalize_type(data_type)
        
        if self._is_numeric_type(normalized_type):
            return 0
        elif self._is_string_type(normalized_type):
            return ''
        elif self._is_date_type(normalized_type):
            return '1970-01-01 00:00:00'
        else:
            return 'NULL'
    
    def generate_create_table_from_metadata(self, tables: List[TableInfo],
                                          database_type: str = 'mysql') -> Dict[str, List[str]]:
        """根据元数据生成CREATE TABLE语句"""
        create_statements = {}
        
        for table in tables:
            statements = []
            
            # 添加注释
            statements.append(f"-- Create table: {table.database}.{table.schema}.{table.name}")
            if table.comment:
                statements.append(f"-- Table comment: {table.comment}")
            statements.append("")
            
            # 生成CREATE TABLE语句
            table_name = f"{table.database}.{table.schema}.{table.name}"
            statements.append(f"CREATE TABLE {table_name} (")
            
            # 字段定义
            column_definitions = []
            for column in table.columns:
                col_def = self._generate_column_definition(column, database_type)
                column_definitions.append(f"    {col_def}")
            
            # 主键约束
            if table.primary_keys:
                pk_constraint = f"    PRIMARY KEY ({', '.join(table.primary_keys)})"
                column_definitions.append(pk_constraint)
            
            statements.append(",\n".join(column_definitions))
            statements.append(");")
            statements.append("")
            
            key = f"{table.schema}_{table.name}"
            create_statements[key] = statements
        
        return create_statements
    
    def _generate_column_definition(self, column: ColumnInfo, database_type: str) -> str:
        """生成字段定义"""
        definition_parts = [column.name, column.data_type]
        
        # 添加NULL约束
        if not column.nullable:
            definition_parts.append("NOT NULL")
        
        # 添加默认值
        if column.default_value:
            if database_type.lower() == 'mysql' and 'CURRENT_TIMESTAMP' in column.default_value.upper():
                definition_parts.append(f"DEFAULT {column.default_value}")
            else:
                definition_parts.append(f"DEFAULT '{column.default_value}'")
        
        # 添加注释
        if column.comment and database_type.lower() == 'mysql':
            definition_parts.append(f"COMMENT '{column.comment}'")
        
        return " ".join(definition_parts)
    
    def save_sql_to_file(self, sql_statements: Dict[str, List[str]], 
                        output_dir: str, 
                        file_prefix: str = "generated_sql") -> Dict[str, str]:
        """将SQL语句保存到文件"""
        os.makedirs(output_dir, exist_ok=True)
        saved_files = {}
        
        for key, statements in sql_statements.items():
            filename = f"{file_prefix}_{key}_{self.generation_timestamp}.sql"
            filepath = os.path.join(output_dir, filename)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                for statement in statements:
                    f.write(statement + "\n")
            
            saved_files[key] = filepath
        
        return saved_files
    
    def generate_data_validation_sql(self, table_mappings: List[TableMapping]) -> Dict[str, List[str]]:
        """生成数据验证SQL语句"""
        validation_statements = {}
        
        for i, mapping in enumerate(table_mappings):
            statements = []
            
            statements.append(f"-- Data validation for mapping: {mapping.source_table} -> {mapping.target_table}")
            statements.append("")
            
            # 记录数量对比
            source_table = f"{mapping.source_database}.{mapping.source_schema}.{mapping.source_table}"
            target_table = f"{mapping.target_database}.{mapping.target_schema}.{mapping.target_table}"
            
            statements.append("-- Record count comparison")
            statements.append(f"SELECT 'source' as table_type, COUNT(*) as record_count FROM {source_table}")
            
            if mapping.where_condition:
                statements.append(f"WHERE {mapping.where_condition}")
            
            statements.append("UNION ALL")
            statements.append(f"SELECT 'target' as table_type, COUNT(*) as record_count FROM {target_table};")
            statements.append("")
            
            # 字段值检查（示例）
            statements.append("-- Sample data comparison")
            select_cols = []
            for col_mapping in mapping.column_mappings[:5]:  # 只检查前5个字段
                select_cols.append(col_mapping.source_column)
            
            if select_cols:
                statements.append(f"SELECT {', '.join(select_cols)} FROM {source_table}")
                if mapping.where_condition:
                    statements.append(f"WHERE {mapping.where_condition}")
                statements.append("LIMIT 10;")
                statements.append("")
            
            key = f"validation_{i+1}_{mapping.target_table}"
            validation_statements[key] = statements
        
        return validation_statements