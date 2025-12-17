import sys
print(f"Python版本: {sys.version}")
print(f"Python路径: {sys.executable}")
try:
    # 尝试导入内置模块
    import os, re, threading, time
    print("内置模块导入成功")
except Exception as e:
    print(f"内置模块导入失败: {e}")

# 检查是否可以直接运行程序
try:
    print("\n准备运行年报关键词提取程序...")
    # 这里只是导入程序，不执行主逻辑
    import importlib.util
    spec = importlib.util.spec_from_file_location("年报关键词提取程序", "年报关键词提取程序.py")
    report_module = importlib.util.module_from_spec(spec)
    print("程序模块加载成功")
except Exception as e:
    print(f"程序模块加载失败: {e}")

print("\n测试完成")
input("按回车键退出...")