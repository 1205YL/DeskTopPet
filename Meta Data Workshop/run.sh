#!/bin/bash

echo "正在启动 Meta Data Workshop..."
echo ""

# 检查Python是否安装
if ! command -v python3 &> /dev/null; then
    if ! command -v python &> /dev/null; then
        echo "错误: 未找到Python环境"
        echo "请确保已安装Python 3.7或更高版本"
        exit 1
    else
        PYTHON_CMD="python"
    fi
else
    PYTHON_CMD="python3"
fi

echo "使用Python命令: $PYTHON_CMD"

# 检查Python版本
PYTHON_VERSION=$($PYTHON_CMD --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
echo "Python版本: $PYTHON_VERSION"

# 检查必要的依赖包
echo "检查依赖包..."
$PYTHON_CMD -c "import pandas, openpyxl, tkinter" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "正在安装必要的依赖包..."
    $PYTHON_CMD -m pip install pandas openpyxl
    if [ $? -ne 0 ]; then
        echo "依赖包安装失败，请手动执行: $PYTHON_CMD -m pip install pandas openpyxl"
        exit 1
    fi
fi

# 运行程序
echo "启动应用程序..."
$PYTHON_CMD src/main.py

if [ $? -ne 0 ]; then
    echo "程序运行时出现错误"
    read -p "按回车键退出..."
fi