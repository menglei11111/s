import os 
import fitz  # PyMuPDF库 
import pandas as pd 
from collections import defaultdict 
import re 
import traceback 
import threading 
import time 

# 定义关键词分类字典 
keyword_categories = { 
"人工智能": ["人工智能", "图像理解", "投资决策系统", "智能数据分析", "智能机器人", 
"机器学习", "深度学习", "语义搜索", "语言识别", "身份验证", "自动驾驶", 
"自然语言处理", "神经网络", "卷积神经"], 
"大数据": ["大数据", "数据挖掘", "文本挖掘", "数据可视化", "异构数据", "增强现实", 
"混合现实", "虚拟现实", "图像识别", "机器视觉", "雷达点云"], 
"云计算": ["云计算", "流计算", "图计算", "内存计算", "安全计算", "类脑计算认知计算", 
"融合架构", "EB 级存储", "物联网", "信息物理系统", "机器通信"], 
"区块链": ["区块链", "分布式记账", "数字货币", "差分隐私技术", "智能金融合约", "加密货币"], 
"数字技术运用": ["移动互联网", "人工互联网", "无人工厂", "互联网医疗", "电子商务", "移动支付", 
"第三方支付", "NFC 支付", "智能能源", "B2B", "B2C", "C2B", "C2C", "O2O", 
"智能穿戴", "智慧农业", "智能交通", "智慧医疗", "智慧客服", "智能家居", 
"智能文旅", "智能环保", "智能电网", "智慧营销", "数字销售", "无人零售", 
"互联网金融", "数字金融", "Fintech", "金融科技", "量化金融", "开放银行"] 
}

# 带超时机制的文本提取函数 
class PDFTimeoutError(Exception): 
    pass

def _extract_text_worker(pdf_path, result_container): 
    """在单独线程中执行文本提取的工作函数"""
    try: 
        # 禁止错误输出，避免控制台被大量警告信息淹没 
        fitz.TOOLS.mupdf_display_errors(False) 
        
        text = "" 
        max_pages = 500  # 进一步减少最大页数限制 
        with fitz.open(pdf_path) as doc: 
            # 限制处理页数，防止过大文件导致程序卡住 
            page_count = min(len(doc), max_pages) 
            # 每处理10页检查一次时间（减少循环次数） 
            for i in range(0, page_count, 10): 
                # 处理10页或剩余的页面 
                end_page = min(i + 10, page_count) 
                for j in range(i, end_page): 
                    try: 
                        page = doc[j] 
                        page_text = page.get_text() 
                        if page_text: 
                            text += page_text + "\n" 
                            # 限制文本大小 
                            if len(text) > 500000:  # 减少内存使用限制到500KB 
                                break 
                    except Exception: 
                        continue 
                
                # 如果文本已经达到限制，提前退出 
                if len(text) > 500000: 
                    break 
        
        # 限制最终文本大小 
        if len(text) > 500000: 
            text = text[:500000] 
            
        result_container["text"] = text 
    except Exception as e: 
        result_container["error"] = str(e)

# 从PDF中提取文本（带超时机制） 
def extract_text_from_pdf(pdf_path, timeout=30):  # 30秒超时 
    """从PDF文件中提取文本，超时自动跳过"""
    result_container = {"text": "", "error": None} 
    
    try: 
        # 创建线程来执行提取操作 
        thread = threading.Thread(target=_extract_text_worker, 
                                 args=(pdf_path, result_container)) 
        thread.daemon = True 
        thread.start() 
        
        # 等待线程完成，但设置超时 
        thread.join(timeout)
        
        # 检查线程是否仍在运行（超时）
        if thread.is_alive():
            print(f"警告：文件 {pdf_path} 处理超时，已跳过")
            return ""
        
        # 检查是否有错误
        if "error" in result_container and result_container["error"]:
            print(f"处理PDF文件时出错 {pdf_path}: {result_container['error']}")
            return ""
        
        return result_container.get("text", "")
        
    except Exception as e:
        print(f"严重错误：处理PDF {pdf_path} 时发生异常: {str(e)}")
        return ""

# 统计关键词出现次数 
def count_keywords(text, keywords): 
    count = 0 
    text_lower = text.lower() 
    for keyword in keywords: 
        count += text_lower.count(keyword.lower()) 
    return count

