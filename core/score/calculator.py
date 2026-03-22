"""评分计算器"""
from typing import Dict, Optional
from data.models.market_data import (
    MarketScore, MarketDataBundle, ScoreLevel,
    FactorScore, LimitStats, IndexAnalysis, SectorAnalysis
)
from core.score.factors import (
    calculate_limit_up_down_factor,
    calculate_turnover_factor,
    calculate_index_resonance_factor,
    calculate_market_breadth_factor,
    calculate_sector_concentration_factor
)
from utils.logger import get_logger

logger = get_logger(__name__)


class ScoreCalculator:
    """市场评分计算器"""

    def __init__(self, weights: Dict[str, float] = None):
        """
        初始化评分计算器

        weights: 各因子权重，默认为标准配置
        """
        self.default_weights = {
            'limit_up_down': 0.25,
            'turnover': 0.20,
            'sector_concentration': 0.20,
            'index_resonance': 0.20,
            'market_breadth': 0.15,
        }
        self.weights = weights or self.default_weights

    def calculate(self, market_data: MarketDataBundle) -> MarketScore:
        """
        计算市场综合评分

        Args:
            market_data: 市场数据包

        Returns:
            MarketScore: 市场评分对象
        """
        logger.info(f"Calculating market score for {market_data.trade_date}")

        # 计算各因子得分
        limit_score = self.calculate_factor('limit_up_down', market_data.limit_stats)
        turnover_score = self.calculate_factor_turnover(
            market_data.turnover, market_data.prev_turnover
        )
        resonance_score = self.calculate_factor('index_resonance', market_data.index_analysis)
        breadth_score = self.calculate_factor_breadth(market_data.advance_decline_ratio)
        concentration_score = self.calculate_factor('sector_concentration', market_data.sector_analysis)

        # 计算总分
        total_score = (
            limit_score.score * self.weights['limit_up_down'] +
            turnover_score.score * self.weights['turnover'] +
            resonance_score.score * self.weights['index_resonance'] +
            breadth_score.score * self.weights['market_breadth'] +
            concentration_score.score * self.weights['sector_concentration']
        )

        # 更新各因子权重
        limit_score.weight = self.weights['limit_up_down']
        turnover_score.weight = self.weights['turnover']
        resonance_score.weight = self.weights['index_resonance']
        breadth_score.weight = self.weights['market_breadth']
        concentration_score.weight = self.weights['sector_concentration']

        # 判断等级
        level = self._get_level(total_score)

        # 汇总诊断信息
        diagnosis = {
            'limit_up_down': limit_score.diagnosis,
            'turnover': turnover_score.diagnosis,
            'index_resonance': resonance_score.diagnosis,
            'market_breadth': breadth_score.diagnosis,
            'sector_concentration': concentration_score.diagnosis,
        }

        market_score = MarketScore(
            trade_date=market_data.trade_date,
            total_score=round(total_score, 2),
            level=level,
            limit_up_down_score=limit_score,
            turnover_score=turnover_score,
            sector_concentration_score=concentration_score,
            index_resonance_score=resonance_score,
            market_breadth_score=breadth_score,
            diagnosis=diagnosis
        )

        logger.info(f"Market score calculated: {total_score:.2f} ({level.value})")
        return market_score

    def calculate_factor(self, factor_name: str, data) -> FactorScore:
        """计算指定因子得分"""
        if factor_name == 'limit_up_down':
            return calculate_limit_up_down_factor(data)
        elif factor_name == 'index_resonance':
            return calculate_index_resonance_factor(data)
        elif factor_name == 'sector_concentration':
            return calculate_sector_concentration_factor(data)
        else:
            raise ValueError(f"Unknown factor: {factor_name}")

    def calculate_factor_turnover(self, turnover: float, prev_turnover: float) -> FactorScore:
        """计算成交额因子"""
        return calculate_turnover_factor(turnover, prev_turnover)

    def calculate_factor_breadth(self, advance_decline_ratio: float) -> FactorScore:
        """计算市场广度因子"""
        return calculate_market_breadth_factor(advance_decline_ratio)

    def get_factor_scores(self, market_data: MarketDataBundle) -> Dict[str, FactorScore]:
        """获取所有因子得分"""
        return {
            '涨跌停': self.calculate_factor('limit_up_down', market_data.limit_stats),
            '成交额': self.calculate_factor_turnover(
                market_data.turnover, market_data.prev_turnover
            ),
            '指数共振': self.calculate_factor('index_resonance', market_data.index_analysis),
            '市场广度': self.calculate_factor_breadth(market_data.advance_decline_ratio),
            '主线集中度': self.calculate_factor('sector_concentration', market_data.sector_analysis),
        }

    def _get_level(self, score: float) -> ScoreLevel:
        """根据分数判断等级"""
        if score >= 80:
            return ScoreLevel.EXCELLENT
        elif score >= 60:
            return ScoreLevel.GOOD
        elif score >= 40:
            return ScoreLevel.FAIR
        elif score >= 20:
            return ScoreLevel.POOR
        else:
            return ScoreLevel.VERY_POOR

    def update_weights(self, weights: Dict[str, float]) -> None:
        """更新因子权重"""
        # 验证权重和为1
        total = sum(weights.values())
        if abs(total - 1.0) > 0.01:
            logger.warning(f"Weights sum to {total}, normalizing to 1.0")
            weights = {k: v / total for k, v in weights.items()}

        self.weights.update(weights)
        logger.info(f"Weights updated: {self.weights}")
