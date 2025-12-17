import csv
import tkinter as tk
from tkinter import ttk, messagebox
import os
import sys

# 添加调试输出函数
def debug_print(message):
    print(f"[DEBUG] {message}", file=sys.stderr)

class IndexQueryApp:
    def __init__(self, root):
        debug_print("初始化应用程序")
        self.root = root
        self.root.title("1999-2023年企业数字化转型指数查询系统")
        self.root.geometry("1000x700")
        
        # 数据存储
        self.data = []
        self.keyword_stats = []
        self.companies = []
        self.years = []
        
        # 加载数据
        self.load_data()
        
        # 创建主界面
        self.create_main_frame()
        
    def load_data(self):
        """加载CSV数据"""
        debug_print("开始加载数据")
        # 获取当前目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        debug_print(f"当前目录: {current_dir}")
        
        # 加载数字化转型指数结果表
        index_file = os.path.join(current_dir, "1999-2023年数字化转型指数结果表.csv")
        debug_print(f"数字化转型指数文件路径: {index_file}")
        
        if not os.path.exists(index_file):
            debug_print(f"文件不存在: {index_file}")
            messagebox.showerror("错误", f"找不到数据文件: {index_file}")
            return
        
        try:
            # 使用utf-8-sig编码处理BOM
            with open(index_file, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                # 打印字段名进行调试
                debug_print(f"CSV字段名: {reader.fieldnames}")
                self.data = list(reader)
            
            debug_print(f"数字化转型指数数据加载完成，共 {len(self.data)} 条记录")
            
            if self.data:
                # 打印第一条记录的键进行调试
                debug_print(f"第一条记录的键: {list(self.data[0].keys())}")
            
            # 提取企业列表和年份列表
            self.companies = sorted(list(set(row['企业名称'] for row in self.data)))
            self.years = sorted(list(set(int(row['年份']) for row in self.data)))
            
            debug_print(f"企业数量: {len(self.companies)}")
            debug_print(f"年份范围: {min(self.years)} - {max(self.years)}")
            
            # 转换数值字段为float
            for row in self.data:
                row['年份'] = int(row['年份'])
                row['数字化转型指数(0-100分)'] = float(row['数字化转型指数(0-100分)'])
                row['人工智能词频数'] = int(row['人工智能词频数'])
                row['大数据词频数'] = int(row['大数据词频数'])
                row['云计算词频数'] = int(row['云计算词频数'])
                row['区块链词频数'] = int(row['区块链词频数'])
                row['数字技术运用词频数'] = int(row['数字技术运用词频数'])
                row['总词频数'] = int(row['总词频数'])
            
            messagebox.showinfo("成功", f"数字化转型指数数据加载完成，共 {len(self.data)} 条记录")
            
        except Exception as e:
            debug_print(f"数字化转型指数数据加载失败: {str(e)}")
            messagebox.showerror("错误", f"数字化转型指数数据加载失败: {str(e)}")
            import traceback
            traceback.print_exc(file=sys.stderr)
            return
        
        # 加载年报技术关键词统计
        keyword_file = os.path.join(current_dir, "1999-2023年年报技术关键词统计.csv")
        debug_print(f"年报技术关键词统计文件路径: {keyword_file}")
        
        if os.path.exists(keyword_file):
            try:
                with open(keyword_file, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    # 打印字段名进行调试
                    debug_print(f"关键词CSV字段名: {reader.fieldnames}")
                    self.keyword_stats = list(reader)
                
                debug_print(f"年报技术关键词统计数据加载完成，共 {len(self.keyword_stats)} 条记录")
                messagebox.showinfo("成功", f"年报技术关键词统计数据加载完成，共 {len(self.keyword_stats)} 条记录")
                
            except Exception as e:
                debug_print(f"年报技术关键词统计数据加载失败: {str(e)}")
                messagebox.showerror("错误", f"年报技术关键词统计数据加载失败: {str(e)}")
                import traceback
                traceback.print_exc(file=sys.stderr)
        else:
            debug_print(f"未找到年报技术关键词统计文件: {keyword_file}")
            messagebox.showinfo("提示", f"未找到年报技术关键词统计文件: {keyword_file}")
    
    def create_main_frame(self):
        """创建主界面"""
        # 创建查询面板
        query_frame = ttk.LabelFrame(self.root, text="查询条件", padding="10")
        query_frame.pack(fill="x", padx=10, pady=5)
        
        # 企业选择
        ttk.Label(query_frame, text="企业名称: ").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        self.company_var = tk.StringVar()
        company_combo = ttk.Combobox(query_frame, textvariable=self.company_var, values=self.companies, width=30)
        company_combo.grid(row=0, column=1, padx=5, pady=5)
        
        # 年份范围
        ttk.Label(query_frame, text="年份范围: ").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        
        self.start_year_var = tk.IntVar(value=min(self.years) if self.years else 1999)
        self.end_year_var = tk.IntVar(value=max(self.years) if self.years else 2023)
        
        start_year_spin = ttk.Spinbox(query_frame, from_=min(self.years) if self.years else 1999,
                                     to=max(self.years) if self.years else 2023,
                                     textvariable=self.start_year_var, width=10)
        start_year_spin.grid(row=1, column=1, sticky="w", padx=5, pady=5)
        
        ttk.Label(query_frame, text=" 至 ").grid(row=1, column=2, padx=5, pady=5)
        
        end_year_spin = ttk.Spinbox(query_frame, from_=min(self.years) if self.years else 1999,
                                   to=max(self.years) if self.years else 2023,
                                   textvariable=self.end_year_var, width=10)
        end_year_spin.grid(row=1, column=3, sticky="w", padx=5, pady=5)
        
        # 查询按钮
        query_btn = ttk.Button(query_frame, text="查询", command=self.query_data)
        query_btn.grid(row=0, column=4, rowspan=2, padx=10, pady=5, sticky="ns")
        
        # 创建结果面板
        result_frame = ttk.LabelFrame(self.root, text="查询结果", padding="10")
        result_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # 创建选项卡
        self.notebook = ttk.Notebook(result_frame)
        self.notebook.pack(fill="both", expand=True)
        
        # 创建结果选项卡
        self.create_result_tabs()
    
    def create_result_tabs(self):
        """创建结果选项卡"""
        # 指数趋势
        self.trend_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.trend_tab, text="指数趋势")
        
        # 创建Canvas用于绘制趋势图
        self.canvas = tk.Canvas(self.trend_tab, bg="white")
        self.canvas.pack(fill="both", expand=True)
        
        # 关键词分析
        self.keyword_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.keyword_tab, text="关键词分析")
        
        # 创建关键词Canvas
        self.keyword_canvas = tk.Canvas(self.keyword_tab, bg="white")
        self.keyword_canvas.pack(fill="both", expand=True)
        
        # 详细数据
        self.detail_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.detail_tab, text="详细数据")
        
        # 创建滚动条
        y_scroll = ttk.Scrollbar(self.detail_tab, orient="vertical")
        y_scroll.pack(side="right", fill="y")
        
        x_scroll = ttk.Scrollbar(self.detail_tab, orient="horizontal")
        x_scroll.pack(side="bottom", fill="x")
        
        # 创建表格
        self.tree = ttk.Treeview(self.detail_tab, yscrollcommand=y_scroll.set, xscrollcommand=x_scroll.set)
        
        # 设置列
        columns = ['股票代码', '企业名称', '年份', '数字化转型指数(0-100分)', '人工智能词频数', 
                  '大数据词频数', '云计算词频数', '区块链词频数', '数字技术运用词频数', '总词频数']
        
        self.tree['columns'] = columns
        self.tree.column('#0', width=0, stretch=tk.NO)
        
        for col in columns:
            self.tree.column(col, width=120, anchor=tk.CENTER)
            self.tree.heading(col, text=col, anchor=tk.CENTER)
        
        self.tree.pack(fill="both", expand=True)
        
        y_scroll.config(command=self.tree.yview)
        x_scroll.config(command=self.tree.xview)
        
        # 统计信息
        self.stats_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.stats_tab, text="统计信息")
        
        # 创建统计文本框
        self.stats_text = tk.Text(self.stats_tab, wrap=tk.WORD, font=("SimSun", 10))
        self.stats_text.pack(fill="both", expand=True, padx=5, pady=5)
    
    def query_data(self):
        """查询数据"""
        # 获取查询条件
        company = self.company_var.get()
        start_year = self.start_year_var.get()
        end_year = self.end_year_var.get()
        
        if start_year > end_year:
            messagebox.showwarning("警告", "开始年份不能大于结束年份")
            return
        
        # 过滤数据
        filtered_data = []
        for row in self.data:
            if (not company or row['企业名称'] == company) and \
               start_year <= row['年份'] <= end_year:
                filtered_data.append(row)
        
        if not filtered_data:
            messagebox.showinfo("提示", "没有找到符合条件的数据")
            return
        
        # 更新各选项卡
        self.update_trend_tab(filtered_data)
        self.update_keyword_tab(filtered_data)
        self.update_detail_tab(filtered_data)
        self.update_stats_tab(filtered_data)
        
        messagebox.showinfo("查询完成", f"找到 {len(filtered_data)} 条记录")
    
    def update_stats_tab(self, data):
        """更新统计信息"""
        # 清空文本框
        self.stats_text.delete(1.0, tk.END)
        
        # 计算基本统计
        total_records = len(data)
        companies = sorted(list(set(row['企业名称'] for row in data)))
        # 修复语法错误：移除多余的括号
        years = sorted(list(set(row['年份'] for row in data)))
        
        # 计算指数统计
        indices = [row['数字化转型指数(0-100分)'] for row in data]
        avg_index = sum(indices) / len(indices) if indices else 0
        max_index = max(indices) if indices else 0
        min_index = min(indices) if indices else 0
        
        # 计算关键词统计
        keywords = {
            '人工智能': sum(row['人工智能词频数'] for row in data),
            '大数据': sum(row['大数据词频数'] for row in data),
            '云计算': sum(row['云计算词频数'] for row in data),
            '区块链': sum(row['区块链词频数'] for row in data)
        }
        
        # 计算数字技术运用和总词频数统计
        tech_usage = sum(row['数字技术运用词频数'] for row in data)
        total_words = sum(row['总词频数'] for row in data)
        
        # 生成统计文本
        stats_text = "统计信息\n"
        stats_text += "=" * 40 + "\n"
        stats_text += f"总记录数: {total_records}\n"
        stats_text += f"企业数量: {len(companies)}\n"
        stats_text += f"年份范围: {min(years)} - {max(years)}\n" if years else "年份范围: 无\n"
        
        if companies:
            stats_text += f"涉及企业: {', '.join(companies[:5])}{'...' if len(companies) > 5 else ''}\n"
        else:
            stats_text += "涉及企业: 无\n"
            
        stats_text += "\n数字化转型指数统计:\n"
        stats_text += f"  平均值: {avg_index:.2f}\n"
        stats_text += f"  最大值: {max_index:.2f}\n"
        stats_text += f"  最小值: {min_index:.2f}\n"
        
        stats_text += "\n关键词使用统计:\n"
        for key, value in keywords.items():
            stats_text += f"  {key}: {value} 次\n"
            
        stats_text += f"  数字技术运用: {tech_usage} 次\n"
        stats_text += f"  总词频数: {total_words} 次\n"
        
        # 详细展示年报技术关键词统计数据
        if self.keyword_stats:
            stats_text += "\n年报技术关键词统计详细信息:\n"
            stats_text += f"  共 {len(self.keyword_stats)} 条年度统计记录\n"
            
            # 计算年报技术关键词的统计数据
            total_tech_keywords = 0
            yearly_stats = {}
            
            for row in self.keyword_stats:
                # 尝试获取年份和关键词数据
                try:
                    year = row.get('年份', '未知')
                    keyword_count = int(row.get('数字技术词频数', 0))
                    total_tech_keywords += keyword_count
                    
                    # 按年份统计
                    if year not in yearly_stats:
                        yearly_stats[year] = 0
                    yearly_stats[year] += keyword_count
                except:
                    continue
            
            stats_text += f"  年报技术关键词总词频数: {total_tech_keywords} 次\n"
            
            if yearly_stats:
                stats_text += "  各年度年报技术关键词使用情况:\n"
                # 按年份排序
                sorted_years = sorted(yearly_stats.keys())
                for year in sorted_years[:10]:  # 只显示前10个年份
                    stats_text += f"    {year}: {yearly_stats[year]} 次\n"
                
                if len(sorted_years) > 10:
                    stats_text += f"    ... 还有 {len(sorted_years) - 10} 个年份的数据\n"
        
        # 插入文本
        self.stats_text.insert(1.0, stats_text)

    def update_trend_tab(self, data):
        """更新指数趋势图"""
        # 清空Canvas
        self.canvas.delete("all")
        
        # 按年份排序
        sorted_data = sorted(data, key=lambda x: x['年份'])
        
        # 获取Canvas尺寸
        self.canvas.update_idletasks()  # 确保获取正确的尺寸
        width = self.canvas.winfo_width() - 100
        height = self.canvas.winfo_height() - 100
        
        if width <= 0 or height <= 0:
            # 如果Canvas还没有尺寸，使用默认值
            width = 600
            height = 300
        
        # 计算数据范围
        years = [row['年份'] for row in sorted_data]
        indices = [row['数字化转型指数(0-100分)'] for row in sorted_data]
        
        if not years:
            return
            
        min_year = min(years)
        max_year = max(years)
        min_index = 0
        max_index = max(indices) if indices else 100
        
        # 绘制坐标轴
        self.canvas.create_line(60, 60, 60, height + 60, width=2, fill="black")  # Y轴
        self.canvas.create_line(60, height + 60, width + 60, height + 60, width=2, fill="black")  # X轴
        
        # 绘制Y轴刻度
        y_ticks = 5
        for i in range(y_ticks + 1):
            y = height + 60 - (i * height / y_ticks)
            value = min_index + (i * (max_index - min_index) / y_ticks)
            self.canvas.create_line(55, y, 65, y, width=1, fill="black")
            self.canvas.create_text(50, y, text=f"{value:.1f}", anchor="e", font=("SimSun", 8))
        
        # 绘制X轴刻度
        x_ticks = len(years) if len(years) < 15 else 15
        x_step = len(years) // x_ticks
        x_step = max(x_step, 1)  # 确保至少为1
        
        for i in range(0, len(years), x_step):
            x = 60 + (i * width / (len(years) - 1)) if len(years) > 1 else 60
            year = years[i]
            self.canvas.create_line(x, height + 55, x, height + 65, width=1, fill="black")
            self.canvas.create_text(x, height + 75, text=f"{year}", anchor="n", font=("SimSun", 8))
        
        # 绘制数据线
        if len(sorted_data) > 1:
            for i in range(len(sorted_data) - 1):
                x1 = 60 + (i * width / (len(sorted_data) - 1))
                y1 = height + 60 - ((sorted_data[i]['数字化转型指数(0-100分)'] - min_index) * height / (max_index - min_index))
                
                x2 = 60 + ((i + 1) * width / (len(sorted_data) - 1))
                y2 = height + 60 - ((sorted_data[i + 1]['数字化转型指数(0-100分)'] - min_index) * height / (max_index - min_index))
                
                self.canvas.create_line(x1, y1, x2, y2, width=2, fill="blue")
        
        # 绘制数据点
        for i, row in enumerate(sorted_data):
            x = 60 + (i * width / (len(sorted_data) - 1)) if len(sorted_data) > 1 else 60
            y = height + 60 - ((row['数字化转型指数(0-100分)'] - min_index) * height / (max_index - min_index))
            
            self.canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="red", outline="")
            
        # 添加标题
        self.canvas.create_text(width // 2 + 60, 30, text="数字化转型指数趋势", 
                               font=("SimHei", 12, "bold"), fill="black")
    
    def update_keyword_tab(self, data):
        """更新关键词分析图"""
        # 清空Canvas
        self.keyword_canvas.delete("all")
        
        # 按年份排序
        sorted_data = sorted(data, key=lambda x: x['年份'])
        
        # 获取Canvas尺寸
        self.keyword_canvas.update_idletasks()  # 确保获取正确的尺寸
        width = self.keyword_canvas.winfo_width() - 100
        height = self.keyword_canvas.winfo_height() - 100
        
        if width <= 0 or height <= 0:
            # 如果Canvas还没有尺寸，使用默认值
            width = 600
            height = 300
        
        # 计算关键词总数
        keywords = ['人工智能词频数', '大数据词频数', '云计算词频数', '区块链词频数']
        keyword_names = ['人工智能', '大数据', '云计算', '区块链']
        colors = ['red', 'blue', 'green', 'purple']
        
        # 计算数据范围
        max_total = max(sum(row[key] for key in keywords) for row in sorted_data) if sorted_data else 100
        
        # 绘制坐标轴
        self.keyword_canvas.create_line(60, 60, 60, height + 60, width=2, fill="black")  # Y轴
        self.keyword_canvas.create_line(60, height + 60, width + 60, height + 60, width=2, fill="black")  # X轴
        
        # 绘制Y轴刻度
        y_ticks = 5
        for i in range(y_ticks + 1):
            y = height + 60 - (i * height / y_ticks)
            value = int(i * max_total / y_ticks)
            self.keyword_canvas.create_line(55, y, 65, y, width=1, fill="black")
            self.keyword_canvas.create_text(50, y, text=f"{value}", anchor="e", font=("SimSun", 8))
        
        # 绘制X轴刻度
        years = sorted(list(set(row['年份'] for row in sorted_data)))
        x_step = len(years) if len(years) < 15 else 15
        x_tick_step = max(len(years) // x_step, 1)
        
        for i in range(0, len(years), x_tick_step):
            x = 60 + (i * width / (len(years) - 1)) if len(years) > 1 else 60
            year = years[i]
            self.keyword_canvas.create_line(x, height + 55, x, height + 65, width=1, fill="black")
            self.keyword_canvas.create_text(x, height + 75, text=f"{year}", anchor="n", font=("SimSun", 8))
        
        # 绘制柱状图
        if years and sorted_data:
            bar_width = width / (len(years) * (len(keywords) + 1)) if len(years) > 0 else 0
            
            for year_idx, year in enumerate(years):
                # 获取该年份的关键词数据
                year_data = [row for row in sorted_data if row['年份'] == year]
                if not year_data:
                    continue
                
                row = year_data[0]
                
                # 计算起始X位置
                x_start = 60 + year_idx * width / (len(years) - 1) if len(years) > 1 else 60
                
                # 绘制每个关键词的柱状图
                for i, (key, color) in enumerate(zip(keywords, colors)):
                    value = row[key]
                    bar_height = (value / max_total) * height if max_total > 0 else 0
                    
                    x = x_start + i * bar_width
                    y = height + 60 - bar_height
                    
                    self.keyword_canvas.create_rectangle(x, y, x + bar_width - 2, height + 60, fill=color, outline="")
        
        # 添加图例
        legend_x = width - 200
        legend_y = 70
        for i, (name, color) in enumerate(zip(keyword_names, colors)):
            self.keyword_canvas.create_rectangle(legend_x, legend_y + i * 20, legend_x + 15, legend_y + i * 20 + 15, fill=color, outline="")
            self.keyword_canvas.create_text(legend_x + 25, legend_y + i * 20 + 10, text=name, anchor="w", font=("SimSun", 9))
        
        # 添加标题
        self.keyword_canvas.create_text(width // 2 + 60, 30, text="数字技术关键词分布", 
                                       font=("SimHei", 12, "bold"), fill="black")
    
    def update_detail_tab(self, data):
        """更新详细数据表格"""
        # 清空表格
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 添加数据
        for row in data:
            # 使用get方法安全访问字段
            self.tree.insert("", "end", values=(
                row.get('股票代码', ''),
                row.get('企业名称', ''),
                row.get('年份', ''),
                f"{row.get('数字化转型指数(0-100分)', 0):.2f}",
                row.get('人工智能词频数', 0),
                row.get('大数据词频数', 0),
                row.get('云计算词频数', 0),
                row.get('区块链词频数', 0),
                row.get('数字技术运用词频数', 0),
                row.get('总词频数', 0)
            ))
    
if __name__ == "__main__":
    debug_print("启动应用程序")
    root = tk.Tk()
    app = IndexQueryApp(root)
    debug_print("应用程序初始化完成，进入主循环")
    # 默认查询所有企业2020-2023年的数据
    if app.companies and app.years:
        debug_print("执行默认查询")
        app.start_year_var.set(2020)
        app.end_year_var.set(2023)
        # 立即执行默认查询，不等待
        app.query_data()
    root.mainloop()