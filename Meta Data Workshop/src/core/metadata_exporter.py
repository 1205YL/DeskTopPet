"""
元数据导出模块
支持将解析的元数据导出为多种格式（Excel、CSV、JSON）
"""

import pandas as pd
import json
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from collections import defaultdict

from .ddl_parser import TableInfo, ColumnInfo


class MetadataExporter:
    """元数据导出器"""
    
    def __init__(self):
        self.export_timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    
    def export_all_formats(self, tables: List[TableInfo], output_dir: str, 
                          export_mode: str = 'merged') -> Dict[str, str]:
        """导出所有格式的文件"""
        results = {}
        
        # 确保输出目录存在
        os.makedirs(output_dir, exist_ok=True)
        
        # 导出Excel
        excel_path = self.export_to_excel(tables, output_dir, export_mode)
        if excel_path:
            results['excel'] = excel_path
        
        # 导出CSV
        csv_paths = self.export_to_csv(tables, output_dir, export_mode)
        if csv_paths:
            results['csv'] = csv_paths
        
        # 导出JSON
        json_path = self.export_to_json(tables, output_dir)
        if json_path:
            results['json'] = json_path
        
        return results
    
    def export_to_excel(self, tables: List[TableInfo], output_dir: str, 
                       export_mode: str = 'merged') -> Optional[str]:
        """导出到Excel文件"""
        try:
            if export_mode == 'merged':
                return self._export_excel_merged(tables, output_dir)
            elif export_mode == 'by_schema':
                return self._export_excel_by_schema(tables, output_dir)
            elif export_mode == 'by_table':
                return self._export_excel_by_table(tables, output_dir)
            else:
                return self._export_excel_merged(tables, output_dir)
        except Exception as e:
            print(f"Excel导出失败: {e}")
            return None
    
    def _export_excel_merged(self, tables: List[TableInfo], output_dir: str) -> str:
        """合并导出到单个Excel文件"""
        filename = f"metadata_merged_{self.export_timestamp}.xlsx"
        filepath = os.path.join(output_dir, filename)
        
        # 准备数据
        all_data = []
        summary_data = []
        
        for table in tables:
            for column in table.columns:
                all_data.append({
                    '数据库': table.database,
                    '模式': table.schema,
                    '表名': table.name,
                    '字段名': column.name,
                    '字段类型': column.data_type,
                    '长度': column.length,
                    '精度': column.precision,
                    '标度': column.scale,
                    '可为空': '是' if column.nullable else '否',
                    '默认值': column.default_value,
                    '注释': column.comment,
                    '是否主键': '是' if column.name in table.primary_keys else '否'
                })
            
            # 添加表汇总信息
            summary_data.append({
                '数据库': table.database,
                '模式': table.schema,
                '表名': table.name,
                '字段数量': len(table.columns),
                '主键字段': ', '.join(table.primary_keys) if table.primary_keys else '',
                '表注释': table.comment or ''
            })
        
        # 写入Excel
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            # 详细字段信息
            df_detail = pd.DataFrame(all_data)
            df_detail.to_excel(writer, sheet_name='字段详情', index=False)
            
            # 表汇总信息
            df_summary = pd.DataFrame(summary_data)
            df_summary.to_excel(writer, sheet_name='表汇总', index=False)
            
            # 统计信息
            stats_data = self._generate_statistics(tables)
            df_stats = pd.DataFrame(stats_data)
            df_stats.to_excel(writer, sheet_name='统计信息', index=False)
        
        return filepath
    
    def _export_excel_by_schema(self, tables: List[TableInfo], output_dir: str) -> str:
        """按模式分Sheet导出"""
        filename = f"metadata_by_schema_{self.export_timestamp}.xlsx"
        filepath = os.path.join(output_dir, filename)
        
        # 按模式分组
        schema_groups = defaultdict(list)
        for table in tables:
            schema_key = f"{table.database}.{table.schema}"
            schema_groups[schema_key].append(table)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            for schema_key, schema_tables in schema_groups.items():
                sheet_data = []
                for table in schema_tables:
                    for column in table.columns:
                        sheet_data.append({
                            '表名': table.name,
                            '字段名': column.name,
                            '字段类型': column.data_type,
                            '长度': column.length,
                            '可为空': '是' if column.nullable else '否',
                            '默认值': column.default_value,
                            '注释': column.comment,
                            '是否主键': '是' if column.name in table.primary_keys else '否'
                        })
                
                df = pd.DataFrame(sheet_data)
                # 限制sheet名称长度
                sheet_name = schema_key[:30] if len(schema_key) > 30 else schema_key
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        return filepath
    
    def _export_excel_by_table(self, tables: List[TableInfo], output_dir: str) -> str:
        """按表分Sheet导出（适合表数量较少的情况）"""
        filename = f"metadata_by_table_{self.export_timestamp}.xlsx"
        filepath = os.path.join(output_dir, filename)
        
        with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
            for i, table in enumerate(tables[:50]):  # 限制最多50个表
                sheet_data = []
                for column in table.columns:
                    sheet_data.append({
                        '字段名': column.name,
                        '字段类型': column.data_type,
                        '长度': column.length,
                        '精度': column.precision,
                        '标度': column.scale,
                        '可为空': '是' if column.nullable else '否',
                        '默认值': column.default_value,
                        '注释': column.comment,
                        '是否主键': '是' if column.name in table.primary_keys else '否'
                    })
                
                df = pd.DataFrame(sheet_data)
                sheet_name = f"{table.name}"[:30]  # 限制名称长度
                df.to_excel(writer, sheet_name=sheet_name, index=False)
        
        return filepath
    
    def export_to_csv(self, tables: List[TableInfo], output_dir: str, 
                     export_mode: str = 'merged') -> Dict[str, str]:
        """导出到CSV文件"""
        try:
            csv_files = {}
            
            if export_mode == 'merged':
                # 合并导出
                all_data = []
                for table in tables:
                    for column in table.columns:
                        all_data.append({
                            'database': table.database,
                            'schema': table.schema,
                            'table_name': table.name,
                            'column_name': column.name,
                            'data_type': column.data_type,
                            'length': column.length,
                            'nullable': column.nullable,
                            'default_value': column.default_value,
                            'comment': column.comment,
                            'is_primary_key': column.name in table.primary_keys
                        })
                
                filename = f"metadata_all_{self.export_timestamp}.csv"
                filepath = os.path.join(output_dir, filename)
                df = pd.DataFrame(all_data)
                df.to_csv(filepath, index=False, encoding='utf-8-sig')
                csv_files['all'] = filepath
                
            elif export_mode == 'by_schema':
                # 按模式分文件
                schema_groups = defaultdict(list)
                for table in tables:
                    schema_key = f"{table.database}_{table.schema}"
                    schema_groups[schema_key].extend([
                        {
                            'table_name': table.name,
                            'column_name': col.name,
                            'data_type': col.data_type,
                            'length': col.length,
                            'nullable': col.nullable,
                            'default_value': col.default_value,
                            'comment': col.comment,
                            'is_primary_key': col.name in table.primary_keys
                        } for col in table.columns
                    ])
                
                for schema_key, data in schema_groups.items():
                    filename = f"metadata_{schema_key}_{self.export_timestamp}.csv"
                    filepath = os.path.join(output_dir, filename)
                    df = pd.DataFrame(data)
                    df.to_csv(filepath, index=False, encoding='utf-8-sig')
                    csv_files[schema_key] = filepath
            
            return csv_files
            
        except Exception as e:
            print(f"CSV导出失败: {e}")
            return {}
    
    def export_to_json(self, tables: List[TableInfo], output_dir: str) -> Optional[str]:
        """导出到JSON文件"""
        try:
            filename = f"metadata_{self.export_timestamp}.json"
            filepath = os.path.join(output_dir, filename)
            
            # 转换为可序列化的字典
            export_data = {
                'export_time': datetime.now().isoformat(),
                'total_tables': len(tables),
                'total_columns': sum(len(table.columns) for table in tables),
                'tables': []
            }
            
            for table in tables:
                table_data = {
                    'database': table.database,
                    'schema': table.schema,
                    'name': table.name,
                    'comment': table.comment,
                    'primary_keys': table.primary_keys,
                    'columns': []
                }
                
                for column in table.columns:
                    column_data = {
                        'name': column.name,
                        'data_type': column.data_type,
                        'length': column.length,
                        'precision': column.precision,
                        'scale': column.scale,
                        'nullable': column.nullable,
                        'default_value': column.default_value,
                        'comment': column.comment,
                        'constraints': column.constraints
                    }
                    table_data['columns'].append(column_data)
                
                export_data['tables'].append(table_data)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, ensure_ascii=False, indent=2)
            
            return filepath
            
        except Exception as e:
            print(f"JSON导出失败: {e}")
            return None
    
    def _generate_statistics(self, tables: List[TableInfo]) -> List[Dict]:
        """生成统计信息"""
        stats = []
        
        # 基本统计
        total_tables = len(tables)
        total_columns = sum(len(table.columns) for table in tables)
        
        stats.append({'统计项': '表总数', '数值': total_tables})
        stats.append({'统计项': '字段总数', '数值': total_columns})
        stats.append({'统计项': '平均每表字段数', '数值': round(total_columns / total_tables, 2) if total_tables > 0 else 0})
        
        # 数据库统计
        databases = set(table.database for table in tables)
        stats.append({'统计项': '数据库数量', '数值': len(databases)})
        
        # 模式统计
        schemas = set(f"{table.database}.{table.schema}" for table in tables)
        stats.append({'统计项': '模式数量', '数值': len(schemas)})
        
        # 数据类型统计
        type_counts = defaultdict(int)
        for table in tables:
            for column in table.columns:
                base_type = column.data_type.split('(')[0].upper()
                type_counts[base_type] += 1
        
        # 添加最常用的数据类型
        sorted_types = sorted(type_counts.items(), key=lambda x: x[1], reverse=True)
        for i, (type_name, count) in enumerate(sorted_types[:5]):
            stats.append({'统计项': f'最常用类型{i+1}', '数值': f'{type_name}({count})'})
        
        return stats
    
    def export_custom_format(self, tables: List[TableInfo], output_dir: str, 
                           format_template: Dict[str, Any]) -> Optional[str]:
        """根据自定义模板导出"""
        try:
            filename = f"metadata_custom_{self.export_timestamp}.xlsx"
            filepath = os.path.join(output_dir, filename)
            
            # 根据模板配置生成数据
            export_data = []
            
            for table in tables:
                for column in table.columns:
                    row_data = {}
                    
                    # 根据模板映射字段
                    for template_field, source_field in format_template.get('field_mapping', {}).items():
                        if source_field == 'database':
                            row_data[template_field] = table.database
                        elif source_field == 'schema':
                            row_data[template_field] = table.schema
                        elif source_field == 'table_name':
                            row_data[template_field] = table.name
                        elif source_field == 'column_name':
                            row_data[template_field] = column.name
                        elif source_field == 'data_type':
                            row_data[template_field] = column.data_type
                        elif source_field == 'nullable':
                            row_data[template_field] = '是' if column.nullable else '否'
                        elif source_field == 'is_primary_key':
                            row_data[template_field] = '是' if column.name in table.primary_keys else '否'
                        # 可以继续添加更多字段映射
                    
                    export_data.append(row_data)
            
            # 导出Excel
            df = pd.DataFrame(export_data)
            df.to_excel(filepath, index=False)
            
            return filepath
            
        except Exception as e:
            print(f"自定义格式导出失败: {e}")
            return None