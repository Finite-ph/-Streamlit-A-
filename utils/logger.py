"""日志工具模块"""
from loguru import logger
import sys
from pathlib import Path


def setup_logger(log_dir: str = "./logs", level: str = "INFO"):
    """配置日志"""
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    logger.remove()
    logger.add(
        sys.stderr,
        level=level,
        format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <level>{message}</level>"
    )
    logger.add(
        log_path / "market_overview_{time:YYYY-MM-DD}.log",
        rotation="00:00",
        retention="7 days",
        level=level,
        format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}"
    )
    return logger


def get_logger(name: str = __name__):
    """获取logger实例"""
    return logger.bind(name=name)
