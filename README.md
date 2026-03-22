# 市场数据概览 | NEURAL MARKETS

基于 Streamlit 的 A 股市场数据分析仪表盘。

## 功能介绍

### 1. 市场概览
- 实时综合评分（0-100分）
- 市场情绪分析
- 成交额追踪
- 策略信号展示

### 2. 因子分析
五大核心评分因子：
- **涨跌停因子** - 涨跌停数量及比值
- **成交额因子** - 成交额量级分析
- **指数共振因子** - 主要指数协同性
- **市场广度因子** - 涨跌家数比
- **板块集中度因子** - 热点板块集中程度

### 3. 涨跌停统计
- 实时涨跌停数量
- 涨跌停股票列表（前10名）
- 市场情绪指标

### 4. 策略决策
- 仓位建议（空仓/轻仓/观望/重仓）
- 信心度计算
- 关键因子分析
- 风险提示

### 5. 超跌反弹筛选（仅示例，非有效因子）
- 前一天跌幅 >=7% 的股票
- 当天低开缩量
- 个股 K 线图（MA5/10/20）

## 技术栈

- **前端框架**: Streamlit
- **图表库**: Plotly
- **数据源**: Tushare API

## 项目结构

```
market_overview/
├── app/
│   ├── main.py              # Streamlit 主应用
│   └── components/
│       └── charts.py        # Plotly 图表组件
├── core/
│   ├── score/
│   │   ├── calculator.py    # 评分计算引擎
│   │   └── factors/         # 各因子计算模块
│   └── strategy/
│       └── decision_engine.py # 策略决策引擎
├── data/
│   ├── models/
│   │   └── market_data.py   # 数据模型
│   └── sources/
│       └── tushare_client.py # Tushare API 封装
├── utils/
│   └── logger.py            # 日志工具
├── .env                     # 环境变量
└── requirements.txt         # 依赖列表
```

## 快速开始

1. 安装依赖：
```bash
pip install -r requirements.txt
```

2. 配置 Tushare Token（在 `.env` 文件中）：
```
TUSHARE_TOKEN=你的token
```

3. 运行应用：
```bash
python -m streamlit run app/main.py
```

## 待开发功能

- [ ] 历史评分追踪与趋势图表
- [ ] 板块热力图（接入真实板块数据）
- [ ] 股票搜索与个股分析页面
- [ ] 更多技术指标（MACD、KDJ、布林带）
- [ ] 持仓追踪功能
- [ ] 新闻/舆情数据接入
- [ ] 邮件/钉钉预警通知
- [ ] 移动端响应式布局优化
- [ ] 主题切换（深色/浅色）