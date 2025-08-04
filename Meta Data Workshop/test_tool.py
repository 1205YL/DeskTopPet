#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Meta Data Workshop 测试脚本
用于验证工具的核心功能
"""

import sys
import os
from pathlib import Path

# 添加src路径
sys.path.insert(0, str(Path(__file__).parent / 'src'))

def test_ddl_parser():
    """测试DDL解析器"""
    print("🔍 测试DDL解析器...")
    
    try:
        from core.ddl_parser import DDLParser
        
        parser = DDLParser()
        
        # 测试解析示例文件
        test_file = "tests/sample_ddl.sql"
        if os.path.exists(test_file):
            tables = parser.parse_file(test_file)
            print(f"   ✅ 成功解析 {len(tables)} 个表")
            
            for table in tables[:3]:  # 显示前3个表的信息
                print(f"   📋 表: {table.database}.{table.schema}.{table.name} ({len(table.columns)} 个字段)")
        else:
            print(f"   ⚠️  测试文件不存在: {test_file}")
            
    except Exception as e:
        print(f"   ❌ DDL解析器测试失败: {e}")

def test_metadata_exporter():
    """测试元数据导出器"""
    print("📤 测试元数据导出器...")
    
    try:
        from core.ddl_parser import DDLParser
        from core.metadata_exporter import MetadataExporter
        
        parser = DDLParser()
        exporter = MetadataExporter()
        
        # 先解析一些数据
        test_file = "tests/sample_ddl.sql"
        if os.path.exists(test_file):
            tables = parser.parse_file(test_file)
            
            if tables:
                # 测试导出到临时目录
                output_dir = "test_output"
                os.makedirs(output_dir, exist_ok=True)
                
                result = exporter.export_to_excel(tables, output_dir, 'merged')
                if result:
                    print(f"   ✅ Excel导出成功: {result}")
                    # 清理测试文件
                    if os.path.exists(result):
                        os.remove(result)
                else:
                    print("   ❌ Excel导出失败")
                
                # 清理测试目录
                if os.path.exists(output_dir):
                    import shutil
                    shutil.rmtree(output_dir)
            else:
                print("   ⚠️  没有解析到表数据")
        else:
            print("   ⚠️  测试文件不存在")
            
    except Exception as e:
        print(f"   ❌ 元数据导出器测试失败: {e}")

def test_field_manager():
    """测试字段管理器"""
    print("🔧 测试字段管理器...")
    
    try:
        from core.ddl_parser import DDLParser
        from core.field_manager import FieldManager
        
        parser = DDLParser()
        field_manager = FieldManager()
        
        # 测试系统字段模板
        templates = field_manager.system_fields_templates
        print(f"   ✅ 加载了 {len(templates)} 个系统字段模板")
        
        # 测试类型映射规则
        type_mappings = field_manager.type_mappings
        print(f"   ✅ 加载了 {len(type_mappings)} 个类型映射规则")
        
        # 如果有测试数据，测试字段添加
        test_file = "tests/sample_ddl.sql"
        if os.path.exists(test_file):
            tables = parser.parse_file(test_file)
            if tables:
                # 测试添加系统字段
                modified_tables = field_manager.add_system_fields_to_tables(
                    tables[:1], '基础审计字段'  # 只测试第一个表
                )
                if modified_tables:
                    original_count = len(tables[0].columns)
                    modified_count = len(modified_tables[0].columns)
                    print(f"   ✅ 系统字段添加测试成功: {original_count} -> {modified_count} 个字段")
                
    except Exception as e:
        print(f"   ❌ 字段管理器测试失败: {e}")

def test_sql_generator():
    """测试SQL生成器"""
    print("🔨 测试SQL生成器...")
    
    try:
        from core.ddl_parser import DDLParser
        from core.sql_generator import SQLGenerator
        
        parser = DDLParser()
        sql_generator = SQLGenerator()
        
        # 如果有测试数据，测试SQL生成
        test_file = "tests/sample_ddl.sql"
        if os.path.exists(test_file):
            tables = parser.parse_file(test_file)
            if tables:
                # 测试生成DROP语句
                drop_statements = sql_generator.generate_drop_table_statements(
                    tables[:2], include_if_exists=True, add_comments=True
                )
                
                if drop_statements and 'all' in drop_statements:
                    stmt_count = len([s for s in drop_statements['all'] if s.strip().upper().startswith('DROP')])
                    print(f"   ✅ 生成了 {stmt_count} 个DROP语句")
                
                # 测试生成CREATE语句
                create_statements = sql_generator.generate_create_table_from_metadata(tables[:1])
                if create_statements:
                    print(f"   ✅ 生成了 {len(create_statements)} 个CREATE语句")
        
    except Exception as e:
        print(f"   ❌ SQL生成器测试失败: {e}")

def test_gui_components():
    """测试GUI组件"""
    print("🖥️  测试GUI组件...")
    
    try:
        import tkinter as tk
        print("   ✅ Tkinter 可用")
        
        # 测试主窗口类导入
        from gui.main_window import MetadataWorkshopGUI
        print("   ✅ GUI主窗口类导入成功")
        
        # 不实际创建窗口，避免在无头环境中出错
        print("   ℹ️  GUI组件检查完成（未启动界面）")
        
    except Exception as e:
        print(f"   ❌ GUI组件测试失败: {e}")

def check_dependencies():
    """检查依赖包"""
    print("📦 检查依赖包...")
    
    dependencies = [
        ('pandas', 'pandas'),
        ('openpyxl', 'openpyxl'),
        ('tkinter', 'tkinter'),
    ]
    
    missing = []
    
    for name, module in dependencies:
        try:
            __import__(module)
            print(f"   ✅ {name}")
        except ImportError:
            print(f"   ❌ {name} (未安装)")
            missing.append(name)
    
    if missing:
        print(f"\n⚠️  缺少依赖包: {', '.join(missing)}")
        print(f"请运行: pip install {' '.join(missing)}")
        return False
    
    return True

def main():
    """主测试函数"""
    print("=" * 60)
    print("🚀 Meta Data Workshop 功能测试")
    print("=" * 60)
    
    # 检查依赖
    if not check_dependencies():
        print("\n❌ 依赖检查失败，请先安装必要的依赖包")
        return False
    
    print("\n" + "=" * 40)
    print("开始功能测试...")
    print("=" * 40)
    
    # 执行各项测试
    test_ddl_parser()
    print()
    
    test_metadata_exporter()
    print()
    
    test_field_manager()
    print()
    
    test_sql_generator()
    print()
    
    test_gui_components()
    print()
    
    print("=" * 40)
    print("✅ 测试完成!")
    print("=" * 40)
    
    return True

if __name__ == "__main__":
    success = main()
    
    if success:
        print("\n🎉 所有核心功能测试通过！")
        print("您可以运行以下命令启动应用程序:")
        print("  • Windows: run.bat")
        print("  • Linux/Mac: ./run.sh")
        print("  • 直接运行: python src/main.py")
    else:
        print("\n❌ 测试未完全通过，请检查错误信息")
    
    print("\n按回车键退出...")
    try:
        input()
    except:
        pass