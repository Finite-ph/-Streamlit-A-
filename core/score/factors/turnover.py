"""成交额因子"""
from data.models.market_data import FactorScore, ScoreLevel
from utils.logger import get_logger

logger = get_logger(__name__)


def calculate_turnover_factor(turnover: float, prev_turnover: float) -> FactorScore:
    """
    计算成交额因子得分

    评分规则（满分100）：
    1. 绝对规模得分 (满分50) - 成交额规模
    2. 环比变化得分 (满分50) - 与昨日相比的变化

    turnover: 今日成交额(亿元)
    prev_turnover: 昨日成交额(亿元)
    """
    # 1. 绝对规模得分 (满分50)
    # 假设万亿级别成交额为满分
    if turnover >= 15000:  # 1.5万亿以上
        abs_score = 50
    elif turnover >= 12000:  # 1.2万亿以上
        abs_score = 40 + (turnover - 12000) / 3000 * 10
    elif turnover >= 8000:  # 8000亿以上
        abs_score = 30 + (turnover - 8000) / 4000 * 10
    elif turnover >= 5000:  # 5000亿以上
        abs_score = 20 + (turnover - 5000) / 3000 * 10
    elif turnover >= 3000:  # 3000亿以上
        abs_score = 10 + (turnover - 3000) / 2000 * 10
    else:
        abs_score = max(0, turnover / 3000 * 10)

    # 2. 环比变化得分 (满分50)
    if prev_turnover == 0:
        change_score = 25
    else:
        change_pct = (turnover - prev_turnover) / prev_turnover * 100
        if change_pct >= 30:  # 增长30%以上
            change_score = 50
        elif change_pct >= 20:
            change_score = 42 + (change_pct - 20) / 10 * 8
        elif change_pct >= 10:
            change_score = 35 + (change_pct - 10) / 10 * 7
        elif change_pct >= 0:
            change_score = 30 + change_pct / 10 * 5
        elif change_pct >= -10:
            change_score = 20 + (change_pct + 10) / 10 * 10
        elif change_pct >= -20:
            change_score = 10 + (change_pct + 20) / 10 * 10
        else:
            change_score = max(0, 30 + change_pct / 10 * 10)

    total_score = abs_score + change_score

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
    if turnover < 5000:
        diagnosis = "市场成交额偏低，交投不活跃"
    elif prev_turnover > 0:
        change_pct = (turnover - prev_turnover) / prev_turnover * 100
        if change_pct < -20:
            diagnosis = f"成交额大幅萎缩({change_pct:.1f}%)，市场活跃度下降"

    return FactorScore(
        name="turnover",
        name_cn="成交额",
        score=min(100, total_score),
        weight=0.20,
        raw_value={
            "turnover": turnover,
            "prev_turnover": prev_turnover,
            "change_pct": (turnover - prev_turnover) / prev_turnover * 100 if prev_turnover > 0 else 0
        },
        level=level,
        diagnosis=diagnosis
    )
