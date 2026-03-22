"""主线集中度因子"""
from data.models.market_data import SectorAnalysis, FactorScore, ScoreLevel
from utils.logger import get_logger

logger = get_logger(__name__)


def calculate_sector_concentration_factor(sector_analysis: SectorAnalysis) -> FactorScore:
    """
    计算主线集中度因子得分

    评分规则（满分100）：
    1. 主线明确度得分 (满分40) - 是否有明确的主线板块
    2. 集中度得分 (满分30) - 资金集中在主线的程度
    3. 轮动稳定性得分 (满分30) - 板块轮动是否稳定
    """
    if not sector_analysis.sectors or len(sector_analysis.sectors) == 0:
        return FactorScore(
            name="sector_concentration",
            name_cn="主线集中度",
            score=50,
            weight=0.20,
            raw_value={},
            level=ScoreLevel.FAIR,
            diagnosis="无板块数据"
        )

    sectors = sector_analysis.sectors
    n = len(sectors)

    # 1. 主线明确度得分 (满分40)
    main_sectors = sector_analysis.main_sectors
    if len(main_sectors) == 0:
        clarity_score = 0
    elif len(main_sectors) <= 2:
        clarity_score = 40
    elif len(main_sectors) <= 4:
        clarity_score = 30 + (4 - len(main_sectors)) / 2 * 10
    else:
        clarity_score = 20 + (7 - min(len(main_sectors), 7)) / 5 * 10

    # 2. 集中度得分 (满分30)
    concentration = sector_analysis.concentration
    if concentration >= 0.4:  # 前3板块占比超过40%
        concentration_score = 30
    elif concentration >= 0.3:
        concentration_score = 22 + (concentration - 0.3) / 0.1 * 8
    elif concentration >= 0.2:
        concentration_score = 14 + (concentration - 0.2) / 0.1 * 8
    elif concentration >= 0.1:
        concentration_score = 6 + (concentration - 0.1) / 0.1 * 8
    else:
        concentration_score = max(0, concentration / 0.1 * 6)

    # 3. 轮动稳定性得分 (满分30)
    rotation_speed = sector_analysis.rotation_speed
    # 轮动速度越低越好（市场稳定有主线）
    if rotation_speed <= 0.2:
        rotation_score = 30
    elif rotation_speed <= 0.4:
        rotation_score = 22 + (0.4 - rotation_speed) / 0.2 * 8
    elif rotation_speed <= 0.6:
        rotation_score = 14 + (0.6 - rotation_speed) / 0.2 * 8
    elif rotation_speed <= 0.8:
        rotation_score = 6 + (0.8 - rotation_speed) / 0.2 * 8
    else:
        rotation_score = max(0, 6 - (rotation_speed - 0.8) / 0.2 * 6)

    total_score = clarity_score + concentration_score + rotation_score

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
    if len(main_sectors) == 0:
        diagnosis = "市场无明确主线，热点分散"
    elif len(main_sectors) > 5:
        diagnosis = "主线过多，难以形成合力"
    elif rotation_speed > 0.7:
        diagnosis = "板块轮动过快，热点持续性差"
    elif sector_analysis.concentration > 0.35:
        diagnosis = f"主线明确：{', '.join(main_sectors[:3])}"

    return FactorScore(
        name="sector_concentration",
        name_cn="主线集中度",
        score=min(100, total_score),
        weight=0.20,
        raw_value={
            "main_sectors": main_sectors,
            "concentration": sector_analysis.concentration,
            "rotation_speed": sector_analysis.rotation_speed,
            "emerging_sectors": sector_analysis.emerging_sectors,
            "fading_sectors": sector_analysis.fading_sectors
        },
        level=level,
        diagnosis=diagnosis
    )
