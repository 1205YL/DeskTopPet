#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Meta Data Workshop 主程序入口
"""

import sys
import os
import logging
from pathlib import Path

# 设置项目根目录路径
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / 'src'))

def setup_logging():
    """设置日志配置"""
    log_dir = PROJECT_ROOT / 'logs'
    log_dir.mkdir(exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_dir / 'app.log', encoding='utf-8'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def check_dependencies():
    """检查依赖包"""
    required_packages = [
        'pandas', 'openpyxl', 'tkinter'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            if package == 'tkinter':
                import tkinter
            elif package == 'pandas':
                import pandas
            elif package == 'openpyxl':
                import openpyxl
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"缺少依赖包: {', '.join(missing_packages)}")
        print("请运行以下命令安装依赖:")
        print(f"pip install {' '.join(missing_packages)}")
        return False
    
    return True

def main():
    """主函数"""
    # 设置日志
    setup_logging()
    logger = logging.getLogger(__name__)
    
    try:
        logger.info("启动 Meta Data Workshop")
        
        # 检查依赖
        if not check_dependencies():
            logger.error("依赖检查失败")
            input("按回车键退出...")
            sys.exit(1)
        
        # 导入GUI模块
        from gui.main_window import MetadataWorkshopGUI
        
        # 创建应用程序
        app = MetadataWorkshopGUI()
        
        logger.info("应用程序界面已创建")
        
        # 运行应用程序
        app.run()
        
        logger.info("应用程序正常退出")
        
    except ImportError as e:
        error_msg = f"模块导入错误: {e}"
        logger.error(error_msg)
        print(error_msg)
        print("请确保所有必需的文件都存在")
        input("按回车键退出...")
        sys.exit(1)
        
    except Exception as e:
        error_msg = f"应用程序运行时出错: {e}"
        logger.error(error_msg, exc_info=True)
        print(error_msg)
        print("详细错误信息已记录到日志文件")
        input("按回车键退出...")
        sys.exit(1)

if __name__ == "__main__":
    main()