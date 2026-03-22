"""涨跌停因子"""
from data.models.market_data import LimitStats, FactorScore, ScoreLevel
from utils.logger import get_logger

logger = get_logger(__name__)


def calculate_limit_up_down_factor(limit_stats: LimitStats) -> FactorScore:
    """
    计算涨跌停因子得分

    评分规则（满分100）：
    1. 涨停数量得分 (满分35)
    2. 跌停数量得分 (满分35) - 跌停越少越好
    3. 涨停/跌停比得分 (满分30)
    """
    # 1. 涨停数量得分 (满分35)
    up_count = limit_stats.up_count
    if up_count >= 100:
        up_score = 35
    elif up_count >= 60:
        up_score = 25 + (up_count - 60) / 40 * 10
    elif up_count >= 30:
        up_score = 15 + (up_count - 30) / 30 * 10
    elif up_count >= 10:
        up_score = 5 + (up_count - 10) / 20 * 10
    else:
        up_score = max(0, up_count / 10 * 5)

    # 2. 跌停数量得分 (满分35) - 跌停越少越好
    down_count = limit_stats.down_count
    if down_count == 0:
        down_score = 35
    elif down_count <= 5:
        down_score = 30 + (5 - down_count) / 5 * 5
    elif down_count <= 15:
        down_score = 20 + (15 - down_count) / 10 * 10
    elif down_count <= 30:
        down_score = 10 + (30 - down_count) / 15 * 10
    else:
        down_score = max(0, 30 - (down_count - 30) / 20 * 10)

    # 3. 涨停/跌停比得分 (满分30)
    ratio = limit_stats.ratio
    if ratio == float('inf'):  # 无跌停
        ratio_score = 30
    elif ratio >= 10:
        ratio_score = 30
    elif ratio >= 5:
        ratio_score = 22 + (ratio - 5) / 5 * 8
    elif ratio >= 2:
        ratio_score = 14 + (ratio - 2) / 3 * 8
    elif ratio >= 1:
        ratio_score = 6 + (ratio - 1) * 8
    else:
        ratio_score = max(0, ratio * 6)

    total_score = up_score + down_score + ratio_score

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
    if limit_stats.up_count < 20:
        diagnosis = "涨停数量偏少，市场人气不足"
    elif limit_stats.down_count > 20:
        diagnosis = "跌停数量较多，跌停家数过多需警惕"
    elif limit_stats.ratio < 2:
        diagnosis = "多空力量偏弱"

    return FactorScore(
        name="limit_up_down",
        name_cn="涨跌停",
        score=min(100, total_score),
        weight=0.25,
        raw_value={
            "up_count": up_count,
            "down_count": down_count,
            "ratio": ratio if ratio != float('inf') else "∞"
        },
        level=level,
        diagnosis=diagnosis
    )
