"""数据模型模块"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field


class ScoreLevel(Enum):
    """评分等级"""
    EXCELLENT = "优秀"      # 80-100
    GOOD = "良好"           # 60-80
    FAIR = "一般"           # 40-60
    POOR = "较差"           # 20-40
    VERY_POOR = "极差"      # 0-20


class Signal(Enum):
    """交易信号"""
    HEAVY_POSITION = "重仓"       # 60-80%
    LIGHT_POSITION = "轻仓"       # 30-50%
    WATCH = "观望"               # 10-20%
    EMPTY = "空仓"               # 0-10%
    CLEAR = "清仓"               # 0%


@dataclass
class FactorScore:
    """因子得分"""
    name: str                    # 因子名称
    name_cn: str                 # 中文名称
    score: float                 # 得分 0-100
    weight: float                # 权重
    raw_value: Any               # 原始数据
    level: ScoreLevel
    diagnosis: str = ""          # 诊断信息

    @property
    def weighted_score(self) -> float:
        """加权得分"""
        return self.score * self.weight


@dataclass
class MarketScore:
    """市场评分"""
    trade_date: str
    total_score: float           # 总分 0-100
    level: ScoreLevel

    # 各因子得分
    limit_up_down_score: FactorScore
    turnover_score: FactorScore
    sector_concentration_score: FactorScore
    index_resonance_score: FactorScore
    market_breadth_score: FactorScore

    diagnosis: Dict[str, str] = field(default_factory=dict)
    timestamp: datetime = field(default_factory=datetime.now)

    @property
    def factor_scores(self) -> List[FactorScore]:
        """所有因子得分列表"""
        return [
            self.limit_up_down_score,
            self.turnover_score,
            self.sector_concentration_score,
            self.index_resonance_score,
            self.market_breadth_score
        ]

    @property
    def key_factors(self) -> List[str]:
        """关键因子（得分最高的3个）"""
        sorted_factors = sorted(
            self.factor_scores,
            key=lambda x: x.score,
            reverse=True
        )
        return [f.name_cn for f in sorted_factors[:3]]

    @property
    def warnings(self) -> List[str]:
        """警告信息（得分最低的因子）"""
        sorted_factors = sorted(
            self.factor_scores,
            key=lambda x: x.score
        )
        return [f.diagnosis for f in sorted_factors[:2] if f.diagnosis]


@dataclass
class SectorData:
    """板块数据"""
    code: str
    name: str
    change_pct: float            # 涨跌幅
    turnover: float             # 成交额(万元)
    leading_stocks: List[str] = field(default_factory=list)
    heat_score: float = 0.0     # 热度评分


@dataclass
class SectorAnalysis:
    """板块分析"""
    trade_date: str
    sectors: List[SectorData]
    rotation_speed: float = 0.0  # 轮动速度
    main_sectors: List[str] = field(default_factory=list)  # 主线板块
    emerging_sectors: List[str] = field(default_factory=list)  # 新兴板块
    fading_sectors: List[str] = field(default_factory=list)  # 衰退板块
    concentration: float = 0.0   # 主线集中度


@dataclass
class IndexData:
    """指数数据"""
    ts_code: str
    name: str
    close: float
    change_pct: float
    volume: float
    amount: float
    trade_date: str


@dataclass
class IndexAnalysis:
    """指数分析"""
    indices: List[IndexData]
    resonance_score: float = 0.0  # 共振得分
    up_count: int = 0            # 上涨指数数量
    down_count: int = 0          # 下跌指数数量

    @property
    def trend(self) -> str:
        """趋势判断"""
        if self.up_count >= len(self.indices) * 0.8:
            return "强势"
        elif self.up_count >= len(self.indices) * 0.5:
            return "偏强"
        elif self.down_count >= len(self.indices) * 0.8:
            return "弱势"
        elif self.down_count >= len(self.indices) * 0.5:
            return "偏弱"
        else:
            return "分化"


@dataclass
class LimitStats:
    """涨跌停统计"""
    trade_date: str
    up_count: int                # 涨停数量
    down_count: int              # 跌停数量
    limit_up_list: List[str] = field(default_factory=list)  # 涨停股列表
    limit_down_list: List[str] = field(default_factory=list)  # 跌停股列表

    @property
    def ratio(self) -> float:
        """涨停/跌停比"""
        if self.down_count == 0:
            return float('inf') if self.up_count > 0 else 0
        return self.up_count / self.down_count

    @property
    def sentiment(self) -> str:
        """情绪判断"""
        if self.up_count >= 100 and self.down_count <= 5:
            return "极强"
        elif self.up_count >= 50 and self.down_count <= 10:
            return "强势"
        elif self.up_count >= 20 and self.down_count <= 20:
            return "偏强"
        elif self.down_count >= 50 and self.up_count <= 10:
            return "极弱"
        elif self.down_count >= 20 and self.up_count <= 10:
            return "弱势"
        else:
            return "中性"


@dataclass
class StrategyDecision:
    """策略决策"""
    signal: Signal
    position_range: tuple        # 仓位范围 (min%, max%)
    confidence: float            # 信心度 0-1
    key_factors: List[str]
    warnings: List[str]
    market_score: MarketScore
    sector_analysis: SectorAnalysis
    timestamp: datetime = field(default_factory=datetime.now)

    @property
    def position_text(self) -> str:
        """仓位文字描述"""
        min_pct, max_pct = self.position_range
        if min_pct == max_pct:
            return f"{min_pct}%"
        return f"{min_pct}-{max_pct}%"

    @property
    def summary(self) -> str:
        """决策摘要"""
        return f"{self.signal.value} | 建议仓位: {self.position_text} | 信心度: {self.confidence:.0%}"


@dataclass
class MarketDataBundle:
    """市场数据打包"""
    trade_date: str
    limit_stats: LimitStats
    index_analysis: IndexAnalysis
    sector_analysis: SectorAnalysis
    turnover: float              # 总成交额
    prev_turnover: float         # 昨日成交额
    advance_decline_ratio: float # 上涨/下跌家数比
    timestamp: datetime = field(default_factory=datetime.now)

    @property
    def turnover_change(self) -> float:
        """成交额环比变化"""
        if self.prev_turnover == 0:
            return 0
        return (self.turnover - self.prev_turnover) / self.prev_turnover * 100
