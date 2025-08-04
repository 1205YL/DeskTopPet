"""
主GUI界面模块
提供用户友好的图形界面操作
"""

import sys
import os
import json
import traceback
from pathlib import Path
from typing import List, Dict, Any, Optional

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from tkinter.ttk import Notebook, Frame, Button, Label, Entry, Combobox
import threading

# 添加src路径到系统路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from core.ddl_parser import DDLParser, TableInfo
from core.metadata_exporter import MetadataExporter
from core.field_manager import FieldManager
from core.sql_generator import SQLGenerator


class MetadataWorkshopGUI:
    """Meta Data Workshop 主界面"""
    
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Meta Data Workshop v1.0")
        self.root.geometry("1200x800")
        self.root.minsize(800, 600)
        
        # 设置应用图标和主题
        self.setup_theme()
        
        # 初始化组件
        self.parser = DDLParser()
        self.exporter = MetadataExporter()
        self.field_manager = FieldManager()
        self.sql_generator = SQLGenerator()
        
        # 数据存储
        self.current_tables: List[TableInfo] = []
        self.file_history: List[str] = []
        self.output_directory = os.path.join(os.getcwd(), 'output')
        
        # 创建界面
        self.create_widgets()
        self.load_settings()
        
    def setup_theme(self):
        """设置界面主题"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 配置颜色
        style.configure('Title.TLabel', font=('Arial', 12, 'bold'))
        style.configure('Header.TLabel', font=('Arial', 10, 'bold'))
        style.configure('Info.TLabel', foreground='blue')
        style.configure('Success.TLabel', foreground='green')
        style.configure('Error.TLabel', foreground='red')
        
    def create_widgets(self):
        """创建主界面组件"""
        # 创建主菜单
        self.create_menu()
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建主要内容区域
        self.create_main_content()
        
        # 创建状态栏
        self.create_status_bar()
        
    def create_menu(self):
        """创建菜单栏"""
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # 文件菜单
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="文件", menu=file_menu)
        file_menu.add_command(label="打开DDL文件", command=self.open_file, accelerator="Ctrl+O")
        file_menu.add_command(label="打开多个文件", command=self.open_multiple_files)
        file_menu.add_separator()
        file_menu.add_command(label="最近文件", command=self.show_recent_files)
        file_menu.add_separator()
        file_menu.add_command(label="设置输出目录", command=self.set_output_directory)
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self.root.quit, accelerator="Ctrl+Q")
        
        # 工具菜单
        tools_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="工具", menu=tools_menu)
        tools_menu.add_command(label="清除数据", command=self.clear_data)
        tools_menu.add_command(label="预览解析结果", command=self.preview_parsed_data)
        tools_menu.add_separator()
        tools_menu.add_command(label="导入配置", command=self.import_config)
        tools_menu.add_command(label="导出配置", command=self.export_config)
        
        # 帮助菜单
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="帮助", menu=help_menu)
        help_menu.add_command(label="使用说明", command=self.show_help)
        help_menu.add_command(label="关于", command=self.show_about)
        
        # 绑定快捷键
        self.root.bind('<Control-o>', lambda e: self.open_file())
        self.root.bind('<Control-q>', lambda e: self.root.quit())
        
    def create_toolbar(self):
        """创建工具栏"""
        toolbar_frame = ttk.Frame(self.root)
        toolbar_frame.pack(fill=tk.X, padx=5, pady=2)
        
        # 文件操作按钮
        ttk.Button(toolbar_frame, text="打开文件", command=self.open_file).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar_frame, text="清除数据", command=self.clear_data).pack(side=tk.LEFT, padx=2)
        
        # 分隔符
        ttk.Separator(toolbar_frame, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        # 快速导出按钮
        ttk.Button(toolbar_frame, text="快速导出Excel", command=self.quick_export_excel).pack(side=tk.LEFT, padx=2)
        ttk.Button(toolbar_frame, text="快速生成SQL", command=self.quick_generate_sql).pack(side=tk.LEFT, padx=2)
        
        # 状态信息
        self.file_info_label = ttk.Label(toolbar_frame, text="未加载文件")
        self.file_info_label.pack(side=tk.RIGHT, padx=10)
        
    def create_main_content(self):
        """创建主要内容区域"""
        # 创建笔记本控件（标签页）
        self.notebook = Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 创建各个功能页面
        self.create_file_management_tab()
        self.create_metadata_export_tab()
        self.create_field_management_tab()
        self.create_sql_generation_tab()
        self.create_settings_tab()
        
    def create_file_management_tab(self):
        """创建文件管理标签页"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="文件管理")
        
        # 文件选择区域
        file_frame = ttk.LabelFrame(tab_frame, text="文件选择", padding=10)
        file_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 文件路径输入
        path_frame = ttk.Frame(file_frame)
        path_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(path_frame, text="文件路径:").pack(side=tk.LEFT)
        self.file_path_var = tk.StringVar()
        path_entry = ttk.Entry(path_frame, textvariable=self.file_path_var, width=60)
        path_entry.pack(side=tk.LEFT, padx=(10, 5), fill=tk.X, expand=True)
        
        ttk.Button(path_frame, text="浏览", command=self.browse_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(path_frame, text="解析", command=self.parse_file).pack(side=tk.LEFT, padx=5)
        
        # 文件编码选择
        encoding_frame = ttk.Frame(file_frame)
        encoding_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(encoding_frame, text="文件编码:").pack(side=tk.LEFT)
        self.encoding_var = tk.StringVar(value="utf-8")
        encoding_combo = ttk.Combobox(encoding_frame, textvariable=self.encoding_var, 
                                    values=["utf-8", "gbk", "latin-1", "ascii"], width=15)
        encoding_combo.pack(side=tk.LEFT, padx=(10, 0))
        
        # 解析结果显示区域
        result_frame = ttk.LabelFrame(tab_frame, text="解析结果", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # 创建表格显示解析的表信息
        columns = ('数据库', '模式', '表名', '字段数', '主键', '注释')
        self.result_tree = ttk.Treeview(result_frame, columns=columns, show='headings', height=15)
        
        for col in columns:
            self.result_tree.heading(col, text=col)
            self.result_tree.column(col, width=100, anchor=tk.CENTER)
        
        # 添加滚动条
        result_scrollbar = ttk.Scrollbar(result_frame, orient=tk.VERTICAL, command=self.result_tree.yview)
        self.result_tree.configure(yscrollcommand=result_scrollbar.set)
        
        self.result_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        result_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 绑定双击事件
        self.result_tree.bind('<Double-1>', self.show_table_details)
        
    def create_metadata_export_tab(self):
        """创建元数据导出标签页"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="元数据导出")
        
        # 导出选项区域
        options_frame = ttk.LabelFrame(tab_frame, text="导出选项", padding=10)
        options_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 导出模式选择
        mode_frame = ttk.Frame(options_frame)
        mode_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(mode_frame, text="导出模式:").pack(side=tk.LEFT)
        self.export_mode_var = tk.StringVar(value="merged")
        
        modes = [("合并导出", "merged"), ("按模式分组", "by_schema"), ("按表分组", "by_table")]
        for text, value in modes:
            ttk.Radiobutton(mode_frame, text=text, variable=self.export_mode_var, 
                          value=value).pack(side=tk.LEFT, padx=10)
        
        # 导出格式选择
        format_frame = ttk.Frame(options_frame)
        format_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(format_frame, text="导出格式:").pack(side=tk.LEFT)
        
        self.export_excel_var = tk.BooleanVar(value=True)
        self.export_csv_var = tk.BooleanVar(value=False)
        self.export_json_var = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(format_frame, text="Excel", variable=self.export_excel_var).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(format_frame, text="CSV", variable=self.export_csv_var).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(format_frame, text="JSON", variable=self.export_json_var).pack(side=tk.LEFT, padx=10)
        
        # 导出按钮
        export_button_frame = ttk.Frame(options_frame)
        export_button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(export_button_frame, text="开始导出", command=self.export_metadata).pack(side=tk.LEFT, padx=5)
        ttk.Button(export_button_frame, text="预览数据", command=self.preview_export_data).pack(side=tk.LEFT, padx=5)
        
        # 导出日志区域
        log_frame = ttk.LabelFrame(tab_frame, text="导出日志", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.export_log = scrolledtext.ScrolledText(log_frame, height=20)
        self.export_log.pack(fill=tk.BOTH, expand=True)
        
    def create_field_management_tab(self):
        """创建字段管理标签页"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="字段管理")
        
        # 创建子标签页
        field_notebook = Notebook(tab_frame)
        field_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # 系统字段添加页面
        self.create_system_fields_tab(field_notebook)
        
        # 字段类型转换页面
        self.create_type_conversion_tab(field_notebook)
        
    def create_system_fields_tab(self, parent_notebook):
        """创建系统字段添加子页面"""
        tab_frame = ttk.Frame(parent_notebook)
        parent_notebook.add(tab_frame, text="系统字段添加")
        
        # 模板选择区域
        template_frame = ttk.LabelFrame(tab_frame, text="字段模板", padding=10)
        template_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(template_frame, text="选择模板:").pack(side=tk.LEFT)
        self.field_template_var = tk.StringVar()
        template_combo = ttk.Combobox(template_frame, textvariable=self.field_template_var,
                                    values=list(self.field_manager.system_fields_templates.keys()),
                                    width=30)
        template_combo.pack(side=tk.LEFT, padx=10)
        template_combo.bind('<<ComboboxSelected>>', self.on_template_selected)
        
        ttk.Button(template_frame, text="预览字段", command=self.preview_system_fields).pack(side=tk.LEFT, padx=10)
        
        # 表过滤区域
        filter_frame = ttk.LabelFrame(tab_frame, text="表过滤条件", padding=10)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 数据库和模式过滤
        db_frame = ttk.Frame(filter_frame)
        db_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(db_frame, text="数据库:").pack(side=tk.LEFT)
        self.filter_database_var = tk.StringVar()
        ttk.Entry(db_frame, textvariable=self.filter_database_var, width=20).pack(side=tk.LEFT, padx=5)
        
        ttk.Label(db_frame, text="模式:").pack(side=tk.LEFT, padx=(20, 0))
        self.filter_schema_var = tk.StringVar()
        ttk.Entry(db_frame, textvariable=self.filter_schema_var, width=20).pack(side=tk.LEFT, padx=5)
        
        # 表名模式过滤
        pattern_frame = ttk.Frame(filter_frame)
        pattern_frame.pack(fill=tk.X, pady=2)
        
        ttk.Label(pattern_frame, text="表名模式:").pack(side=tk.LEFT)
        self.filter_pattern_var = tk.StringVar()
        ttk.Entry(pattern_frame, textvariable=self.filter_pattern_var, width=40).pack(side=tk.LEFT, padx=5)
        
        # 操作按钮
        action_frame = ttk.Frame(tab_frame)
        action_frame.pack(fill=tk.X, padx=10, pady=10)
        
        ttk.Button(action_frame, text="预览变更", command=self.preview_field_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="应用变更", command=self.apply_field_changes).pack(side=tk.LEFT, padx=5)
        ttk.Button(action_frame, text="生成DDL", command=self.generate_updated_ddl).pack(side=tk.LEFT, padx=5)
        
        # 预览区域
        preview_frame = ttk.LabelFrame(tab_frame, text="预览", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.field_preview_text = scrolledtext.ScrolledText(preview_frame)
        self.field_preview_text.pack(fill=tk.BOTH, expand=True)
        
    def create_type_conversion_tab(self, parent_notebook):
        """创建字段类型转换子页面"""
        tab_frame = ttk.Frame(parent_notebook)
        parent_notebook.add(tab_frame, text="类型转换")
        
        # 转换规则选择
        rule_frame = ttk.LabelFrame(tab_frame, text="转换规则", padding=10)
        rule_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(rule_frame, text="选择规则:").pack(side=tk.LEFT)
        self.conversion_rule_var = tk.StringVar()
        rule_combo = ttk.Combobox(rule_frame, textvariable=self.conversion_rule_var,
                                values=list(self.field_manager.type_mappings.keys()),
                                width=30)
        rule_combo.pack(side=tk.LEFT, padx=10)
        
        ttk.Button(rule_frame, text="预览转换", command=self.preview_type_conversion).pack(side=tk.LEFT, padx=10)
        ttk.Button(rule_frame, text="应用转换", command=self.apply_type_conversion).pack(side=tk.LEFT, padx=10)
        
        # 转换日志
        log_frame = ttk.LabelFrame(tab_frame, text="转换日志", padding=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.conversion_log_text = scrolledtext.ScrolledText(log_frame)
        self.conversion_log_text.pack(fill=tk.BOTH, expand=True)
        
    def create_sql_generation_tab(self):
        """创建SQL生成标签页"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="SQL生成")
        
        # 生成选项区域
        options_frame = ttk.LabelFrame(tab_frame, text="生成选项", padding=10)
        options_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # SQL类型选择
        type_frame = ttk.Frame(options_frame)
        type_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(type_frame, text="SQL类型:").pack(side=tk.LEFT)
        self.sql_type_var = tk.StringVar(value="drop")
        
        sql_types = [("DROP TABLE", "drop"), ("INSERT...SELECT", "insert"), ("CREATE TABLE", "create")]
        for text, value in sql_types:
            ttk.Radiobutton(type_frame, text=text, variable=self.sql_type_var, 
                          value=value).pack(side=tk.LEFT, padx=10)
        
        # 生成选项
        option_frame = ttk.Frame(options_frame)
        option_frame.pack(fill=tk.X, pady=5)
        
        self.sql_include_comments_var = tk.BooleanVar(value=True)
        self.sql_include_if_exists_var = tk.BooleanVar(value=True)
        self.sql_group_by_schema_var = tk.BooleanVar(value=False)
        
        ttk.Checkbutton(option_frame, text="包含注释", variable=self.sql_include_comments_var).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(option_frame, text="包含IF EXISTS", variable=self.sql_include_if_exists_var).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(option_frame, text="按模式分组", variable=self.sql_group_by_schema_var).pack(side=tk.LEFT, padx=10)
        
        # 生成按钮
        button_frame = ttk.Frame(options_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(button_frame, text="生成SQL", command=self.generate_sql).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="保存到文件", command=self.save_sql_to_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="清空", command=self.clear_sql_output).pack(side=tk.LEFT, padx=5)
        
        # SQL输出区域
        output_frame = ttk.LabelFrame(tab_frame, text="生成的SQL", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.sql_output_text = scrolledtext.ScrolledText(output_frame, font=('Consolas', 10))
        self.sql_output_text.pack(fill=tk.BOTH, expand=True)
        
    def create_settings_tab(self):
        """创建设置标签页"""
        tab_frame = ttk.Frame(self.notebook)
        self.notebook.add(tab_frame, text="设置")
        
        # 输出设置
        output_frame = ttk.LabelFrame(tab_frame, text="输出设置", padding=10)
        output_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 输出目录设置
        dir_frame = ttk.Frame(output_frame)
        dir_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(dir_frame, text="输出目录:").pack(side=tk.LEFT)
        self.output_dir_var = tk.StringVar(value=self.output_directory)
        dir_entry = ttk.Entry(dir_frame, textvariable=self.output_dir_var, width=50)
        dir_entry.pack(side=tk.LEFT, padx=10, fill=tk.X, expand=True)
        ttk.Button(dir_frame, text="浏览", command=self.browse_output_directory).pack(side=tk.LEFT, padx=5)
        
        # 应用程序设置
        app_frame = ttk.LabelFrame(tab_frame, text="应用设置", padding=10)
        app_frame.pack(fill=tk.X, padx=10, pady=5)
        
        # 自动保存设置
        self.auto_save_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(app_frame, text="自动保存解析结果", variable=self.auto_save_var).pack(anchor=tk.W, pady=2)
        
        self.show_progress_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(app_frame, text="显示处理进度", variable=self.show_progress_var).pack(anchor=tk.W, pady=2)
        
        # 保存设置按钮
        ttk.Button(app_frame, text="保存设置", command=self.save_settings).pack(pady=10)
        
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        # 状态标签
        self.status_label = ttk.Label(self.status_bar, text="就绪")
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self.status_bar, variable=self.progress_var, length=200)
        self.progress_bar.pack(side=tk.RIGHT, padx=5, pady=2)
        
        # 表计数标签
        self.table_count_label = ttk.Label(self.status_bar, text="")
        self.table_count_label.pack(side=tk.RIGHT, padx=10)
        
    # 事件处理方法
    def browse_file(self):
        """浏览文件"""
        file_path = filedialog.askopenfilename(
            title="选择DDL文件",
            filetypes=[
                ("所有支持格式", "*.sql;*.txt;*.sp"),
                ("SQL文件", "*.sql"),
                ("文本文件", "*.txt"),
                ("存储过程文件", "*.sp"),
                ("所有文件", "*.*")
            ]
        )
        
        if file_path:
            self.file_path_var.set(file_path)
            
    def parse_file(self):
        """解析文件"""
        file_path = self.file_path_var.get().strip()
        if not file_path:
            messagebox.showerror("错误", "请先选择文件")
            return
            
        if not os.path.exists(file_path):
            messagebox.showerror("错误", "文件不存在")
            return
        
        # 在后台线程中执行解析
        self.set_status("正在解析文件...")
        self.progress_var.set(0)
        
        def parse_worker():
            try:
                encoding = self.encoding_var.get()
                tables = self.parser.parse_file(file_path, encoding)
                
                # 在主线程中更新UI
                self.root.after(0, lambda: self.on_parse_complete(tables, file_path))
                
            except Exception as e:
                error_msg = f"解析文件时出错: {str(e)}"
                self.root.after(0, lambda: self.on_parse_error(error_msg))
        
        threading.Thread(target=parse_worker, daemon=True).start()
        
    def on_parse_complete(self, tables: List[TableInfo], file_path: str):
        """解析完成回调"""
        self.current_tables = tables
        self.update_table_display()
        
        # 更新文件历史
        if file_path not in self.file_history:
            self.file_history.append(file_path)
            if len(self.file_history) > 10:
                self.file_history = self.file_history[-10:]
        
        self.set_status(f"解析完成，共找到 {len(tables)} 个表")
        self.progress_var.set(100)
        
        # 更新文件信息显示
        filename = os.path.basename(file_path)
        self.file_info_label.config(text=f"已加载: {filename}")
        
    def on_parse_error(self, error_msg: str):
        """解析错误回调"""
        messagebox.showerror("解析错误", error_msg)
        self.set_status("解析失败")
        self.progress_var.set(0)
        
    def update_table_display(self):
        """更新表格显示"""
        # 清空现有数据
        for item in self.result_tree.get_children():
            self.result_tree.delete(item)
        
        # 添加新数据
        for table in self.current_tables:
            primary_keys = ', '.join(table.primary_keys) if table.primary_keys else ''
            comment = table.comment or ''
            
            self.result_tree.insert('', tk.END, values=(
                table.database,
                table.schema,
                table.name,
                len(table.columns),
                primary_keys,
                comment
            ))
        
        # 更新计数显示
        self.table_count_label.config(text=f"表: {len(self.current_tables)}")
        
    def set_status(self, message: str):
        """设置状态栏消息"""
        self.status_label.config(text=message)
        self.root.update_idletasks()
        
    # 其他功能方法的实现...
    def open_file(self):
        """打开文件菜单项"""
        self.browse_file()
        
    def open_multiple_files(self):
        """打开多个文件"""
        file_paths = filedialog.askopenfilenames(
            title="选择多个DDL文件",
            filetypes=[
                ("所有支持格式", "*.sql;*.txt;*.sp"),
                ("SQL文件", "*.sql"),
                ("文本文件", "*.txt"),
                ("存储过程文件", "*.sp")
            ]
        )
        
        if file_paths:
            self.parse_multiple_files(file_paths)
            
    def parse_multiple_files(self, file_paths: List[str]):
        """解析多个文件"""
        all_tables = []
        total_files = len(file_paths)
        
        self.set_status(f"正在解析 {total_files} 个文件...")
        
        def parse_worker():
            try:
                for i, file_path in enumerate(file_paths):
                    encoding = self.encoding_var.get()
                    tables = self.parser.parse_file(file_path, encoding)
                    all_tables.extend(tables)
                    
                    # 更新进度
                    progress = (i + 1) / total_files * 100
                    self.root.after(0, lambda p=progress: self.progress_var.set(p))
                
                self.root.after(0, lambda: self.on_parse_complete(all_tables, f"{total_files} files"))
                
            except Exception as e:
                error_msg = f"解析文件时出错: {str(e)}"
                self.root.after(0, lambda: self.on_parse_error(error_msg))
        
        threading.Thread(target=parse_worker, daemon=True).start()
        
    def show_recent_files(self):
        """显示最近文件"""
        if not self.file_history:
            messagebox.showinfo("信息", "没有最近文件")
            return
            
        # 创建文件选择窗口
        recent_window = tk.Toplevel(self.root)
        recent_window.title("最近文件")
        recent_window.geometry("500x300")
        
        listbox = tk.Listbox(recent_window)
        listbox.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        for file_path in reversed(self.file_history):
            listbox.insert(tk.END, file_path)
        
        def on_select():
            selection = listbox.curselection()
            if selection:
                selected_file = listbox.get(selection[0])
                self.file_path_var.set(selected_file)
                recent_window.destroy()
        
        button_frame = ttk.Frame(recent_window)
        button_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Button(button_frame, text="选择", command=on_select).pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="取消", command=recent_window.destroy).pack(side=tk.RIGHT)
        
    def clear_data(self):
        """清除数据"""
        self.current_tables = []
        self.update_table_display()
        self.file_path_var.set("")
        self.file_info_label.config(text="未加载文件")
        self.set_status("数据已清除")
        
    def set_output_directory(self):
        """设置输出目录"""
        directory = filedialog.askdirectory(title="选择输出目录")
        if directory:
            self.output_directory = directory
            self.output_dir_var.set(directory)
            
    def browse_output_directory(self):
        """浏览输出目录"""
        self.set_output_directory()
        
    def quick_export_excel(self):
        """快速导出Excel"""
        if not self.current_tables:
            messagebox.showwarning("警告", "没有数据可导出")
            return
            
        try:
            self.set_status("正在导出Excel...")
            
            result = self.exporter.export_to_excel(
                self.current_tables, 
                self.output_directory, 
                'merged'
            )
            
            if result:
                messagebox.showinfo("成功", f"Excel文件已导出到:\n{result}")
                self.set_status("Excel导出完成")
            else:
                messagebox.showerror("错误", "Excel导出失败")
                
        except Exception as e:
            messagebox.showerror("错误", f"导出时出错: {str(e)}")
            
    def quick_generate_sql(self):
        """快速生成SQL"""
        if not self.current_tables:
            messagebox.showwarning("警告", "没有数据可生成SQL")
            return
            
        try:
            drop_statements = self.sql_generator.generate_drop_table_statements(
                self.current_tables,
                include_if_exists=True,
                add_comments=True,
                group_by_schema=False
            )
            
            sql_content = "\n".join(drop_statements.get('all', []))
            self.sql_output_text.delete(1.0, tk.END)
            self.sql_output_text.insert(1.0, sql_content)
            
            # 切换到SQL生成标签页
            self.notebook.select(3)  # SQL生成是第4个标签页（索引3）
            
            self.set_status("SQL生成完成")
            
        except Exception as e:
            messagebox.showerror("错误", f"生成SQL时出错: {str(e)}")
    
    # 添加其他必要的方法实现
    def show_table_details(self, event):
        """显示表详情"""
        selection = self.result_tree.selection()
        if not selection:
            return
            
        item = self.result_tree.item(selection[0])
        values = item['values']
        
        if len(values) < 3:
            return
            
        database, schema, table_name = values[0], values[1], values[2]
        
        # 查找对应的表对象
        target_table = None
        for table in self.current_tables:
            if (table.database == database and 
                table.schema == schema and 
                table.name == table_name):
                target_table = table
                break
        
        if target_table:
            self.show_table_detail_window(target_table)
    
    def show_table_detail_window(self, table: TableInfo):
        """显示表详情窗口"""
        detail_window = tk.Toplevel(self.root)
        detail_window.title(f"表详情 - {table.database}.{table.schema}.{table.name}")
        detail_window.geometry("800x600")
        
        # 创建表格显示字段信息
        columns = ('字段名', '数据类型', '长度', '可为空', '默认值', '注释')
        tree = ttk.Treeview(detail_window, columns=columns, show='headings')
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=120)
        
        # 添加字段数据
        for column in table.columns:
            tree.insert('', tk.END, values=(
                column.name,
                column.data_type,
                column.length or '',
                '是' if column.nullable else '否',
                column.default_value or '',
                column.comment or ''
            ))
        
        tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 添加关闭按钮
        ttk.Button(detail_window, text="关闭", 
                  command=detail_window.destroy).pack(pady=5)
    
    # 添加缺失的方法存根
    def preview_parsed_data(self):
        """预览解析数据"""
        pass
    
    def import_config(self):
        """导入配置"""
        pass
    
    def export_config(self):
        """导出配置"""
        pass
    
    def show_help(self):
        """显示帮助"""
        help_text = """
Meta Data Workshop 使用说明

1. 文件管理
   - 支持打开单个或多个DDL文件
   - 自动检测文件编码
   - 显示解析结果统计

2. 元数据导出
   - 支持Excel、CSV、JSON格式
   - 多种导出模式可选
   - 实时导出日志

3. 字段管理
   - 批量添加系统字段
   - 字段类型批量转换
   - 支持自定义规则

4. SQL生成
   - 生成DROP TABLE语句
   - 生成INSERT...SELECT语句
   - 生成CREATE TABLE语句

快捷键：
Ctrl+O - 打开文件
Ctrl+Q - 退出程序
        """
        
        messagebox.showinfo("使用说明", help_text)
    
    def show_about(self):
        """显示关于信息"""
        about_text = """
Meta Data Workshop v1.0

一款专业的数据库元数据处理工具

功能特性：
• DDL文件解析
• 元数据导出
• 系统字段管理
• SQL语句生成

开发语言：Python
UI框架：Tkinter
        """
        
        messagebox.showinfo("关于", about_text)
    
    def preview_export_data(self):
        """预览导出数据"""
        pass
    
    def export_metadata(self):
        """导出元数据"""
        if not self.current_tables:
            messagebox.showwarning("警告", "没有数据可导出")
            return
        
        try:
            self.set_status("正在导出元数据...")
            
            export_mode = self.export_mode_var.get()
            results = {}
            
            if self.export_excel_var.get():
                excel_path = self.exporter.export_to_excel(
                    self.current_tables, self.output_directory, export_mode)
                if excel_path:
                    results['Excel'] = excel_path
            
            if self.export_csv_var.get():
                csv_paths = self.exporter.export_to_csv(
                    self.current_tables, self.output_directory, export_mode)
                if csv_paths:
                    results['CSV'] = csv_paths
            
            if self.export_json_var.get():
                json_path = self.exporter.export_to_json(
                    self.current_tables, self.output_directory)
                if json_path:
                    results['JSON'] = json_path
            
            # 显示结果
            if results:
                result_text = "导出完成！\n\n"
                for format_type, paths in results.items():
                    if isinstance(paths, dict):
                        result_text += f"{format_type}文件:\n"
                        for key, path in paths.items():
                            result_text += f"  {key}: {path}\n"
                    else:
                        result_text += f"{format_type}文件: {paths}\n"
                
                self.export_log.delete(1.0, tk.END)
                self.export_log.insert(1.0, result_text)
                
                messagebox.showinfo("成功", "元数据导出完成")
                self.set_status("导出完成")
            else:
                messagebox.showerror("错误", "没有选择导出格式")
                
        except Exception as e:
            error_msg = f"导出时出错: {str(e)}"
            messagebox.showerror("错误", error_msg)
            self.export_log.delete(1.0, tk.END)
            self.export_log.insert(1.0, error_msg)
    
    def on_template_selected(self, event):
        """模板选择事件"""
        pass
    
    def preview_system_fields(self):
        """预览系统字段"""
        pass
    
    def preview_field_changes(self):
        """预览字段变更"""
        pass
    
    def apply_field_changes(self):
        """应用字段变更"""
        pass
    
    def generate_updated_ddl(self):
        """生成更新后的DDL"""
        pass
    
    def preview_type_conversion(self):
        """预览类型转换"""
        pass
    
    def apply_type_conversion(self):
        """应用类型转换"""
        pass
    
    def generate_sql(self):
        """生成SQL"""
        if not self.current_tables:
            messagebox.showwarning("警告", "没有数据可生成SQL")
            return
        
        try:
            sql_type = self.sql_type_var.get()
            
            if sql_type == "drop":
                statements = self.sql_generator.generate_drop_table_statements(
                    self.current_tables,
                    include_if_exists=self.sql_include_if_exists_var.get(),
                    add_comments=self.sql_include_comments_var.get(),
                    group_by_schema=self.sql_group_by_schema_var.get()
                )
                
                if self.sql_group_by_schema_var.get():
                    sql_content = ""
                    for schema, stmts in statements.items():
                        sql_content += f"-- Schema: {schema}\n"
                        sql_content += "\n".join(stmts) + "\n\n"
                else:
                    sql_content = "\n".join(statements.get('all', []))
                
            elif sql_type == "create":
                statements = self.sql_generator.generate_create_table_from_metadata(
                    self.current_tables, 'mysql')
                
                sql_content = ""
                for table_key, stmts in statements.items():
                    sql_content += "\n".join(stmts) + "\n\n"
            
            else:
                sql_content = "-- INSERT...SELECT 语句需要配置表映射关系"
            
            self.sql_output_text.delete(1.0, tk.END)
            self.sql_output_text.insert(1.0, sql_content)
            
            self.set_status("SQL生成完成")
            
        except Exception as e:
            messagebox.showerror("错误", f"生成SQL时出错: {str(e)}")
    
    def save_sql_to_file(self):
        """保存SQL到文件"""
        content = self.sql_output_text.get(1.0, tk.END).strip()
        if not content:
            messagebox.showwarning("警告", "没有SQL内容可保存")
            return
        
        file_path = filedialog.asksaveasfilename(
            title="保存SQL文件",
            defaultextension=".sql",
            filetypes=[("SQL文件", "*.sql"), ("文本文件", "*.txt")]
        )
        
        if file_path:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("成功", f"SQL文件已保存到:\n{file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"保存文件时出错: {str(e)}")
    
    def clear_sql_output(self):
        """清空SQL输出"""
        self.sql_output_text.delete(1.0, tk.END)
    
    def save_settings(self):
        """保存设置"""
        settings = {
            'output_directory': self.output_dir_var.get(),
            'auto_save': self.auto_save_var.get(),
            'show_progress': self.show_progress_var.get(),
            'file_history': self.file_history
        }
        
        try:
            os.makedirs('config', exist_ok=True)
            with open('config/settings.json', 'w', encoding='utf-8') as f:
                json.dump(settings, f, ensure_ascii=False, indent=2)
            
            self.output_directory = self.output_dir_var.get()
            messagebox.showinfo("成功", "设置已保存")
            
        except Exception as e:
            messagebox.showerror("错误", f"保存设置时出错: {str(e)}")
    
    def load_settings(self):
        """加载设置"""
        try:
            if os.path.exists('config/settings.json'):
                with open('config/settings.json', 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                
                self.output_directory = settings.get('output_directory', self.output_directory)
                self.output_dir_var.set(self.output_directory)
                
                self.auto_save_var.set(settings.get('auto_save', True))
                self.show_progress_var.set(settings.get('show_progress', True))
                self.file_history = settings.get('file_history', [])
                
        except Exception as e:
            print(f"加载设置时出错: {e}")
    
    def run(self):
        """运行应用程序"""
        # 设置窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # 启动主循环
        self.root.mainloop()
    
    def on_closing(self):
        """应用程序关闭事件"""
        # 保存设置
        try:
            self.save_settings()
        except:
            pass
        
        # 关闭应用程序
        self.root.destroy()


def main():
    """主函数"""
    app = MetadataWorkshopGUI()
    app.run()


if __name__ == "__main__":
    main()