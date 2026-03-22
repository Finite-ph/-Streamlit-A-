"""可视化组件模块 - 赛博朋克风格"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from typing import List, Dict, Optional
import pandas as pd

from data.models.market_data import MarketScore, FactorScore, StrategyDecision, Signal, ScoreLevel


# 赛博朋克配色
CYBER_COLORS = {
    'cyan': '#00ffff',
    'pink': '#ff00ff',
    'green': '#00ff88',
    'red': '#ff3366',
    'yellow': '#ffff00',
    'orange': '#ff9900',
    'bg_dark': '#0a0a0f',
    'bg_card': '#1a1a2e',
}


def render_score_gauge(score: float, level: ScoreLevel, title: str = "综合评分") -> go.Figure:
    """渲染评分仪表盘 - 赛博朋克风格"""
    # 颜色映射
    if level == ScoreLevel.EXCELLENT:
        color = CYBER_COLORS['green']
    elif level == ScoreLevel.GOOD:
        color = '#8BC34A'
    elif level == ScoreLevel.FAIR:
        color = CYBER_COLORS['yellow']
    elif level == ScoreLevel.POOR:
        color = CYBER_COLORS['orange']
    else:
        color = CYBER_COLORS['red']

    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        domain={'x': [0, 1], 'y': [0, 1]},
        gauge={
            'axis': {
                'range': [0, 100],
                'tickwidth': 1,
                'tickcolor': CYBER_COLORS['cyan'],
                'tickfont': {'color': '#888'}
            },
            'bar': {
                'color': color,
                'thickness': 0.6,
                'line': {'color': color, 'width': 2}
            },
            'steps': [
                {'range': [0, 20], 'color': '#2a0a1a'},
                {'range': [20, 40], 'color': '#2a1a0a'},
                {'range': [40, 60], 'color': '#1a1a2a'},
                {'range': [60, 80], 'color': '#0a2a1a'},
                {'range': [80, 100], 'color': '#0a2a2a'},
            ],
            'threshold': {
                'line': {'color': CYBER_COLORS['cyan'], 'width': 3},
                'value': score
            },
            'borderwidth': 2,
            'bordercolor': CYBER_COLORS['cyan'],
        },
        title={
            'text': title,
            'font': {'color': CYBER_COLORS['pink'], 'size': 14, 'family': 'Courier New'}
        },
        number={
            'font': {'color': color, 'size': 36, 'family': 'Courier New'},
            'suffix': ''
        }
    ))

    fig.update_layout(
        height=280,
        margin=dict(l=20, r=20, t=50, b=20),
        paper_bgcolor='#0a0a0f',
        plot_bgcolor='#0a0a0f',
        font=dict(family='Courier New'),
    )

    return fig


def render_radar_chart(factor_scores: List[FactorScore]) -> go.Figure:
    """渲染雷达图 - 赛博朋克风格"""
    labels = [f.name_cn for f in factor_scores]
    values = [f.score for f in factor_scores]

    fig = go.Figure()

    # 主雷达区域
    fig.add_trace(go.Scatterpolar(
        r=values + [values[0]],
        theta=labels + [labels[0]],
        fill='toself',
        fillcolor=f'rgba(0, 255, 255, 0.2)',
        line=dict(color=CYBER_COLORS['cyan'], width=2),
        name='因子得分',
        hovertemplate='%{theta}: %{r:.1f}<extra></extra>'
    ))

    # 发光层
    fig.add_trace(go.Scatterpolar(
        r=values + [values[0]],
        theta=labels + [labels[0]],
        fill='toself',
        fillcolor=f'rgba(255, 0, 255, 0.1)',
        line=dict(color=CYBER_COLORS['pink'], width=1),
        showlegend=False,
        hoverinfo='skip'
    ))

    # 参考线
    for level in [25, 50, 75, 100]:
        fig.add_trace(go.Scatterpolar(
            r=[level] * (len(labels) + 1),
            theta=labels + [labels[0]],
            mode='lines',
            line=dict(color='#333', width=1, dash='dot'),
            showlegend=False,
            hoverinfo='skip'
        ))

    fig.update_polars(
        radialaxis=dict(
            range=[0, 100],
            tickvals=[25, 50, 75, 100],
            ticktext=['25', '50', '75', '100'],
            tickfont=dict(color='#666'),
            gridcolor='#222',
        ),
        angularaxis=dict(
            tickfont=dict(color=CYBER_COLORS['cyan'], size=12),
            linecolor=CYBER_COLORS['cyan'],
        ),
        bgcolor='rgba(10, 10, 15, 0.8)'
    )

    fig.update_layout(
        height=300,
        margin=dict(l=60, r=60, t=40, b=40),
        paper_bgcolor='rgba(10, 10, 15, 0.8)',
        plot_bgcolor='rgba(10, 10, 15, 0.8)',
        font=dict(family='Courier New'),
        showlegend=False
    )

    return fig


def render_factor_bars(factor_scores: List[FactorScore]) -> go.Figure:
    """渲染因子得分柱状图 - 赛博朋克风格"""
    fig = go.Figure()

    colors = []
    for f in factor_scores:
        if f.level == ScoreLevel.EXCELLENT:
            colors.append(CYBER_COLORS['green'])
        elif f.level == ScoreLevel.GOOD:
            colors.append('#8BC34A')
        elif f.level == ScoreLevel.FAIR:
            colors.append(CYBER_COLORS['yellow'])
        elif f.level == ScoreLevel.POOR:
            colors.append(CYBER_COLORS['orange'])
        else:
            colors.append(CYBER_COLORS['red'])

    # 主柱子
    fig.add_trace(go.Bar(
        x=[f.name_cn for f in factor_scores],
        y=[f.score for f in factor_scores],
        marker=dict(
            color=colors,
            line=dict(color=colors, width=2)
        ),
        text=[f"{f.score:.1f}" for f in factor_scores],
        textposition='outside',
        textfont=dict(color=colors, family='Courier New', size=12),
        hovertemplate='%{x}: %{y:.1f}<extra></extra>'
    ))

    fig.update_layout(
        height=320,
        margin=dict(l=40, r=40, t=30, b=80),
        paper_bgcolor='rgba(10, 10, 15, 0.8)',
        plot_bgcolor='rgba(10, 10, 15, 0.8)',
        font=dict(family='Courier New', color='#ccc'),
        xaxis=dict(
            title=None,
            tickfont=dict(color=CYBER_COLORS['cyan'], size=11),
            gridcolor='#222',
            linecolor=CYBER_COLORS['cyan'],
        ),
        yaxis=dict(
            range=[0, 115],
            tickfont=dict(color='#666'),
            gridcolor='#222',
            linecolor='#333',
        ),
        showlegend=False
    )

    return fig


def render_strategy_card(decision: StrategyDecision):
    """渲染策略卡片 - 赛博朋克风格"""
    # 信号颜色
    if decision.signal == Signal.HEAVY_POSITION:
        signal_color = CYBER_COLORS['green']
        bg_color = "rgba(0, 255, 136, 0.1)"
    elif decision.signal == Signal.LIGHT_POSITION:
        signal_color = '#8BC34A'
        bg_color = "rgba(139, 195, 74, 0.1)"
    elif decision.signal == Signal.WATCH:
        signal_color = CYBER_COLORS['yellow']
        bg_color = "rgba(255, 255, 0, 0.1)"
    elif decision.signal == Signal.EMPTY:
        signal_color = CYBER_COLORS['orange']
        bg_color = "rgba(255, 153, 0, 0.1)"
    else:
        signal_color = CYBER_COLORS['red']
        bg_color = "rgba(255, 51, 102, 0.1)"

    col1, col2 = st.columns([1, 2])

    with col1:
        st.markdown(f"""
        <div style="
            background: {bg_color};
            padding: 20px;
            border-radius: 10px;
            border: 2px solid {signal_color};
            text-align: center;
            box-shadow: 0 0 20px {signal_color}40;
        ">
            <h2 style="
                color: {signal_color};
                margin: 0;
                font-family: 'Courier New', monospace;
                text-shadow: 0 0 10px {signal_color};
            ">{decision.signal.value}</h2>
            <p style="
                font-size: 28px;
                margin: 15px 0;
                font-weight: bold;
                color: {signal_color};
                font-family: 'Courier New', monospace;
                text-shadow: 0 0 10px {signal_color};
            ">{decision.position_text}</p>
            <p style="color: #666; margin: 0; font-family: 'Courier New', monospace; font-size: 0.8rem;">建议仓位</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <p style="
            text-align: center;
            color: {CYBER_COLORS['cyan']};
            font-family: 'Courier New', monospace;
            font-size: 1.2rem;
        ">信心度: <span style="color: {signal_color}; text-shadow: 0 0 10px {signal_color};">{decision.confidence:.0%}</span></p>
        """, unsafe_allow_html=True)

    with col2:
        if decision.key_factors:
            st.markdown(f"""
            <p style="
                color: {CYBER_COLORS['pink']};
                font-family: 'Courier New', monospace;
                border-left: 3px solid {CYBER_COLORS['pink']};
                padding-left: 10px;
                margin-bottom: 10px;
            ">关键因子</p>
            """, unsafe_allow_html=True)
            for factor in decision.key_factors:
                st.markdown(f"""
                <span style="
                    color: #888;
                    font-family: 'Courier New', monospace;
                    font-size: 0.9rem;
                ">▸</span> <span style="color: #ccc; font-family: 'Courier New', monospace; font-size: 0.9rem;">{factor}</span><br>
                """, unsafe_allow_html=True)


def render_limit_stats_table(limit_stats) -> pd.DataFrame:
    """渲染涨跌停统计表格"""
    ratio_str = '∞' if limit_stats.ratio == float('inf') else f"{limit_stats.ratio:.2f}"
    data = {
        '指标': ['涨停数量', '跌停数量', '涨停/跌停比', '市场情绪'],
        '数值': [
            str(limit_stats.up_count),
            str(limit_stats.down_count),
            ratio_str,
            limit_stats.sentiment
        ]
    }
    return pd.DataFrame(data)


def render_index_table(indices) -> pd.DataFrame:
    """渲染指数表格"""
    if not indices:
        return pd.DataFrame()

    data = {
        '指数名称': [idx.name for idx in indices],
        '收盘价': [f"{idx.close:.2f}" for idx in indices],
        '涨跌幅': [f"{idx.change_pct:+.2f}%" for idx in indices],
        '状态': ['↑' if idx.change_pct > 0 else '↓' if idx.change_pct < 0 else '→' for idx in indices]
    }
    return pd.DataFrame(data)


def render_index_chart(indices) -> go.Figure:
    """渲染指数对比图 - 赛博朋克风格"""
    if not indices:
        return go.Figure()

    fig = go.Figure()

    colors = [CYBER_COLORS['cyan'], CYBER_COLORS['pink'], CYBER_COLORS['yellow'], CYBER_COLORS['orange'], CYBER_COLORS['green']]

    for i, idx in enumerate(indices):
        color = colors[i % len(colors)]
        change_color = CYBER_COLORS['green'] if idx.change_pct >= 0 else CYBER_COLORS['red']

        fig.add_trace(go.Bar(
            x=[idx.name],
            y=[idx.change_pct],
            marker_color=change_color,
            marker_line_color=change_color,
            marker_line_width=2,
            text=f"{idx.change_pct:+.2f}%",
            textposition='outside',
            textfont=dict(color=change_color, family='Courier New', size=12),
            name=idx.name,
            hovertemplate=f"{idx.name}<br>涨跌幅: %{{y:+.2f}}%<extra></extra>"
        ))

    fig.update_layout(
        height=280,
        margin=dict(l=40, r=40, t=30, b=60),
        paper_bgcolor='rgba(10, 10, 15, 0.8)',
        plot_bgcolor='rgba(10, 10, 15, 0.8)',
        font=dict(family='Courier New', color='#ccc'),
        xaxis=dict(
            tickfont=dict(color=CYBER_COLORS['cyan'], size=11),
            gridcolor='#222',
            linecolor=CYBER_COLORS['cyan'],
        ),
        yaxis=dict(
            title=dict(text='涨跌幅 (%)', font=dict(color='#666')),
            tickfont=dict(color='#666'),
            gridcolor='#222',
            zeroline=True,
            zerolinecolor='#444',
        ),
        showlegend=False,
        hovermode='x unified'
    )

    return fig


def render_sector_heatmap(sectors) -> go.Figure:
    """渲染板块热力图 - 赛博朋克风格"""
    if not sectors:
        return go.Figure()

    sector_names = [s.name for s in sectors]
    changes = [s.change_pct for s in sectors]

    fig = go.Figure(data=go.Heatmap(
        z=[changes],
        x=sector_names,
        y=['涨跌幅'],
        colorscale=[
            [0, CYBER_COLORS['red']],
            [0.5, '#1a1a2e'],
            [1, CYBER_COLORS['green']]
        ],
        text=[[f"{c:.2f}%" for c in changes]],
        texttemplate="%{text}",
        textfont={"size": 11, "color": "#fff", "family": "Courier New"},
        showscale=False
    ))

    fig.update_layout(
        height=120,
        margin=dict(l=40, r=40, t=30, b=40),
        paper_bgcolor='rgba(10, 10, 15, 0.8)',
        plot_bgcolor='rgba(10, 10, 15, 0.8)',
        font=dict(family='Courier New'),
        xaxis=dict(
            tickangle=45,
            tickfont=dict(color=CYBER_COLORS['cyan'], size=10),
            gridcolor='#222',
        ),
        yaxis=dict(showticklabels=False, gridcolor='rgba(10, 10, 15, 0.8)'),
    )

    return fig


def render_kline_chart(df: pd.DataFrame, stock_name: str = "") -> go.Figure:
    """渲染K线图和成交量 - 同花顺风格"""
    if df.empty:
        return go.Figure()

    # 确保数据按日期排序
    df = df.sort_values('trade_date').reset_index(drop=True)

    # 转换日期为datetime格式，保持连续性
    if df['trade_date'].dtype == 'int64' or df['trade_date'].dtype == 'object':
        df['trade_date'] = pd.to_datetime(df['trade_date'].astype(str), format='%Y%m%d')

    # 计算颜色
    INCREASING_COLOR = '#E74C3C'  # 红色（上涨）
    DECREASING_COLOR = '#2ECC71'   # 绿色（下跌）

    colors = [INCREASING_COLOR if row['close'] >= row['open'] else DECREASING_COLOR
              for _, row in df.iterrows()]

    # 创建子图
    fig = make_subplots(
        rows=2, cols=1,
        shared_xaxes=True,
        vertical_spacing=0.08,
        row_heights=[0.75, 0.25],
        subplot_titles=('', '')
    )

    # K线 - 同花顺风格
    fig.add_trace(go.Candlestick(
        x=df['trade_date'],
        open=df['open'],
        high=df['high'],
        low=df['low'],
        close=df['close'],
        name='',
        increasing_line_color=INCREASING_COLOR,
        decreasing_line_color=DECREASING_COLOR,
        increasing_fillcolor=INCREASING_COLOR,
        decreasing_fillcolor=DECREASING_COLOR,
        hoverinfo='text',
        text=[f"O:{row['open']:.2f} H:{row['high']:.2f} L:{row['low']:.2f} C:{row['close']:.2f}"
              for _, row in df.iterrows()]
    ), row=1, col=1)

    # MA5
    fig.add_trace(go.Scatter(
        x=df['trade_date'], y=df['ma5'],
        mode='lines', name='MA5',
        line=dict(color='#F39C12', width=1.5),
        hoverinfo='skip'
    ), row=1, col=1)

    # MA10
    fig.add_trace(go.Scatter(
        x=df['trade_date'], y=df['ma10'],
        mode='lines', name='MA10',
        line=dict(color='#3498DB', width=1.5),
        hoverinfo='skip'
    ), row=1, col=1)

    # MA20
    fig.add_trace(go.Scatter(
        x=df['trade_date'], y=df['ma20'],
        mode='lines', name='MA20',
        line=dict(color='#9B59B6', width=1.5),
        hoverinfo='skip'
    ), row=1, col=1)

    # 成交量
    fig.add_trace(go.Bar(
        x=df['trade_date'],
        y=df['vol'],
        name='成交量',
        marker_color=colors,
        marker_line_width=0,
        hovertemplate='成交量: %{y:,.0f}<extra></extra>'
    ), row=2, col=1)

    # 更新布局
    fig.update_layout(
        height=500,
        margin=dict(l=50, r=20, t=40, b=60),
        paper_bgcolor='#0a0a0f',
        plot_bgcolor='#0a0a0f',
        font=dict(family='Courier New', color='#ccc', size=10),
        xaxis=dict(
            tickfont=dict(color='#888', size=9),
            gridcolor='#1a1a2e',
            linecolor='#333',
            rangeslider=dict(visible=False),
            showgrid=True,
            tickangle=45,
            type='date',
            tickformat='%m/%d',
        ),
        yaxis=dict(
            tickfont=dict(color='#888', size=9),
            gridcolor='#1a1a2e',
            linecolor='#333',
            showgrid=True,
            zeroline=False,
            domain=[0.25, 1],
        ),
        yaxis2=dict(
            tickfont=dict(color='#888', size=9),
            gridcolor='#1a1a2e',
            linecolor='#333',
            showgrid=True,
            zeroline=False,
            domain=[0, 0.2],
        ),
        legend=dict(
            orientation='h',
            yanchor='top',
            y=1.02,
            xanchor='right',
            x=1,
            font=dict(color='#888', size=10),
            bgcolor='rgba(0,0,0,0)'
        ),
        hovermode='x unified',
        showlegend=True,
        barmode='overlay',
    )

    # 添加标题
    if stock_name:
        fig.update_layout(
            title=dict(
                text=f"<b>{stock_name}</b>",
                font=dict(color='#00ffff', size=14, family='Courier New'),
                x=0.5,
                xanchor='center'
            )
        )

    return fig