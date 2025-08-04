#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Meta Data Workshop 打包脚本
用于将Python程序打包为可执行文件
"""

import os
import sys
import shutil
import subprocess
from pathlib import Path

# 项目配置
PROJECT_NAME = "MetaDataWorkshop"
PROJECT_VERSION = "1.0.0"
MAIN_SCRIPT = "src/main.py"
ICON_FILE = "assets/icon.ico"  # 如果有图标文件

def check_pyinstaller():
    """检查PyInstaller是否已安装"""
    try:
        import PyInstaller
        print(f"PyInstaller 版本: {PyInstaller.__version__}")
        return True
    except ImportError:
        print("PyInstaller 未安装，正在尝试安装...")
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
            return True
        except subprocess.CalledProcessError:
            print("安装 PyInstaller 失败，请手动安装: pip install pyinstaller")
            return False

def create_spec_file():
    """创建PyInstaller配置文件"""
    spec_content = f'''# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{MAIN_SCRIPT}'],
    pathex=[],
    binaries=[],
    datas=[
        ('data/templates', 'data/templates'),
        ('data/rules', 'data/rules'),
    ],
    hiddenimports=[
        'pandas', 'openpyxl', 'tkinter', 'tkinter.ttk',
        'tkinter.filedialog', 'tkinter.messagebox',
        'PIL', 'PIL.Image', 'PIL.ImageTk'
    ],
    hookspath=[],
    hooksconfig={{}},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='{PROJECT_NAME}',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    version='version_info.txt',
    icon='{ICON_FILE if os.path.exists(ICON_FILE) else None}',
)
'''
    
    with open(f"{PROJECT_NAME}.spec", "w", encoding="utf-8") as f:
        f.write(spec_content)
    
    print(f"已创建配置文件: {PROJECT_NAME}.spec")

def create_version_info():
    """创建版本信息文件"""
    version_info = f'''# UTF-8
#
# For more details about fixed file info 'ffi' see:
# http://msdn.microsoft.com/en-us/library/ms646997.aspx
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers=(1,0,0,0),
    prodvers=(1,0,0,0),
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
    ),
  kids=[
    StringFileInfo(
      [
      StringTable(
        u'040904B0',
        [StringStruct(u'CompanyName', u''),
        StringStruct(u'FileDescription', u'Meta Data Workshop - 数据库元数据处理工具'),
        StringStruct(u'FileVersion', u'{PROJECT_VERSION}'),
        StringStruct(u'InternalName', u'{PROJECT_NAME}'),
        StringStruct(u'LegalCopyright', u'Copyright © 2024'),
        StringStruct(u'OriginalFilename', u'{PROJECT_NAME}.exe'),
        StringStruct(u'ProductName', u'Meta Data Workshop'),
        StringStruct(u'ProductVersion', u'{PROJECT_VERSION}')])
      ]), 
    VarFileInfo([VarStruct(u'Translation', [1033, 1200])])
  ]
)
'''
    
    with open("version_info.txt", "w", encoding="utf-8") as f:
        f.write(version_info)
    
    print("已创建版本信息文件: version_info.txt")

def build_executable():
    """构建可执行文件"""
    print("开始构建可执行文件...")
    
    # 清理之前的构建文件
    if os.path.exists("build"):
        shutil.rmtree("build")
        print("已清理 build 目录")
    
    if os.path.exists("dist"):
        shutil.rmtree("dist")
        print("已清理 dist 目录")
    
    # 运行 PyInstaller
    cmd = [
        sys.executable, "-m", "PyInstaller",
        f"{PROJECT_NAME}.spec",
        "--clean",
        "--noconfirm"
    ]
    
    try:
        print("正在运行 PyInstaller...")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print("构建成功!")
        print(result.stdout)
        
        # 检查输出文件
        exe_path = Path("dist") / f"{PROJECT_NAME}.exe"
        if exe_path.exists():
            print(f"可执行文件已生成: {exe_path.absolute()}")
            print(f"文件大小: {exe_path.stat().st_size / (1024*1024):.1f} MB")
        else:
            print("错误: 可执行文件未生成")
            return False
            
    except subprocess.CalledProcessError as e:
        print(f"构建失败: {e}")
        print(f"错误输出: {e.stderr}")
        return False
    
    return True

def create_installer():
    """创建安装包（可选）"""
    try:
        import inno_setup
        print("检测到 Inno Setup，可以创建安装包")
        # 这里可以添加创建安装包的代码
    except ImportError:
        print("未安装 Inno Setup，跳过安装包创建")

def copy_resources():
    """复制必要的资源文件"""
    dist_dir = Path("dist")
    
    # 创建必要的目录
    (dist_dir / "data" / "templates").mkdir(parents=True, exist_ok=True)
    (dist_dir / "data" / "rules").mkdir(parents=True, exist_ok=True)
    (dist_dir / "output").mkdir(parents=True, exist_ok=True)
    (dist_dir / "config").mkdir(parents=True, exist_ok=True)
    
    # 复制README文件
    if os.path.exists("README.md"):
        shutil.copy2("README.md", dist_dir / "使用说明.txt")
    
    print("已复制资源文件")

def cleanup():
    """清理临时文件"""
    temp_files = [
        f"{PROJECT_NAME}.spec",
        "version_info.txt",
        "build"
    ]
    
    for temp_file in temp_files:
        if os.path.exists(temp_file):
            if os.path.isdir(temp_file):
                shutil.rmtree(temp_file)
            else:
                os.remove(temp_file)
    
    print("已清理临时文件")

def main():
    """主函数"""
    print(f"开始构建 {PROJECT_NAME} v{PROJECT_VERSION}")
    print("=" * 50)
    
    # 检查 PyInstaller
    if not check_pyinstaller():
        return False
    
    # 检查主程序文件
    if not os.path.exists(MAIN_SCRIPT):
        print(f"错误: 主程序文件不存在: {MAIN_SCRIPT}")
        return False
    
    try:
        # 创建配置文件
        create_spec_file()
        create_version_info()
        
        # 构建可执行文件
        if not build_executable():
            return False
        
        # 复制资源文件
        copy_resources()
        
        # 可选：创建安装包
        create_installer()
        
        print("=" * 50)
        print("构建完成!")
        print(f"可执行文件位置: dist/{PROJECT_NAME}.exe")
        print("您现在可以分发 dist 目录中的文件")
        
        return True
        
    except Exception as e:
        print(f"构建过程中出现错误: {e}")
        return False
    
    finally:
        # 清理临时文件
        cleanup()

if __name__ == "__main__":
    success = main()
    input("按回车键退出...")
    sys.exit(0 if success else 1)