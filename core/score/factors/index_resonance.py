"""指数共振因子"""
from data.models.market_data import IndexAnalysis, FactorScore, ScoreLevel
from utils.logger import get_logger

logger = get_logger(__name__)


def calculate_index_resonance_factor(index_analysis: IndexAnalysis) -> FactorScore:
    """
    计算指数共振因子得分

    评分规则（满分100）：
    1. 协同度得分 (满分40) - 各指数涨跌方向的一致性
    2. 幅度得分 (满分30) - 各指数涨跌幅度的接近程度
    3. 趋势得分 (满分30) - 整体趋势的强度
    """
    if not index_analysis.indices or len(index_analysis.indices) == 0:
        return FactorScore(
            name="index_resonance",
            name_cn="指数共振",
            score=50,
            weight=0.20,
            raw_value={},
            level=ScoreLevel.FAIR,
            diagnosis="无指数数据"
        )

    indices = index_analysis.indices
    n = len(indices)

    # 各指数涨跌方向
    up_count = index_analysis.up_count
    down_count = index_analysis.down_count
    down_ratio = down_count / n

    # 1. 协同度得分 (满分40)
    if up_count == n:  # 全涨
        synergy_score = 40
    elif down_count == n:  # 全跌
        synergy_score = 40
    elif down_ratio <= 0.2:  # 80%以上上涨
        synergy_score = 35 + (1 - down_ratio) * 5
    elif down_ratio <= 0.4:  # 60%以上上涨
        synergy_score = 28 + (0.6 - down_ratio) / 0.2 * 7
    elif down_ratio <= 0.6:  # 分化
        synergy_score = 20 + (0.6 - down_ratio) / 0.2 * 8
    else:  # 偏弱
        synergy_score = max(0, 20 - (down_ratio - 0.6) / 0.4 * 20)

    # 2. 幅度得分 (满分30) - 涨跌幅接近程度
    changes = [abs(idx.change_pct) for idx in indices]
    if not changes:
        amplitude_score = 15
    else:
        avg_change = sum(changes) / len(changes)
        if avg_change == 0:
            amplitude_score = 15
        else:
            # 计算变异系数，越小越好
            variance = sum((c - avg_change) ** 2 for c in changes) / len(changes)
            cv = (variance ** 0.5) / avg_change if avg_change > 0 else 0

            if cv <= 0.2:
                amplitude_score = 30
            elif cv <= 0.4:
                amplitude_score = 22 + (0.4 - cv) / 0.2 * 8
            elif cv <= 0.8:
                amplitude_score = 14 + (0.8 - cv) / 0.4 * 8
            else:
                amplitude_score = max(0, 14 - (cv - 0.8) / 0.2 * 14)

    # 3. 趋势得分 (满分30) - 整体趋势强度
    avg_change_pct = sum(idx.change_pct for idx in indices) / n

    if avg_change_pct >= 2:
        trend_score = 30
    elif avg_change_pct >= 1:
        trend_score = 22 + (avg_change_pct - 1) / 1 * 8
    elif avg_change_pct >= 0:
        trend_score = 15 + avg_change_pct / 1 * 7
    elif avg_change_pct >= -1:
        trend_score = 8 + (avg_change_pct + 1) / 1 * 7
    elif avg_change_pct >= -2:
        trend_score = 0 + (avg_change_pct + 2) / 1 * 8
    else:
        trend_score = max(0, 30 + avg_change_pct / 1 * 10)

    total_score = synergy_score + amplitude_score + trend_score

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
    if down_ratio > 0.6:
        diagnosis = "指数分化严重，多数指数下跌"
    elif down_ratio < 0.2:
        diagnosis = "指数共振上涨，市场做多情绪高涨"
    elif index_analysis.resonance_score < 30:
        diagnosis = "指数分化，缺乏明确方向"

    return FactorScore(
        name="index_resonance",
        name_cn="指数共振",
        score=min(100, total_score),
        weight=0.20,
        raw_value={
            "indices": [(idx.ts_code, idx.change_pct) for idx in indices],
            "up_count": up_count,
            "down_count": down_count,
            "avg_change": avg_change_pct
        },
        level=level,
        diagnosis=diagnosis
    )
