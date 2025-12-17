import os
import zipfile

# 简化版关键词分类字典
keyword_categories = {
"人工智能": ["人工智能", "机器学习", "深度学习", "神经网络"],
"大数据": ["大数据", "数据挖掘"],
"云计算": ["云计算", "物联网"],
"区块链": ["区块链"],
"数字技术运用": ["移动支付", "电子商务", "互联网金融"]
}

# 解压ZIP文件函数
def extract_zip(zip_path, extract_to):
    print(f"正在解压文件: {zip_path}")
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_to)
        print(f"解压完成！文件已解压到: {extract_to}")
        return True
    except Exception as e:
        print(f"解压失败: {str(e)}")
        return False

# 简单的文本文件处理函数
def process_txt_files(folder_path, zip_path):
    results = []
    try:
        # 检查当前目录是否有.txt文件，如果没有则尝试解压
        txt_files = [f for f in os.listdir('.') if f.lower().endswith('.txt')]
        if not txt_files and os.path.exists(zip_path):
            print(f"当前目录下没有找到.txt文件，尝试解压 {zip_path}...")
            if extract_zip(zip_path, '.'):
                print("解压完成，重新查找.txt文件...")
                txt_files = [f for f in os.listdir('.') if f.lower().endswith('.txt')]
            else:
                print("解压失败，无法继续处理")
                return results
        
        print(f"发现 {len(txt_files)} 个TXT文件")
        
        # 处理TXT文件信息
        results = []
        for i, filename in enumerate(txt_files, 1):
            try:
                # 从文件名提取信息
                parts = filename.split('_')
                stock_code = parts[0] if len(parts) > 0 else "未知"
                year = parts[1] if len(parts) > 1 else "未知"
                company_name = parts[2].split('.')[0] if len(parts) > 2 else os.path.splitext(filename)[0]
                
                # 创建结果记录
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
                
                # 实际执行关键词提取
                try:
                    with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    # 统计各关键词类别出现次数
                    for category, keywords in keyword_categories.items():
                        count = 0
                        for keyword in keywords:
                            count += content.count(keyword)
                        result[f"{category}词频数"] = count
                except Exception as e:
                    print(f"读取文件 {filename} 内容时出错: {str(e)}")
                    # 即使读取失败，也保留基本信息
                
                results.append(result)
                
                # 显示进度
                if i % 50 == 0:
                    print(f"已处理 {i}/{len(txt_files)} 个文件...")
            except Exception as e:
                print(f"处理文件 {filename} 时出错: {str(e)}")
                continue
        
        # 保存结果到CSV
        if results:
            csv_content = "股票代码,企业名称,年份,人工智能词频数,大数据词频数,云计算词频数,区块链词频数,数字技术运用词频数\n"
            for r in results:
                csv_content += f"{r['股票代码']},{r['企业名称']},{r['年份']},{r['人工智能词频数']},{r['大数据词频数']},{r['云计算词频数']},{r['区块链词频数']},{r['数字技术运用词频数']}\n"
            
            output_file = "2005年年报技术关键词统计_simple.csv"
            with open(output_file, "w", encoding="utf-8") as f:
                f.write(csv_content)
            print(f"简化版结果已保存到: {output_file}")
            print(f"共处理了 {len(results)} 个文件")
        
    except Exception as e:
        print(f"处理过程中出错: {str(e)}")
    
    return results

if __name__ == "__main__":
    # 获取当前目录
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 设置年报文件夹路径和ZIP文件路径
    report_folder = os.path.join(current_dir, "2005_1368份")
    zip_path = os.path.join(current_dir, "2005_1368份.zip")
    
    print("开始运行简化版年报关键词提取程序...")
    print(f"当前工作目录: {current_dir}")
    
    # 运行处理函数（不再需要指定report_folder，因为我们直接处理根目录）
    process_txt_files(None, zip_path)
    
    print("\n程序运行完成")
    input("按回车键退出...")
