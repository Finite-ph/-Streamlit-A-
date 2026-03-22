"""市场广度因子"""
from data.models.market_data import FactorScore, ScoreLevel
from utils.logger import get_logger

logger = get_logger(__name__)


def calculate_market_breadth_factor(advance_decline_ratio: float) -> FactorScore:
    """
    计算市场广度因子得分

    评分规则（满分100）：
    基于上涨/下跌家数比来评分

    advance_decline_ratio: 上涨家数/下跌家数
    """
    # 处理边界情况
    if advance_decline_ratio == float('inf'):
        # 所有股票上涨
        breadth_score = 100
    elif advance_decline_ratio <= 0:
        # 所有股票下跌
        breadth_score = 0
    else:
        # 使用对数刻度来平滑差异
        import math
        log_ratio = math.log(advance_decline_ratio + 0.1)

        if log_ratio >= 1.5:  # ratio > 3.5
            breadth_score = 90 + min(10, (log_ratio - 1.5) * 10)
        elif log_ratio >= 0.5:  # ratio > 1.65
            breadth_score = 70 + (log_ratio - 0.5) / 1.0 * 20
        elif log_ratio >= 0:  # ratio > 1
            breadth_score = 50 + log_ratio / 0.5 * 20
        elif log_ratio >= -0.5:  # ratio > 0.6
            breadth_score = 30 + (log_ratio + 0.5) / 0.5 * 20
        elif log_ratio >= -1.0:  # ratio > 0.3
            breadth_score = 10 + (log_ratio + 1.0) / 0.5 * 20
        else:
            breadth_score = max(0, 10 + log_ratio * 10)

    total_score = breadth_score

    # 判断等级
    if total_score >= 80:
        level = ScoreLevel.EXCELLENT
    elif total_score >= 60:
        level = ScoreLevel.GOOD
    elif total_score >= 40:
        level = ScoreLevel.FAIR
    elif total_score >= 20:
        level = ScoreLevel.POOR
    else:
        level = ScoreLevel.VERY_POOR

    # 诊断信息
    diagnosis = ""
    if advance_decline_ratio == float('inf'):
        diagnosis = "全面上涨，无一股下跌"
    elif advance_decline_ratio >= 3:
        diagnosis = "市场普涨，上涨家数远超下跌家数"
    elif advance_decline_ratio >= 1.5:
        diagnosis = "多方占优"
    elif advance_decline_ratio >= 0.8:
        diagnosis = "多空相对均衡"
    elif advance_decline_ratio >= 0.3:
        diagnosis = "空方占优"
    elif advance_decline_ratio > 0:
        diagnosis = "市场普跌，下跌家数远超上涨家数"
    else:
        diagnosis = "全面下跌，无一股上涨"

    return FactorScore(
        name="market_breadth",
        name_cn="市场广度",
        score=min(100, max(0, total_score)),
        weight=0.15,
        raw_value={
            "advance_decline_ratio": advance_decline_ratio if advance_decline_ratio != float('inf') else "∞"
        },
        level=level,
        diagnosis=diagnosis
    )
