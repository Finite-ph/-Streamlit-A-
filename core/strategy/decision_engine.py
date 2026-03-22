"""策略决策引擎"""
from typing import Tuple, List
from data.models.market_data import (
    MarketScore, SectorAnalysis, StrategyDecision, Signal, ScoreLevel
)
from utils.logger import get_logger

logger = get_logger(__name__)


class DecisionEngine:
    """策略决策引擎"""

    def __init__(self):
        """初始化决策引擎"""
        # 决策矩阵配置
        self.decision_matrix = {
            'excellent': {
                'score_range': (80, 100),
                'condition': '结构清晰',
                'signal': Signal.HEAVY_POSITION,
                'position_range': (60, 80),
                'min_confidence': 0.7,
            },
            'good': {
                'score_range': (60, 80),
                'condition': '有主线',
                'signal': Signal.LIGHT_POSITION,
                'position_range': (30, 50),
                'min_confidence': 0.6,
            },
            'fair': {
                'score_range': (40, 60),
                'condition': '轮动较快',
                'signal': Signal.WATCH,
                'position_range': (10, 20),
                'min_confidence': 0.5,
            },
            'poor': {
                'score_range': (20, 40),
                'condition': '无主线',
                'signal': Signal.EMPTY,
                'position_range': (0, 10),
                'min_confidence': 0.4,
            },
            'very_poor': {
                'score_range': (0, 20),
                'condition': '极端风险',
                'signal': Signal.CLEAR,
                'position_range': (0, 0),
                'min_confidence': 0.3,
            },
        }

    def make_decision(
        self,
        market_score: MarketScore,
        sector_analysis: SectorAnalysis = None
    ) -> StrategyDecision:
        """
        做出策略决策

        Args:
            market_score: 市场评分
            sector_analysis: 板块分析（可选）

        Returns:
            StrategyDecision: 策略决策
        """
        logger.info(f"Making decision for market score: {market_score.total_score}")

        # 获取评分对应的决策配置
        decision_config = self._get_decision_config(market_score.total_score)

        # 计算信心度
        confidence = self._calculate_confidence(
            market_score, sector_analysis, decision_config
        )

        # 获取关键因子
        key_factors = self._get_key_factors(market_score)

        # 获取警告信息
        warnings = self._get_warnings(market_score, sector_analysis)

        # 如果有板块分析，调整仓位
        position_range = self._adjust_position_by_sector(
            decision_config['position_range'],
            market_score,
            sector_analysis
        )

        decision = StrategyDecision(
            signal=decision_config['signal'],
            position_range=position_range,
            confidence=confidence,
            key_factors=key_factors,
            warnings=warnings,
            market_score=market_score,
            sector_analysis=sector_analysis
        )

        logger.info(f"Decision made: {decision.summary}")
        return decision

    def _get_decision_config(self, score: float) -> dict:
        """根据评分获取决策配置"""
        if score >= 80:
            return self.decision_matrix['excellent']
        elif score >= 60:
            return self.decision_matrix['good']
        elif score >= 40:
            return self.decision_matrix['fair']
        elif score >= 20:
            return self.decision_matrix['poor']
        else:
            return self.decision_matrix['very_poor']

    def _calculate_confidence(
        self,
        market_score: MarketScore,
        sector_analysis: SectorAnalysis,
        decision_config: dict
    ) -> float:
        """
        计算决策信心度

        基于以下因素：
        1. 评分与决策区间的匹配度
        2. 各因子的一致性
        3. 板块分析的配合程度
        """
        score = market_score.total_score
        min_score, max_score = decision_config['score_range']

        # 基础信心度（评分在区间中心最高）
        mid_score = (min_score + max_score) / 2
        score_alignment = 1 - abs(score - mid_score) / (max_score - min_score)

        # 因子一致性（各因子方向是否一致）
        factor_scores = [f.score for f in market_score.factor_scores]
        avg_factor_score = sum(factor_scores) / len(factor_scores)
        factor_variance = sum((s - avg_factor_score) ** 2 for s in factor_scores) / len(factor_scores)
        factor_consistency = 1 - min(1, factor_variance / 1000)  # 归一化

        # 板块配合度
        sector_cooperation = 1.0
        if sector_analysis:
            # 如果有主线且评分高，配合度高
            if market_score.total_score >= 60 and sector_analysis.main_sectors:
                sector_cooperation = 0.9
            elif market_score.total_score < 40 and not sector_analysis.main_sectors:
                sector_cooperation = 0.9
            else:
                sector_cooperation = 0.7

        # 综合信心度
        confidence = (
            score_alignment * 0.4 +
            factor_consistency * 0.3 +
            sector_cooperation * 0.3
        )

        # 应用最小信心度
        confidence = max(confidence, decision_config['min_confidence'])

        return round(confidence, 2)

    def _get_key_factors(self, market_score: MarketScore) -> List[str]:
        """获取关键因子"""
        # 得分最高的3个因子
        sorted_factors = sorted(
            market_score.factor_scores,
            key=lambda x: x.score,
            reverse=True
        )

        key_factors = []
        for f in sorted_factors[:3]:
            if f.diagnosis:
                key_factors.append(f"{f.name_cn}: {f.diagnosis}")
            else:
                key_factors.append(f"{f.name_cn}: {f.score:.1f}分")

        return key_factors

    def _get_warnings(
        self,
        market_score: MarketScore,
        sector_analysis: SectorAnalysis
    ) -> List[str]:
        """获取警告信息"""
        warnings = []

        # 评分过低警告
        if market_score.total_score < 40:
            warnings.append("市场整体偏弱，建议控制仓位")

        # 跌停过多警告
        if market_score.limit_up_down_score.raw_value.get('down_count', 0) > 20:
            warnings.append("跌停数量过多，市场情绪较差")

        # 成交低迷警告
        if market_score.turnover_score.raw_value.get('turnover', 0) < 5000:
            warnings.append("市场成交低迷，观望为主")

        # 板块轮动过快警告
        if sector_analysis and sector_analysis.rotation_speed > 0.7:
            warnings.append("板块轮动过快，热点难以持续")

        # 无主线警告
        if sector_analysis and not sector_analysis.main_sectors:
            warnings.append("市场无明确主线方向")

        return warnings

    def _adjust_position_by_sector(
        self,
        base_range: Tuple[int, int],
        market_score: MarketScore,
        sector_analysis: SectorAnalysis
    ) -> Tuple[int, int]:
        """
        根据板块分析调整仓位

        Returns:
            (min_position, max_position)
        """
        min_pos, max_pos = base_range

        if sector_analysis is None:
            return base_range

        # 如果有明确主线，可以适当提高仓位上限
        if len(sector_analysis.main_sectors) >= 2:
            max_pos = min(100, max_pos + 10)

        # 如果板块轮动过快，降低仓位
        if sector_analysis.rotation_speed > 0.6:
            min_pos = max(0, min_pos - 5)
            max_pos = max(0, max_pos - 10)

        # 如果新兴板块出现且主线明确，可以提高仓位
        if len(sector_analysis.emerging_sectors) > 0 and len(sector_analysis.main_sectors) >= 1:
            max_pos = min(100, max_pos + 5)

        # 如果衰退板块过多，降低仓位
        if len(sector_analysis.fading_sectors) > 3:
            min_pos = max(0, min_pos - 5)

        return (max(0, min_pos), max(0, max_pos))
