import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os
import csv
import matplotlib.pyplot as plt
import numpy as np
from collections import Counter

# 设置页面配置
st.set_page_config(
    page_title="1999-2023年企业数字化转型指数查询系统",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 添加自定义CSS样式
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        text-align: center;
        color: #2c3e50;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        font-weight: bold;
        color: #34495e;
        margin-top: 1.5rem;
        margin-bottom: 1rem;
    }
    .data-info {
        font-size: 0.9rem;
        color: #7f8c8d;
        margin-bottom: 1rem;
    }
    .stButton button {
        background-color: #3498db;
        color: white;
        border-radius: 4px;
    }
    .stButton button:hover {
        background-color: #2980b9;
    }
</style>
""", unsafe_allow_html=True)

class StreamlitIndexQueryApp:
    def __init__(self):
        self.data = []
        self.keyword_stats = []
        self.companies = []
        self.years = []
        self.load_data()
    
    def load_data(self):
        """加载CSV数据"""
        st.write("正在加载数据...")
        
        # 获取当前目录
        current_dir = os.path.dirname(os.path.abspath(__file__))
        
        # 加载数字化转型指数结果表
        index_file = os.path.join(current_dir, "1999-2023年数字化转型指数结果表.csv")
        
        if not os.path.exists(index_file):
            st.error(f"找不到数据文件: {index_file}")
            return
        
        try:
            # 使用utf-8-sig编码处理BOM
            with open(index_file, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                self.data = list(reader)
            
            # 转换数值字段
            for row in self.data:
                for key in ['年份', '数字化转型指数', '云计算', '大数据', '人工智能', '区块链', '物联网', '5G', '数字孪生']:
                    if key in row and row[key]:
                        row[key] = float(row[key])
            
            # 提取企业和年份列表
            self.companies = sorted(list(set(row['股票代码'] for row in self.data)))
            self.years = sorted(list(set(int(row['年份']) for row in self.data)))
            
            st.write(f"数字化转型指数数据加载完成: {len(self.data)}条记录")
            st.write(f"包含企业数量: {len(self.companies)}")
            st.write(f"年份范围: {min(self.years)} - {max(self.years)}")
            
        except Exception as e:
            st.error(f"加载数字化转型指数数据时出错: {str(e)}")
            return
        
        # 加载年报技术关键词统计文件
        keyword_file = os.path.join(current_dir, "1999-2023年年报技术关键词统计.csv")
        
        if not os.path.exists(keyword_file):
            st.error(f"找不到数据文件: {keyword_file}")
            return
        
        try:
            # 使用utf-8-sig编码处理BOM
            with open(keyword_file, 'r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                self.keyword_stats = list(reader)
            
            st.write(f"年报技术关键词统计数据加载完成: {len(self.keyword_stats)}条记录")
            
        except Exception as e:
            st.error(f"加载年报技术关键词统计数据时出错: {str(e)}")
            return
        
        st.success("所有数据加载完成！")
    
    def create_sidebar(self):
        """创建侧边栏查询界面"""
        with st.sidebar:
            st.header("查询条件")
            
            # 年份范围选择
            if self.years:
                start_year = st.selectbox("起始年份", sorted(self.years), index=sorted(self.years).index(2020) if 2020 in self.years else 0)
                end_year = st.selectbox("结束年份", sorted(self.years), index=sorted(self.years).index(2023) if 2023 in self.years else len(self.years)-1)
            else:
                start_year = 2020
                end_year = 2023
            
            # 查询按钮
            query_button = st.button("执行查询")
            
            return start_year, end_year, query_button
    
    def filter_data(self, start_year, end_year):
        """根据查询条件过滤数据"""
        filtered_data = []
        for row in self.data:
            if '年份' in row:
                year = int(row['年份'])
                if start_year <= year <= end_year:
                    filtered_data.append(row)
        return filtered_data
    
    def show_dashboard(self, filtered_data):
        """显示查询结果仪表盘"""
        # 使用选项卡展示不同类型的结果
        tab1, tab2, tab3, tab4 = st.tabs(["📈 指数趋势", "🔍 关键词分析", "📋 详细数据", "📊 统计信息"])
        
        with tab1:
            self.show_trend_analysis(filtered_data)
        
        with tab2:
            self.show_keyword_analysis(filtered_data)
        
        with tab3:
            self.show_detailed_data(filtered_data)
        
        with tab4:
            self.show_statistics(filtered_data)
    
    def show_trend_analysis(self, filtered_data):
        """显示指数趋势分析"""
        st.markdown("<div class='section-header'>数字化转型指数趋势</div>", unsafe_allow_html=True)
        
        if not filtered_data:
            st.write("没有数据可显示")
            return
        
        # 按年份分组计算平均指数
        year_data = {}
        for row in filtered_data:
            year = int(row['年份'])
            if year not in year_data:
                year_data[year] = {'count': 0, '指数总和': 0, '技术指标': {}}
            
            year_data[year]['count'] += 1
            year_data[year]['指数总和'] += row.get('数字化转型指数', 0)
            
            # 技术指标
            for tech in ['云计算', '大数据', '人工智能', '区块链', '物联网', '5G', '数字孪生']:
                if tech not in year_data[year]['技术指标']:
                    year_data[year]['技术指标'][tech] = 0
                year_data[year]['技术指标'][tech] += row.get(tech, 0)
        
        # 计算平均值
        years = sorted(year_data.keys())
        avg_indices = []
        tech_avg = {tech: [] for tech in ['云计算', '大数据', '人工智能', '区块链', '物联网', '5G', '数字孪生']}
        
        for year in years:
            data = year_data[year]
            avg_indices.append(data['指数总和'] / data['count'])
            
            for tech in tech_avg:
                tech_avg[tech].append(data['技术指标'][tech] / data['count'])
        
        # 创建趋势图
        fig = go.Figure()
        
        # 添加数字化转型指数趋势
        fig.add_trace(go.Scatter(
            x=years,
            y=avg_indices,
            name='数字化转型指数',
            line=dict(color='blue', width=2),
            marker=dict(size=6)
        ))
        
        # 添加技术指标趋势
        for tech, values in tech_avg.items():
            fig.add_trace(go.Scatter(
                x=years,
                y=values,
                name=tech,
                line=dict(width=1),
                marker=dict(size=4)
            ))
        
        fig.update_layout(
            title='数字化转型指数及技术指标年度趋势',
            xaxis_title='年份',
            yaxis_title='指数值',
            legend_title='指标类型',
            hovermode='x unified',
            template='plotly_white'
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    def show_keyword_analysis(self, filtered_data):
        """显示关键词分析"""
        st.markdown("<div class='section-header'>技术关键词分布</div>", unsafe_allow_html=True)
        
        if not filtered_data:
            st.write("没有数据可显示")
            return
        
        # 统计技术关键词的使用情况
        tech_keywords = ['云计算', '大数据', '人工智能', '区块链', '物联网', '5G', '数字孪生']
        keyword_counts = {}
        
        for keyword in tech_keywords:
            keyword_counts[keyword] = sum(1 for row in filtered_data if row.get(keyword, 0) > 0)
        
        # 创建关键词分布图
        fig = go.Figure(data=[
            go.Bar(
                x=list(keyword_counts.keys()),
                y=list(keyword_counts.values()),
                text=list(keyword_counts.values()),
                textposition='auto',
                marker_color=['#3498db', '#2ecc71', '#e74c3c', '#f39c12', '#9b59b6', '#1abc9c', '#e67e22']
            )
        ])
        
        fig.update_layout(
            title='各技术关键词使用企业数量',
            xaxis_title='技术关键词',
            yaxis_title='企业数量',
            template='plotly_white',
            showlegend=False
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # 显示详细的关键词统计
        st.markdown("<div class='section-header'>关键词详细统计</div>", unsafe_allow_html=True)
        
        keyword_stats_df = pd.DataFrame([
            {
                '关键词': keyword,
                '使用企业数': count,
                '占比': f"{count / len(filtered_data) * 100:.1f}%" if filtered_data else "0%"
            }
            for keyword, count in keyword_counts.items()
        ])
        
        st.dataframe(keyword_stats_df, use_container_width=True)
    
    def show_detailed_data(self, filtered_data):
        """显示详细数据"""
        st.markdown("<div class='section-header'>详细数据</div>", unsafe_allow_html=True)
        
        if not filtered_data:
            st.write("没有数据可显示")
            return
        
        # 转换为DataFrame以便显示
        df = pd.DataFrame(filtered_data)
        
        # 设置列的显示顺序
        columns = ['股票代码', '年份', '数字化转型指数', '云计算', '大数据', '人工智能', '区块链', '物联网', '5G', '数字孪生']
        available_columns = [col for col in columns if col in df.columns]
        
        # 显示数据
        st.dataframe(df[available_columns], use_container_width=True, height=500)
        
        # 数据下载功能
        csv_data = df[available_columns].to_csv(index=False, encoding='utf-8-sig')
        st.download_button(
            label="下载数据 (CSV)",
            data=csv_data,
            file_name="数字化转型指数查询结果.csv",
            mime="text/csv"
        )
    
    def show_statistics(self, filtered_data):
        """显示统计信息"""
        st.markdown("<div class='section-header'>统计信息</div>", unsafe_allow_html=True)
        
        if not filtered_data:
            st.write("没有数据可显示")
            return
        
        # 基本统计
        total_records = len(filtered_data)
        unique_companies = len(set(row['股票代码'] for row in filtered_data))
        years_covered = sorted(list(set(int(row['年份']) for row in filtered_data)))
        
        st.write(f"总记录数: {total_records}")
        st.write(f"涉及企业数: {unique_companies}")
        st.write(f"覆盖年份: {min(years_covered)} - {max(years_covered)}")
        
        # 数字化转型指数统计
        indices = [row.get('数字化转型指数', 0) for row in filtered_data if row.get('数字化转型指数')]
        if indices:
            st.markdown("<div class='section-header'>数字化转型指数统计</div>", unsafe_allow_html=True)
            st.write(f"平均指数: {sum(indices) / len(indices):.2f}")
            st.write(f"最高指数: {max(indices):.2f}")
            st.write(f"最低指数: {min(indices):.2f}")
            
            # 指数分布直方图
            fig = go.Figure(data=[go.Histogram(x=indices, nbinsx=20)])
            fig.update_layout(
                title='数字化转型指数分布',
                xaxis_title='指数值',
                yaxis_title='企业数量',
                template='plotly_white'
            )
            st.plotly_chart(fig, use_container_width=True)
        
        # 技术指标统计
        st.markdown("<div class='section-header'>技术指标统计</div>", unsafe_allow_html=True)
        
        tech_metrics = ['云计算', '大数据', '人工智能', '区块链', '物联网', '5G', '数字孪生']
        tech_stats = []
        
        for tech in tech_metrics:
            values = [row.get(tech, 0) for row in filtered_data if row.get(tech)]
            if values:
                tech_stats.append({
                    '技术指标': tech,
                    '平均值': sum(values) / len(values),
                    '最大值': max(values),
                    '最小值': min(values)
                })
        
        if tech_stats:
            tech_df = pd.DataFrame(tech_stats)
            st.dataframe(tech_df, use_container_width=True)

# 主应用逻辑
if __name__ == "__main__":
    st.markdown("<div class='main-header'>1999-2023年企业数字化转型指数查询系统</div>", unsafe_allow_html=True)
    
    # 初始化应用
    app = StreamlitIndexQueryApp()
    
    # 创建侧边栏
    start_year, end_year, query_button = app.create_sidebar()
    
    # 执行查询（默认或用户触发）
    if query_button or True:  # 默认执行查询
        filtered_data = app.filter_data(start_year, end_year)
        st.write(f"查询结果: {len(filtered_data)}条记录")
        
        # 显示仪表盘
        app.show_dashboard(filtered_data)