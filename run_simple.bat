@echo off

REM 显示系统信息
echo 系统信息诊断...
echo 当前目录: %cd%
echo.

REM 检查Python版本
where python >nul 2>nul
if %errorlevel% neq 0 (
    echo 错误：未找到Python
    pause
    exit /b 1
)

echo 找到Python，正在检查版本...
python --version
echo.

REM 检查文件是否存在
echo 检查文件是否存在...
if exist "simple_extract.py" (
    echo 找到simple_extract.py文件
) else (
    echo 错误：未找到simple_extract.py文件
    pause
    exit /b 1
)

echo.
echo 开始运行简化版程序...
REM 直接运行Python程序
python "d:\数字经济概论\simple_extract.py"

echo.
echo 程序已退出，退出代码: %errorlevel%
pause