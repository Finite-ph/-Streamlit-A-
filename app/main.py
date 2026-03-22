"""Streamlit应用入口 - 赛博朋克风格"""
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from data.sources.tushare_client import TushareClient, format_trade_date
from data.models.market_data import (
    MarketDataBundle, LimitStats, IndexData, IndexAnalysis,
    SectorData, SectorAnalysis
)
from app.components.charts import (
    render_score_gauge, render_radar_chart, render_factor_bars,
    render_strategy_card, render_limit_stats_table, render_index_table,
    render_index_chart, render_sector_heatmap, render_kline_chart
)
from core.score.calculator import ScoreCalculator
from core.strategy.decision_engine import DecisionEngine
from utils.logger import setup_logger, get_logger

# 初始化日志
setup_logger(level="INFO")
logger = get_logger(__name__)

# ==================== 赛博朋克主题配置 ====================
st.set_page_config(
    page_title="市场数据概览 | NEURAL MARKETS",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# 自定义CSS - 赛博朋克风格
st.markdown("""
<style>
    /* 全局背景 */
    .stApp {
        background: linear-gradient(135deg, #0a0a0f 0%, #1a1a2e 50%, #0f0f23 100%);
    }

    /* 标题样式 */
    .main-title {
        font-family: 'Courier New', monospace;
        font-size: 2.5rem;
        font-weight: bold;
        color: #00ffff;
        text-shadow: 0 0 10px #00ffff, 0 0 20px #00ffff, 0 0 30px #00ffff;
        text-align: center;
        margin-bottom: 0;
    }

    .subtitle {
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
        color: #ff00ff;
        text-align: center;
        margin-bottom: 1rem;
    }

    /* Tab样式 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(20, 20, 40, 0.8);
        padding: 10px;
        border-radius: 10px;
        border: 1px solid #00ffff;
    }

    .stTabs [data-baseweb="tab"] {
        background: transparent;
        color: #888;
        font-family: 'Courier New', monospace;
        font-weight: bold;
        padding: 10px 20px;
        border-radius: 5px;
        transition: all 0.3s;
    }

    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(0, 255, 255, 0.1);
        color: #00ffff;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #00ffff 0%, #ff00ff 100%) !important;
        color: #000 !important;
        box-shadow: 0 0 15px #00ffff, 0 0 30px #ff00ff;
    }

    /* 指标卡片 */
    .metric-card {
        background: linear-gradient(135deg, rgba(20, 20, 40, 0.9) 0%, rgba(30, 30, 60, 0.9) 100%);
        border: 1px solid #00ffff;
        border-radius: 10px;
        padding: 15px;
        text-align: center;
        box-shadow: 0 0 10px rgba(0, 255, 255, 0.3), inset 0 0 20px rgba(0, 255, 255, 0.05);
        transition: all 0.3s;
    }

    .metric-card:hover {
        box-shadow: 0 0 20px rgba(0, 255, 255, 0.5), inset 0 0 30px rgba(0, 255, 255, 0.1);
        transform: translateY(-2px);
    }

    .metric-label {
        font-family: 'Courier New', monospace;
        font-size: 0.75rem;
        color: #888;
        text-transform: uppercase;
        letter-spacing: 2px;
        margin-bottom: 5px;
    }

    .metric-value {
        font-family: 'Courier New', monospace;
        font-size: 1.8rem;
        font-weight: bold;
        color: #00ffff;
        text-shadow: 0 0 10px #00ffff;
    }

    .metric-value.green { color: #00ff88; text-shadow: 0 0 10px #00ff88; }
    .metric-value.red { color: #ff3366; text-shadow: 0 0 10px #ff3366; }
    .metric-value.yellow { color: #ffff00; text-shadow: 0 0 10px #ffff00; }
    .metric-value.pink { color: #ff00ff; text-shadow: 0 0 10px #ff00ff; }

    /* 区块标题 */
    .section-header {
        font-family: 'Courier New', monospace;
        font-size: 1rem;
        color: #ff00ff;
        text-transform: uppercase;
        letter-spacing: 3px;
        margin: 10px 0;
        padding-left: 10px;
        border-left: 3px solid #ff00ff;
    }

    /* 侧边栏 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0a0a0f 0%, #1a1a2e 100%);
        border-right: 1px solid #00ffff;
    }

    /* 按钮 */
    .stButton > button {
        background: linear-gradient(135deg, #00ffff 0%, #ff00ff 100%);
        color: #000;
        font-family: 'Courier New', monospace;
        font-weight: bold;
        border: none;
        border-radius: 5px;
        box-shadow: 0 0 10px #00ffff;
        transition: all 0.3s;
    }

    .stButton > button:hover {
        box-shadow: 0 0 20px #00ffff, 0 0 40px #ff00ff;
        transform: scale(1.02);
    }

    /* 滚动条 */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }

    ::-webkit-scrollbar-track {
        background: #1a1a2e;
    }

    ::-webkit-scrollbar-thumb {
        background: #00ffff;
        border-radius: 3px;
    }

    /* 策略卡片 */
    .strategy-card {
        background: linear-gradient(135deg, rgba(20, 20, 40, 0.95) 0%, rgba(40, 0, 40, 0.95) 100%);
        border: 2px solid #ff00ff;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 0 20px rgba(255, 0, 255, 0.3);
    }

    /* 隐藏streamlit默认元素 */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* 紧凑布局 */
    .element-container {
        margin-bottom: 0.5rem !important;
    }

    /* 涨跌停列表 */
    .stock-list {
        font-family: 'Courier New', monospace;
        font-size: 0.8rem;
        color: #888;
        line-height: 1.6;
    }

    .stock-list .up { color: #ff3366; }
    .stock-list .down { color: #00ff88; }
</style>
""", unsafe_allow_html=True)


# ==================== 全局客户端初始化 ====================
@st.cache_resource
def get_tushare_client():
    """获取Tushare客户端（缓存）"""
    try:
        return TushareClient()
    except Exception as e:
        logger.error(f"Failed to initialize Tushare client: {e}")
        return None

# 获取可选日期列表（所有日期，非交易日也可选）
@st.cache_data(ttl=86400)
def get_all_dates():
    """获取最近60天所有日期"""
    try:
        dates = []
        for i in range(60):
            d = (datetime.now() - timedelta(days=i)).strftime('%Y%m%d')
            dates.append(d)
        return dates
    except:
        return []

all_dates = get_all_dates()

# 获取交易日集合（用于判断）
@st.cache_data(ttl=86400)
def get_trade_date_set():
    """获取交易日集合"""
    try:
        client = get_tushare_client()
        if client is None:
            return set()
        end = datetime.now().strftime('%Y%m%d')
        start = (datetime.now() - timedelta(days=60)).strftime('%Y%m%d')
        cal_df = client.api.trade_cal(start_date=start, end_date=end)
        if cal_df is not None and not cal_df.empty:
            return set(cal_df[cal_df['is_open'] == 1]['cal_date'].tolist())
        return set()
    except:
        return set()

trade_date_set = get_trade_date_set()

# ==================== 侧边栏配置 ====================
with st.sidebar:
    st.markdown('<p class="main-title" style="font-size: 1.5rem; margin-bottom: 1rem;">🌐 NEURAL</p>', unsafe_allow_html=True)
    st.markdown("---")

    # 日期选择
    st.markdown('<p class="metric-label" style="text-align: center;">选择日期</p>', unsafe_allow_html=True)

    if all_dates:
        trade_date_str = st.selectbox(
            "选择日期",
            options=all_dates,
            index=0,
            label_visibility="collapsed"
        )
        # 格式化显示
        display_date = f"{trade_date_str[:4]}-{trade_date_str[4:6]}-{trade_date_str[6:]}"
        is_trade_day = trade_date_str in trade_date_set
        if is_trade_day:
            st.markdown(f'<p style="color: #00ffff; font-family: Courier New; text-align: center;">📅 {display_date}</p>', unsafe_allow_html=True)
        else:
            st.markdown(f'<p style="color: #ff3366; font-family: Courier New; text-align: center;">📅 {display_date} <span style="font-size: 0.7rem;">(非交易日)</span></p>', unsafe_allow_html=True)
    else:
        trade_date = st.date_input(
            "选择日期",
            value=datetime.now(),
            label_visibility="collapsed"
        )
        trade_date_str = format_trade_date(trade_date)

    st.markdown("---")

    # 数据刷新
    if st.button("🔄 更新数据", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown("---")
    st.markdown('<p class="subtitle" style="font-size: 0.7rem;">VERSION 1.0.0</p>', unsafe_allow_html=True)


@st.cache_resource
def get_score_calculator():
    """获取评分计算器（缓存）"""
    return ScoreCalculator()

@st.cache_resource
def get_decision_engine():
    """获取决策引擎（缓存）"""
    return DecisionEngine()


# ==================== 获取数据函数 ====================
def get_market_data_bundle(trade_date: str) -> MarketDataBundle:
    """获取市场数据打包"""
    client = get_tushare_client()
    if client is None:
        return None

    try:
        # 获取涨跌停数据
        limit_df = client.get_limit_list(trade_date)
        up_count = len(limit_df[limit_df['pct_chg'] > 9.9]) if not limit_df.empty else 0
        down_count = len(limit_df[limit_df['pct_chg'] < -9.9]) if not limit_df.empty else 0

        limit_stats = LimitStats(
            trade_date=trade_date,
            up_count=up_count,
            down_count=down_count,
            limit_up_list=limit_df[limit_df['pct_chg'] > 9.9]['name'].head(10).tolist() if not limit_df.empty else [],
            limit_down_list=limit_df[limit_df['pct_chg'] < -9.9]['name'].head(10).tolist() if not limit_df.empty else []
        )

        # 获取指数数据
        indices_data = []
        index_codes = [
            ('000001.SH', '上证指数'),
            ('399001.SZ', '深证成指'),
            ('399006.SZ', '创业板指'),
            ('000300.SH', '沪深300'),
            ('000016.SH', '上证50'),
        ]

        for ts_code, name in index_codes:
            try:
                df = client.get_index_daily(ts_code, start_date=trade_date, end_date=trade_date)
                if not df.empty:
                    latest = df.iloc[0]
                    indices_data.append(IndexData(
                        ts_code=ts_code,
                        name=name,
                        close=latest['close'],
                        change_pct=latest['pct_chg'],
                        volume=latest.get('vol', 0),
                        amount=latest.get('amount', 0),
                        trade_date=trade_date
                    ))
            except Exception as e:
                logger.warning(f"Failed to get index {ts_code}: {e}")

        index_analysis = IndexAnalysis(
            indices=indices_data,
            up_count=sum(1 for i in indices_data if i.change_pct > 0),
            down_count=sum(1 for i in indices_data if i.change_pct < 0)
        )

        # 获取每日市场数据（成交额）
        daily = client.get_daily(trade_date)
        turnover = daily['amount'].sum() / 100000000 if not daily.empty else 0

        # 获取前一天数据
        prev_date = (datetime.strptime(trade_date, '%Y%m%d') - timedelta(days=1)).strftime('%Y%m%d')
        prev_daily = client.get_daily(prev_date)
        prev_turnover = prev_daily['amount'].sum() / 100000000 if not prev_daily.empty else 0

        # 计算涨跌家数比
        if not daily.empty:
            advance_count = len(daily[daily['close'] > daily['pre_close']])
            decline_count = len(daily[daily['close'] < daily['pre_close']])
            advance_decline_ratio = advance_count / decline_count if decline_count > 0 else float('inf')
        else:
            advance_decline_ratio = 1.0

        # 板块数据（简化版）
        sector_analysis = SectorAnalysis(
            trade_date=trade_date,
            sectors=[],
            main_sectors=[],
            concentration=0.3
        )

        return MarketDataBundle(
            trade_date=trade_date,
            limit_stats=limit_stats,
            index_analysis=index_analysis,
            sector_analysis=sector_analysis,
            turnover=turnover,
            prev_turnover=prev_turnover,
            advance_decline_ratio=advance_decline_ratio
        )

    except Exception as e:
        logger.error(f"Failed to get market data: {e}")
        return None


# ==================== 主页面 ====================
# 标题
st.markdown('<p class="main-title">市场数据概览</p>', unsafe_allow_html=True)
st.markdown(f'<p class="subtitle">// {trade_date_str} // 神经网络市场分析系统</p>', unsafe_allow_html=True)

# 获取数据
market_data = get_market_data_bundle(trade_date_str)

if market_data:
    # 计算评分和决策
    calculator = get_score_calculator()
    market_score = calculator.calculate(market_data)

    engine = get_decision_engine()
    strategy = engine.make_decision(market_score, market_data.sector_analysis)

    # ==================== Tab页面 ====================
    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "🚀 概览",
        "📊 因子",
        "🔥 涨跌停",
        "🎯 策略",
        "💎 超跌反弹"
    ])

    with tab1:
        # 第一行：核心指标卡片
        col1, col2, col3, col4, col5 = st.columns(5)

        score_color = "green" if market_score.total_score >= 60 else "yellow" if market_score.total_score >= 40 else "red"
        sentiment_color = "green" if "强" in market_data.limit_stats.sentiment else "red" if "弱" in market_data.limit_stats.sentiment else "yellow"

        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">综合评分</div>
                <div class="metric-value {score_color}">{market_score.total_score:.1f}</div>
            </div>
            """, unsafe_allow_html=True)

        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">市场评级</div>
                <div class="metric-value pink">{market_score.level.value}</div>
            </div>
            """, unsafe_allow_html=True)

        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">市场情绪</div>
                <div class="metric-value {sentiment_color}">{market_data.limit_stats.sentiment}</div>
            </div>
            """, unsafe_allow_html=True)

        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">成交额(亿)</div>
                <div class="metric-value">{market_data.turnover:.0f}</div>
            </div>
            """, unsafe_allow_html=True)

        with col5:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">策略信号</div>
                <div class="metric-value pink">{strategy.signal.value}</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # 第二行：仪表盘和雷达图
        col_left, col_right = st.columns([1, 1])

        with col_left:
            st.markdown('<p class="section-header">评分仪表盘</p>', unsafe_allow_html=True)
            fig_gauge = render_score_gauge(market_score.total_score, market_score.level)
            st.plotly_chart(fig_gauge, width=400, height=300)

        with col_right:
            st.markdown('<p class="section-header">因子雷达</p>', unsafe_allow_html=True)
            fig_radar = render_radar_chart(market_score.factor_scores)
            st.plotly_chart(fig_radar, width=400, height=300)

        # 第三行：指数柱状图
        st.markdown('<p class="section-header">主要指数</p>', unsafe_allow_html=True)
        fig_index = render_index_chart(market_data.index_analysis.indices)
        st.plotly_chart(fig_index, width=700, height=300)

    with tab2:
        # 因子分析
        st.markdown('<p class="section-header">因子得分</p>', unsafe_allow_html=True)
        fig_bars = render_factor_bars(market_score.factor_scores)
        st.plotly_chart(fig_bars, width=700, height=350)

        st.markdown("<br>", unsafe_allow_html=True)

        # 详细因子表格
        st.markdown('<p class="section-header">因子详情</p>', unsafe_allow_html=True)
        factor_data = []
        for f in market_score.factor_scores:
            factor_data.append({
                "因子": f.name_cn,
                "得分": f"{f.score:.1f}",
                "权重": f"{f.weight:.0%}",
                "等级": f.level.value,
                "诊断": f.diagnosis if f.diagnosis else "-"
            })
        st.dataframe(factor_data, use_container_width=True, hide_index=True)

    with tab3:
        # 涨跌停统计
        col_up, col_down = st.columns(2)

        with col_up:
            st.markdown(f"""
            <div class="metric-card" style="border-color: #ff3366;">
                <div class="metric-label">涨停数量</div>
                <div class="metric-value" style="color: #ff3366;">{market_data.limit_stats.up_count}</div>
            </div>
            """, unsafe_allow_html=True)

            if market_data.limit_stats.limit_up_list:
                st.markdown('<p class="section-header">涨停股</p>', unsafe_allow_html=True)
                stocks_html = '<div class="stock-list">'
                for i, stock in enumerate(market_data.limit_stats.limit_up_list):
                    stocks_html += f'<span class="up">▲ {stock}</span> '
                    if (i + 1) % 3 == 0:
                        stocks_html += '<br>'
                stocks_html += '</div>'
                st.markdown(stocks_html, unsafe_allow_html=True)

        with col_down:
            st.markdown(f"""
            <div class="metric-card" style="border-color: #00ff88;">
                <div class="metric-label">跌停数量</div>
                <div class="metric-value" style="color: #00ff88;">{market_data.limit_stats.down_count}</div>
            </div>
            """, unsafe_allow_html=True)

            if market_data.limit_stats.limit_down_list:
                st.markdown('<p class="section-header">跌停股</p>', unsafe_allow_html=True)
                stocks_html = '<div class="stock-list">'
                for i, stock in enumerate(market_data.limit_stats.limit_down_list):
                    stocks_html += f'<span class="down">▼ {stock}</span> '
                    if (i + 1) % 3 == 0:
                        stocks_html += '<br>'
                stocks_html += '</div>'
                st.markdown(stocks_html, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        st.markdown('<p class="section-header">涨跌统计</p>', unsafe_allow_html=True)
        limit_df = render_limit_stats_table(market_data.limit_stats)
        st.dataframe(limit_df, use_container_width=True, hide_index=True)

    with tab4:
        # 策略决策
        st.markdown('<p class="section-header">决策信号</p>', unsafe_allow_html=True)
        render_strategy_card(strategy)

        st.markdown("<br>", unsafe_allow_html=True)

        # 关键因子
        st.markdown('<p class="section-header">关键因子</p>', unsafe_allow_html=True)
        for i, factor in enumerate(strategy.key_factors, 1):
            st.markdown(f"`{i}.` {factor}")

        # 风险提示
        if strategy.warnings:
            st.markdown("<br>", unsafe_allow_html=True)
            st.markdown('<p class="section-header" style="color: #ff3366;">⚠️ 风险提示</p>', unsafe_allow_html=True)
            for warning in strategy.warnings:
                st.warning(warning)

    with tab5:
        # 超跌反弹关注
        st.markdown('<p class="section-header">超跌反弹筛选</p>', unsafe_allow_html=True)
        st.markdown("""
        <p style="color: #888; font-family: 'Courier New', monospace; font-size: 0.85rem;">
            筛选条件：前一天放量急跌 ≥7% → 当天低开缩量<br>
            范围：0/6开头（沪/深主板+创业板）
        </p>
        """, unsafe_allow_html=True)

        # 超跌反弹筛选
        @st.cache_data(ttl=300)
        def get_rebound_stocks(date: str):
            """筛选超跌反弹股票"""
            client = get_tushare_client()
            if client is None:
                return pd.DataFrame()

            try:
                # 获取当天和前一天数据
                today_df = client.get_daily(date)
                prev_df = client.get_daily((datetime.strptime(date, '%Y%m%d') - timedelta(days=1)).strftime('%Y%m%d'))

                if today_df.empty or prev_df.empty:
                    return pd.DataFrame()

                # 重命名列避免冲突
                prev_cols = prev_df[['ts_code', 'open', 'vol', 'pct_chg', 'close', 'trade_date']].copy()
                prev_cols.columns = ['ts_code', 'open_prev', 'vol_prev', 'pct_chg_prev', 'close_prev', 'trade_date_prev']

                today_cols = today_df[['ts_code', 'open', 'vol']].copy()
                today_cols.columns = ['ts_code', 'open_today', 'vol_today']

                # 合并
                df = prev_cols.merge(today_cols, on='ts_code', how='inner')

                # 筛选
                results = []
                for _, row in df.iterrows():
                    ts_code = row['ts_code']

                    # 0或6开头
                    if not (ts_code.startswith('0') or ts_code.startswith('6')):
                        continue

                    # 前一天跌幅>=7% (pct_chg是百分比形式)
                    if row['pct_chg_prev'] >= -7:
                        continue

                    # 当天低开
                    if row['open_today'] >= row['close_prev']:
                        continue

                    # 当天缩量
                    if row['vol_today'] >= row['vol_prev']:
                        continue

                    results.append({
                        '代码': ts_code,
                        '前日跌幅': f"{row['pct_chg_prev']:.2f}%",
                        '前日收盘': f"{row['close_prev']:.2f}",
                        '今日开盘': f"{row['open_today']:.2f}",
                        '前日量(手)': f"{row['vol_prev']/100:.0f}",
                        '今日量(手)': f"{row['vol_today']/100:.0f}",
                    })

                return pd.DataFrame(results)

            except Exception as e:
                logger.error(f"Failed to get rebound stocks: {e}")
                return pd.DataFrame()

        # 显示筛选结果
        rebound_df = get_rebound_stocks(trade_date_str)

        if not rebound_df.empty:
            st.markdown(f"""
            <p style="color: #00ffff; font-family: 'Courier New', monospace; font-size: 1rem;">
                找到 <span style="color: #ff00ff; font-size: 1.3rem;">{len(rebound_df)}</span> 只符合条件的股票
            </p>
            """, unsafe_allow_html=True)
            st.dataframe(rebound_df, use_container_width=True, hide_index=True)

            # 选择股票查看K线
            if len(rebound_df) > 0:
                st.markdown("<br>", unsafe_allow_html=True)
                st.markdown('<p class="section-header">查看K线</p>', unsafe_allow_html=True)

                selected_stock = st.selectbox(
                    "选择股票",
                    options=rebound_df['代码'].tolist(),
                    format_func=lambda x: f"{x}"
                )

                if selected_stock:
                    # 获取K线数据
                    @st.cache_data(ttl=1800)
                    def get_kline_data(ts_code: str, date: str):
                        """获取K线数据"""
                        client = get_tushare_client()
                        if client is None:
                            return pd.DataFrame()

                        try:
                            start_date = (datetime.strptime(date, '%Y%m%d') - timedelta(days=150)).strftime('%Y%m%d')
                            df = client.get_stock_daily(ts_code, start_date=start_date, end_date=date)

                            if not df.empty:
                                df = df.sort_values('trade_date')
                                df['ma5'] = df['close'].rolling(5).mean()
                                df['ma10'] = df['close'].rolling(10).mean()
                                df['ma20'] = df['close'].rolling(20).mean()

                            return df
                        except Exception as e:
                            logger.error(f"Failed to get kline: {e}")
                            return pd.DataFrame()

                    kline_df = get_kline_data(selected_stock, trade_date_str)

                    if not kline_df.empty:
                        fig_kline = render_kline_chart(kline_df, selected_stock)
                        st.plotly_chart(fig_kline, use_container_width=True)
        else:
            st.info("当前日期没有找到符合条件的超跌反弹股票，请尝试其他日期（如20260318）")

else:
    st.error("数据加载失败，请检查网络连接或稍后重试")