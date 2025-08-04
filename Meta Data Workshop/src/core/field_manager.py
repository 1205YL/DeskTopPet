"""
字段管理模块
支持系统字段批量添加、字段类型转换等功能
"""

import re
import json
import os
from typing import List, Dict, Any, Optional, Tuple
from dataclasses import dataclass
from datetime import datetime

from .ddl_parser import TableInfo, ColumnInfo


@dataclass
class SystemField:
    """系统字段定义"""
    name: str
    data_type: str
    nullable: bool = True
    default_value: Optional[str] = None
    comment: Optional[str] = None
    position: str = 'end'  # 'start', 'end', 'after:field_name'


@dataclass
class TypeMapping:
    """类型映射规则"""
    source_pattern: str  # 源类型的正则表达式
    target_type: str     # 目标类型
    description: str     # 规则描述
    database_type: str = 'all'  # 适用的数据库类型


class FieldManager:
    """字段管理器"""
    
    def __init__(self):
        self.system_fields_templates = self._load_default_system_fields()
        self.type_mappings = self._load_default_type_mappings()
        
    def _load_default_system_fields(self) -> Dict[str, List[SystemField]]:
        """加载默认系统字段模板"""
        return {
            '基础审计字段': [
                SystemField(
                    name='created_at',
                    data_type='TIMESTAMP',
                    nullable=False,
                    default_value='CURRENT_TIMESTAMP',
                    comment='创建时间',
                    position='end'
                ),
                SystemField(
                    name='updated_at',
                    data_type='TIMESTAMP',
                    nullable=False,
                    default_value='CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP',
                    comment='更新时间',
                    position='end'
                ),
                SystemField(
                    name='created_by',
                    data_type='VARCHAR(50)',
                    nullable=True,
                    comment='创建人',
                    position='end'
                ),
                SystemField(
                    name='updated_by',
                    data_type='VARCHAR(50)',
                    nullable=True,
                    comment='更新人',
                    position='end'
                )
            ],
            
            '扩展审计字段': [
                SystemField(
                    name='id',
                    data_type='BIGINT AUTO_INCREMENT',
                    nullable=False,
                    comment='主键ID',
                    position='start'
                ),
                SystemField(
                    name='version',
                    data_type='INT',
                    nullable=False,
                    default_value='1',
                    comment='版本号',
                    position='end'
                ),
                SystemField(
                    name='is_deleted',
                    data_type='TINYINT',
                    nullable=False,
                    default_value='0',
                    comment='是否删除(0:否,1:是)',
                    position='end'
                ),
                SystemField(
                    name='tenant_id',
                    data_type='VARCHAR(32)',
                    nullable=True,
                    comment='租户ID',
                    position='end'
                )
            ],
            
            '数据仓库字段': [
                SystemField(
                    name='etl_date',
                    data_type='DATE',
                    nullable=False,
                    comment='ETL处理日期',
                    position='end'
                ),
                SystemField(
                    name='source_system',
                    data_type='VARCHAR(50)',
                    nullable=True,
                    comment='来源系统',
                    position='end'
                ),
                SystemField(
                    name='batch_id',
                    data_type='VARCHAR(32)',
                    nullable=True,
                    comment='批次ID',
                    position='end'
                ),
                SystemField(
                    name='load_timestamp',
                    data_type='TIMESTAMP',
                    nullable=False,
                    default_value='CURRENT_TIMESTAMP',
                    comment='加载时间戳',
                    position='end'
                )
            ]
        }
    
    def _load_default_type_mappings(self) -> Dict[str, List[TypeMapping]]:
        """加载默认类型映射规则"""
        return {
            'MySQL_to_Oracle': [
                TypeMapping('INT(?:\\(\\d+\\))?', 'NUMBER(10)', 'MySQL INT -> Oracle NUMBER', 'oracle'),
                TypeMapping('BIGINT(?:\\(\\d+\\))?', 'NUMBER(19)', 'MySQL BIGINT -> Oracle NUMBER', 'oracle'),
                TypeMapping('VARCHAR\\((\\d+)\\)', 'VARCHAR2(\\1)', 'MySQL VARCHAR -> Oracle VARCHAR2', 'oracle'),
                TypeMapping('TEXT', 'CLOB', 'MySQL TEXT -> Oracle CLOB', 'oracle'),
                TypeMapping('DATETIME', 'TIMESTAMP', 'MySQL DATETIME -> Oracle TIMESTAMP', 'oracle'),
                TypeMapping('TINYINT\\(1\\)', 'NUMBER(1)', 'MySQL TINYINT(1) -> Oracle NUMBER(1)', 'oracle'),
            ],
            
            'Oracle_to_MySQL': [
                TypeMapping('NUMBER\\((\\d+)\\)', 'BIGINT', 'Oracle NUMBER -> MySQL BIGINT', 'mysql'),
                TypeMapping('NUMBER\\((\\d+),(\\d+)\\)', 'DECIMAL(\\1,\\2)', 'Oracle NUMBER(p,s) -> MySQL DECIMAL', 'mysql'),
                TypeMapping('VARCHAR2\\((\\d+)\\)', 'VARCHAR(\\1)', 'Oracle VARCHAR2 -> MySQL VARCHAR', 'mysql'),
                TypeMapping('CLOB', 'LONGTEXT', 'Oracle CLOB -> MySQL LONGTEXT', 'mysql'),
                TypeMapping('TIMESTAMP', 'DATETIME', 'Oracle TIMESTAMP -> MySQL DATETIME', 'mysql'),
                TypeMapping('DATE', 'DATE', 'Oracle DATE -> MySQL DATE', 'mysql'),
            ],
            
            'PostgreSQL_to_MySQL': [
                TypeMapping('SERIAL', 'INT AUTO_INCREMENT', 'PostgreSQL SERIAL -> MySQL AUTO_INCREMENT', 'mysql'),
                TypeMapping('BIGSERIAL', 'BIGINT AUTO_INCREMENT', 'PostgreSQL BIGSERIAL -> MySQL AUTO_INCREMENT', 'mysql'),
                TypeMapping('TEXT', 'LONGTEXT', 'PostgreSQL TEXT -> MySQL LONGTEXT', 'mysql'),
                TypeMapping('BOOLEAN', 'TINYINT(1)', 'PostgreSQL BOOLEAN -> MySQL TINYINT(1)', 'mysql'),
                TypeMapping('TIMESTAMP WITHOUT TIME ZONE', 'DATETIME', 'PostgreSQL TIMESTAMP -> MySQL DATETIME', 'mysql'),
            ],
            
            '标准化规则': [
                TypeMapping('VARCHAR\\((\\d+)\\)', 'VARCHAR(\\1)', '标准化VARCHAR长度'),
                TypeMapping('CHAR\\((\\d+)\\)', 'CHAR(\\1)', '标准化CHAR长度'),
                TypeMapping('(?i)int(?:eger)?(?:\\(\\d+\\))?', 'INT', '标准化整数类型'),
                TypeMapping('(?i)decimal\\((\\d+),(\\d+)\\)', 'DECIMAL(\\1,\\2)', '标准化DECIMAL类型'),
            ]
        }
    
    def add_system_fields_to_tables(self, tables: List[TableInfo], 
                                  template_name: str, 
                                  table_filter: Optional[Dict] = None) -> List[TableInfo]:
        """为表批量添加系统字段"""
        if template_name not in self.system_fields_templates:
            raise ValueError(f"未找到模板: {template_name}")
        
        system_fields = self.system_fields_templates[template_name]
        modified_tables = []
        
        for table in tables:
            # 应用表过滤器
            if table_filter and not self._match_table_filter(table, table_filter):
                modified_tables.append(table)
                continue
            
            # 检查是否已存在同名字段
            existing_field_names = {col.name.lower() for col in table.columns}
            new_columns = []
            
            for sys_field in system_fields:
                if sys_field.name.lower() not in existing_field_names:
                    new_column = ColumnInfo(
                        name=sys_field.name,
                        data_type=sys_field.data_type,
                        nullable=sys_field.nullable,
                        default_value=sys_field.default_value,
                        comment=sys_field.comment
                    )
                    new_columns.append((new_column, sys_field.position))
            
            # 根据位置插入新字段
            updated_columns = self._insert_columns_by_position(table.columns, new_columns)
            
            # 创建新的表信息
            updated_table = TableInfo(
                database=table.database,
                schema=table.schema,
                name=table.name,
                columns=updated_columns,
                primary_keys=table.primary_keys.copy(),
                foreign_keys=table.foreign_keys.copy() if table.foreign_keys else [],
                indexes=table.indexes.copy() if table.indexes else [],
                comment=table.comment
            )
            
            modified_tables.append(updated_table)
        
        return modified_tables
    
    def _match_table_filter(self, table: TableInfo, table_filter: Dict) -> bool:
        """检查表是否匹配过滤条件"""
        if 'database' in table_filter and table.database not in table_filter['database']:
            return False
        if 'schema' in table_filter and table.schema not in table_filter['schema']:
            return False
        if 'table_name_pattern' in table_filter:
            pattern = table_filter['table_name_pattern']
            if not re.search(pattern, table.name, re.IGNORECASE):
                return False
        return True
    
    def _insert_columns_by_position(self, existing_columns: List[ColumnInfo], 
                                  new_columns: List[Tuple[ColumnInfo, str]]) -> List[ColumnInfo]:
        """根据位置策略插入新字段"""
        result = existing_columns.copy()
        
        # 处理开始位置的字段
        start_columns = [col for col, pos in new_columns if pos == 'start']
        result = start_columns + result
        
        # 处理结束位置的字段
        end_columns = [col for col, pos in new_columns if pos == 'end']
        result.extend(end_columns)
        
        # 处理指定位置的字段 (after:field_name)
        for col, pos in new_columns:
            if pos.startswith('after:'):
                target_field = pos[6:]  # 移除 'after:' 前缀
                for i, existing_col in enumerate(result):
                    if existing_col.name.lower() == target_field.lower():
                        result.insert(i + 1, col)
                        break
        
        return result
    
    def convert_column_types(self, tables: List[TableInfo], 
                           mapping_rule: str,
                           custom_mappings: Optional[List[TypeMapping]] = None) -> Tuple[List[TableInfo], List[Dict]]:
        """批量转换字段类型"""
        if mapping_rule not in self.type_mappings and not custom_mappings:
            raise ValueError(f"未找到映射规则: {mapping_rule}")
        
        # 确定使用的映射规则
        mappings = custom_mappings if custom_mappings else self.type_mappings[mapping_rule]
        
        modified_tables = []
        conversion_log = []
        
        for table in tables:
            table_changed = False
            new_columns = []
            
            for column in table.columns:
                original_type = column.data_type
                new_type = self._apply_type_mappings(original_type, mappings)
                
                if new_type != original_type:
                    # 记录转换
                    conversion_log.append({
                        'database': table.database,
                        'schema': table.schema,
                        'table': table.name,
                        'column': column.name,
                        'original_type': original_type,
                        'new_type': new_type
                    })
                    table_changed = True
                
                # 创建新的字段信息
                new_column = ColumnInfo(
                    name=column.name,
                    data_type=new_type,
                    length=column.length,
                    precision=column.precision,
                    scale=column.scale,
                    nullable=column.nullable,
                    default_value=column.default_value,
                    comment=column.comment,
                    constraints=column.constraints.copy() if column.constraints else []
                )
                new_columns.append(new_column)
            
            # 创建新的表信息
            new_table = TableInfo(
                database=table.database,
                schema=table.schema,
                name=table.name,
                columns=new_columns,
                primary_keys=table.primary_keys.copy(),
                foreign_keys=table.foreign_keys.copy() if table.foreign_keys else [],
                indexes=table.indexes.copy() if table.indexes else [],
                comment=table.comment
            )
            
            modified_tables.append(new_table)
        
        return modified_tables, conversion_log
    
    def _apply_type_mappings(self, original_type: str, mappings: List[TypeMapping]) -> str:
        """应用类型映射规则"""
        for mapping in mappings:
            pattern = mapping.source_pattern
            replacement = mapping.target_type
            
            # 尝试匹配和替换
            match = re.search(pattern, original_type, re.IGNORECASE)
            if match:
                # 如果replacement中包含反向引用，需要处理
                if '\\' in replacement:
                    # 使用re.sub进行替换以支持捕获组
                    new_type = re.sub(pattern, replacement, original_type, flags=re.IGNORECASE)
                else:
                    new_type = replacement
                return new_type
        
        return original_type
    
    def create_custom_system_fields(self, fields_config: List[Dict]) -> List[SystemField]:
        """创建自定义系统字段"""
        custom_fields = []
        
        for field_config in fields_config:
            field = SystemField(
                name=field_config['name'],
                data_type=field_config['data_type'],
                nullable=field_config.get('nullable', True),
                default_value=field_config.get('default_value'),
                comment=field_config.get('comment'),
                position=field_config.get('position', 'end')
            )
            custom_fields.append(field)
        
        return custom_fields
    
    def add_custom_system_fields(self, tables: List[TableInfo], 
                               custom_fields: List[SystemField],
                               table_filter: Optional[Dict] = None) -> List[TableInfo]:
        """添加自定义系统字段"""
        modified_tables = []
        
        for table in tables:
            # 应用表过滤器
            if table_filter and not self._match_table_filter(table, table_filter):
                modified_tables.append(table)
                continue
            
            # 检查是否已存在同名字段
            existing_field_names = {col.name.lower() for col in table.columns}
            new_columns = []
            
            for sys_field in custom_fields:
                if sys_field.name.lower() not in existing_field_names:
                    new_column = ColumnInfo(
                        name=sys_field.name,
                        data_type=sys_field.data_type,
                        nullable=sys_field.nullable,
                        default_value=sys_field.default_value,
                        comment=sys_field.comment
                    )
                    new_columns.append((new_column, sys_field.position))
            
            # 根据位置插入新字段
            updated_columns = self._insert_columns_by_position(table.columns, new_columns)
            
            # 创建新的表信息
            updated_table = TableInfo(
                database=table.database,
                schema=table.schema,
                name=table.name,
                columns=updated_columns,
                primary_keys=table.primary_keys.copy(),
                foreign_keys=table.foreign_keys.copy() if table.foreign_keys else [],
                indexes=table.indexes.copy() if table.indexes else [],
                comment=table.comment
            )
            
            modified_tables.append(updated_table)
        
        return modified_tables
    
    def create_custom_type_mappings(self, mappings_config: List[Dict]) -> List[TypeMapping]:
        """创建自定义类型映射规则"""
        custom_mappings = []
        
        for mapping_config in mappings_config:
            mapping = TypeMapping(
                source_pattern=mapping_config['source_pattern'],
                target_type=mapping_config['target_type'],
                description=mapping_config.get('description', ''),
                database_type=mapping_config.get('database_type', 'all')
            )
            custom_mappings.append(mapping)
        
        return custom_mappings
    
    def preview_changes(self, tables: List[TableInfo], 
                       operation: str, 
                       **kwargs) -> List[Dict]:
        """预览变更操作的影响"""
        preview_results = []
        
        if operation == 'add_system_fields':
            template_name = kwargs.get('template_name')
            table_filter = kwargs.get('table_filter')
            
            if template_name not in self.system_fields_templates:
                return []
            
            system_fields = self.system_fields_templates[template_name]
            
            for table in tables:
                if table_filter and not self._match_table_filter(table, table_filter):
                    continue
                
                existing_field_names = {col.name.lower() for col in table.columns}
                fields_to_add = []
                
                for sys_field in system_fields:
                    if sys_field.name.lower() not in existing_field_names:
                        fields_to_add.append({
                            'name': sys_field.name,
                            'type': sys_field.data_type,
                            'position': sys_field.position
                        })
                
                if fields_to_add:
                    preview_results.append({
                        'table': f"{table.database}.{table.schema}.{table.name}",
                        'current_fields': len(table.columns),
                        'fields_to_add': fields_to_add,
                        'new_total': len(table.columns) + len(fields_to_add)
                    })
        
        elif operation == 'convert_types':
            mapping_rule = kwargs.get('mapping_rule')
            custom_mappings = kwargs.get('custom_mappings')
            
            mappings = custom_mappings if custom_mappings else self.type_mappings.get(mapping_rule, [])
            
            for table in tables:
                conversions = []
                for column in table.columns:
                    new_type = self._apply_type_mappings(column.data_type, mappings)
                    if new_type != column.data_type:
                        conversions.append({
                            'column': column.name,
                            'from': column.data_type,
                            'to': new_type
                        })
                
                if conversions:
                    preview_results.append({
                        'table': f"{table.database}.{table.schema}.{table.name}",
                        'conversions': conversions
                    })
        
        return preview_results
    
    def save_custom_template(self, template_name: str, fields: List[SystemField], 
                           file_path: Optional[str] = None) -> str:
        """保存自定义字段模板"""
        if not file_path:
            file_path = f"data/templates/{template_name}.json"
        
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        template_data = {
            'name': template_name,
            'created_at': datetime.now().isoformat(),
            'fields': []
        }
        
        for field in fields:
            field_data = {
                'name': field.name,
                'data_type': field.data_type,
                'nullable': field.nullable,
                'default_value': field.default_value,
                'comment': field.comment,
                'position': field.position
            }
            template_data['fields'].append(field_data)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(template_data, f, ensure_ascii=False, indent=2)
        
        return file_path
    
    def load_custom_template(self, file_path: str) -> Tuple[str, List[SystemField]]:
        """加载自定义字段模板"""
        with open(file_path, 'r', encoding='utf-8') as f:
            template_data = json.load(f)
        
        fields = []
        for field_data in template_data['fields']:
            field = SystemField(
                name=field_data['name'],
                data_type=field_data['data_type'],
                nullable=field_data.get('nullable', True),
                default_value=field_data.get('default_value'),
                comment=field_data.get('comment'),
                position=field_data.get('position', 'end')
            )
            fields.append(field)
        
        return template_data['name'], fields