# 处理单个年报文件（带异常处理） 
def process_single_report(pdf_path, filename, i, total_files): 
    # 从文件名中提取股票代码、年份和公司名称 
    parts = filename.split('_') 
    if len(parts) >= 3: 
        stock_code = parts[0]  # 提取股票代码 
        year = parts[1]       # 提取年份 
        company_name = parts[2]  # 提取公司名称 
    else: 
        # 如果格式不符合预期，使用默认值 
        stock_code = "未知" 
        year = "未知" 
        company_name = os.path.splitext(filename)[0] 

    # 初始化结果字典 
    result = { 
        "股票代码": stock_code, 
        "企业名称": company_name, 
        "年份": year, 
        "人工智能词频数": 0, 
        "大数据词频数": 0, 
        "云计算词频数": 0, 
        "区块链词频数": 0, 
        "数字技术运用词频数": 0 
    } 

    # 跳过已知可能有问题的文件 
    problematic_files = [ 
        "002079_2010_苏州固锝_2010年年度报告_2011-03-21.pdf" 
    ] 

    if filename in problematic_files: 
        print(f"跳过已知问题文件: {filename}") 
        return result 

    try: 
        # 快速检查文件大小，跳过过大的文件 
        file_size = os.path.getsize(pdf_path) 
        if file_size > 50 * 1024 * 1024:  # 50MB以上的文件跳过 
            print(f"跳过过大文件 ({file_size/1024/1024:.1f}MB): {filename}") 
            return result 

        # 处理PDF文件（带超时） 
        text = extract_text_from_pdf(pdf_path, timeout=20)  # 20秒超时 

        # 如果没有提取到文本，记录并返回空结果 
        if not text or len(text) < 100:  # 少于100个字符认为提取失败 
            print(f"警告：未能从文件中提取有效文本: {filename}") 
            return result 

        # 简化关键词统计，提高处理速度 
        # 预先将关键词转为小写以加快匹配 
        text_lower = text.lower() 

        # 统计各分类关键词 
        category_counts = {} 
        for category, keywords in keyword_categories.items(): 
            try: 
                count = 0 
                for keyword in keywords: 
                    count += text_lower.count(keyword.lower()) 
                    # 优化：限制单个关键词的最大匹配次数，防止异常情况 
                    if count > 1000:  # 超过1000次认为是异常 
                        break 
                category_counts[category] = count 
            except Exception as e: 
                category_counts[category] = 0 
                print(f"关键词统计出错: {category} - {str(e)}") 

        # 更新结果 
        result.update({ 
            "人工智能词频数": category_counts["人工智能"], 
            "大数据词频数": category_counts["大数据"], 
            "云计算词频数": category_counts["云计算"], 
            "区块链词频数": category_counts["区块链"], 
            "数字技术运用词频数": category_counts["数字技术运用"] 
        }) 

        return result 

    except Exception as e: 
        print(f"处理文件 {filename} 时出错: {str(e)}") 
        # 返回空结果 
        return result 

# 处理所有年报文件 
def process_annual_reports(folder_path): 
    results = [] 
    
    # 获取所有PDF文件列表 
    pdf_files = [f for f in os.listdir(folder_path) if f.lower().endswith(".pdf")] 
    total_files = len(pdf_files) 
    print(f"发现 {total_files} 份PDF年报文件") 
    
    # 添加跳过机制，支持从特定文件开始处理 
    start_index = 0  # 从第1个文件开始处理2005年数据 
    pdf_files = pdf_files[start_index:] 
    adjusted_total = total_files - start_index 
    print(f"调整后：从第 {start_index+1} 个文件开始处理，共 {adjusted_total} 个文件") 
    
    for i, filename in enumerate(pdf_files, 1): 
        # 计算实际文件索引 
        actual_index = start_index + i 
        try: 
            # 显示进度信息 
            print(f"处理文件 {actual_index}/{total_files}: {filename}") 
            
            # 处理单个文件 
            pdf_path = os.path.join(folder_path, filename) 
            result = process_single_report(pdf_path, filename, actual_index, total_files) 
            
            # 添加到结果列表 
            results.append(result) 
            
            # 定期保存进度，防止程序中断导致数据丢失 
            if i % 20 == 0:  # 更频繁地显示进度 
                print(f"已处理 {actual_index} 个文件，正在保存中间结果...") 
                # 保存中间结果
                df_temp = pd.DataFrame(results)
                temp_output = "2005年年报技术关键词统计_temp.xlsx"
                df_temp.to_excel(temp_output, index=False)
                print(f"中间结果已保存至: {temp_output}")
                
        except Exception as e: 
            # 捕获所有可能的异常，确保程序不会中断 
            print(f"文件 {actual_index}/{total_files}: {filename} 处理异常: {str(e)}") 
            # 继续处理下一个文件 
            continue 
    
    return results 

if __name__ == "__main__": 
    # 获取当前脚本所在目录 
    current_dir = os.path.dirname(os.path.abspath(__file__)) 
    
    # 设置年报文件夹路径为当前目录下的"2005_1368份"文件夹 
    report_folder = os.path.join(current_dir, "2005_1368份") 
    
    # 检查文件夹是否存在，如果不存在则尝试解压
    if not os.path.exists(report_folder): 
        print(f"找不到文件夹 {report_folder}，尝试解压ZIP文件...")
        zip_path = os.path.join(current_dir, "2005_1368份.zip")
        if os.path.exists(zip_path):
            try:
                import zipfile
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(current_dir)
                print(f"解压完成: {zip_path}")
            except Exception as e:
                print(f"解压失败: {str(e)}")
                exit(1)
        else:
            print(f"错误：找不到ZIP文件 {zip_path}")
            exit(1)
    
    # 处理年报并生成统计结果 
    print("开始处理年报文件...") 
    stats_results = process_annual_reports(report_folder) 
    
    # 创建DataFrame并保存为Excel 
    df = pd.DataFrame(stats_results) 
    output_file = "2005年年报技术关键词统计.xlsx" 
    df.to_excel(output_file, index=False) 
    
    print(f"处理完成！共分析 {len(stats_results)} 份年报") 
    print(f"统计结果已保存至: {os.path.abspath(output_file)}")
    input("按回车键退出...")