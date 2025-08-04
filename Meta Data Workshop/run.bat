@echo off
chcp 65001
echo 正在启动 Meta Data Workshop...
echo.

:: 检查Python是否安装
python --version >nul 2>&1
if errorlevel 1 (
    echo 错误: 未找到Python环境
    echo 请确保已安装Python 3.7或更高版本
    pause
    exit /b 1
)

:: 检查必要的依赖包
echo 检查依赖包...
python -c "import pandas, openpyxl, tkinter" >nul 2>&1
if errorlevel 1 (
    echo 正在安装必要的依赖包...
    pip install pandas openpyxl
    if errorlevel 1 (
        echo 依赖包安装失败，请手动执行: pip install pandas openpyxl
        pause
        exit /b 1
    )
)

:: 运行程序
echo 启动应用程序...
python src/main.py

if errorlevel 1 (
    echo 程序运行时出现错误
    pause
)