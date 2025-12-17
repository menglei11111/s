@echo off

REM 年报关键词提取程序启动脚本
REM 此脚本会检查Python环境，安装必要的依赖，并运行程序

setlocal EnableDelayedExpansion

REM 检查Python是否安装
python --version >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误：未找到Python环境，请先安装Python 3.6或更高版本
    echo 安装完成后请重新运行此脚本
    pause
    exit /b 1
)

echo 正在检查并安装必要的Python依赖库...

REM 安装所需的Python包
pip install pymupdf pandas openpyxl
if %errorlevel% neq 0 (
    echo 警告：使用pip安装依赖失败，尝试使用pip3...
    pip3 install pymupdf pandas openpyxl
    if %errorlevel% neq 0 (
        echo 错误：无法安装必要的依赖库
        echo 请手动运行以下命令安装依赖：
        echo pip install pymupdf pandas openpyxl
        pause
        exit /b 1
    )
)

echo 依赖库安装完成，正在启动年报关键词提取程序...

REM 运行Python程序
python "年报关键词提取程序.py"

REM 检查程序运行状态
if %errorlevel% neq 0 (
    echo 程序运行出错，请检查错误信息
    pause
    exit /b 1
)

echo 程序已成功完成运行
pause