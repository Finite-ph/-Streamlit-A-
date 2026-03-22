"""Tushare客户端封装"""
import os
import pandas as pd
import tushare as ts
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from pathlib import Path
import pickle
import hashlib
import time
from dotenv import load_dotenv
from utils.logger import get_logger

load_dotenv()

logger = get_logger(__name__)


class CacheManager:
    """本地缓存管理器"""

    def __init__(self, cache_dir: str = "./data/cache"):
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _get_cache_path(self, key: str) -> Path:
        """生成缓存文件路径"""
        hash_key = hashlib.md5(key.encode()).hexdigest()
        return self.cache_dir / f"{hash_key}.pkl"

    def get(self, key: str, ttl: int = 300) -> Optional[Any]:
        """获取缓存"""
        cache_path = self._get_cache_path(key)
        if not cache_path.exists():
            return None

        try:
            with open(cache_path, 'rb') as f:
                data = pickle.load(f)

            # 检查是否过期
            if time.time() - data['timestamp'] > ttl:
                return None

            logger.debug(f"Cache hit: {key}")
            return data['value']
        except Exception as e:
            logger.warning(f"Failed to read cache: {e}")
            return None

    def set(self, key: str, value: Any) -> None:
        """设置缓存"""
        cache_path = self._get_cache_path(key)
        try:
            with open(cache_path, 'wb') as f:
                pickle.dump({
                    'timestamp': time.time(),
                    'value': value
                }, f)
            logger.debug(f"Cache set: {key}")
        except Exception as e:
            logger.warning(f"Failed to write cache: {e}")


class TushareClient:
    """Tushare数据客户端"""

    # 自定义API地址
    API_URL = "http://121.40.135.59:8010/"

    def __init__(self, token: str = None, cache_manager: CacheManager = None):
        if token:
            self.token = token
        elif os.getenv('TUSHARE_TOKEN'):
            self.token = os.getenv('TUSHARE_TOKEN')
        else:
            # 使用默认Token
            self.token = 'CMjrbwicfhNQHwsrymSwywzQlihtgeuSbdpcKoykUiPQaKqAEgBwlyuyNmAYTvtc'

        self.api = ts.pro_api(self.token)
        # 设置自定义API地址
        self.api._DataApi__http_url = self.API_URL
        self.cache = cache_manager or CacheManager()
        logger.info("TushareClient initialized")

    def _get_cache(self, key: str, ttl: int = 300) -> Optional[pd.DataFrame]:
        """获取缓存数据"""
        return self.cache.get(key, ttl)

    def _set_cache(self, key: str, data: pd.DataFrame) -> None:
        """设置缓存数据"""
        self.cache.set(key, data)

    def get_limit_list(self, trade_date: str) -> pd.DataFrame:
        """
        获取涨跌停数据
        trade_date: 交易日期 YYYYMMDD格式
        """
        cache_key = f"limit_list_{trade_date}"
        cached = self._get_cache(cache_key, ttl=300)
        if cached is not None:
            return cached

        try:
            df = self.api.limit_list_d(trade_date=trade_date)
            self._set_cache(cache_key, df)
            logger.info(f"Fetched limit list for {trade_date}: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get limit list: {e}")
            return pd.DataFrame()

    def get_daily_basic(self, trade_date: str) -> pd.DataFrame:
        """
        获取每日市场概况
        trade_date: 交易日期 YYYYMMDD格式
        """
        cache_key = f"daily_basic_{trade_date}"
        cached = self._get_cache(cache_key, ttl=300)
        if cached is not None:
            return cached

        try:
            df = self.api.daily_basic(trade_date=trade_date)
            self._set_cache(cache_key, df)
            logger.info(f"Fetched daily basic for {trade_date}: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get daily basic: {e}")
            return pd.DataFrame()

    def get_daily(self, trade_date: str) -> pd.DataFrame:
        """
        获取日线数据（包含amount和pre_close）
        trade_date: 交易日期 YYYYMMDD格式
        """
        cache_key = f"daily_{trade_date}"
        cached = self._get_cache(cache_key, ttl=300)
        if cached is not None:
            return cached

        try:
            df = self.api.daily(trade_date=trade_date)
            self._set_cache(cache_key, df)
            logger.info(f"Fetched daily for {trade_date}: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get daily: {e}")
            return pd.DataFrame()

    def get_stock_daily(self, ts_code: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """
        获取个股日线数据
        ts_code: 股票代码，如 000001.SZ
        start_date: 开始日期 YYYYMMDD
        end_date: 结束日期 YYYYMMDD
        """
        cache_key = f"stock_daily_{ts_code}_{start_date}_{end_date}"
        cached = self._get_cache(cache_key, ttl=1800)
        if cached is not None:
            return cached

        try:
            df = self.api.daily(ts_code=ts_code, start_date=start_date, end_date=end_date)
            self._set_cache(cache_key, df)
            logger.info(f"Fetched stock daily for {ts_code}: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get stock daily: {e}")
            return pd.DataFrame()

    def get_moneyflow(self, trade_date: str) -> pd.DataFrame():
        """
        获取资金流向数据
        trade_date: 交易日期 YYYYMMDD格式
        """
        cache_key = f"moneyflow_{trade_date}"
        cached = self._get_cache(cache_key, ttl=300)
        if cached is not None:
            return cached

        try:
            df = self.api.moneyflow(trade_date=trade_date)
            self._set_cache(cache_key, df)
            logger.info(f"Fetched moneyflow for {trade_date}: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get moneyflow: {e}")
            return pd.DataFrame()

    def get_index_daily(self, ts_code: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
        """
        获取指数日线数据
        ts_code: 指数代码，如 000001.SH（上证指数）
        """
        cache_key = f"index_daily_{ts_code}_{start_date}_{end_date}"
        cached = self._get_cache(cache_key, ttl=1800)
        if cached is not None:
            return cached

        try:
            df = self.api.index_daily(ts_code=ts_code, start_date=start_date, end_date=end_date)
            self._set_cache(cache_key, df)
            logger.info(f"Fetched index daily for {ts_code}: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get index daily: {e}")
            return pd.DataFrame()

    def get_sector_classification(self) -> pd.DataFrame:
        """
        获取板块分类数据
        """
        cache_key = "sector_classification"
        cached = self._get_cache(cache_key, ttl=86400)
        if cached is not None:
            return cached

        try:
            df = self.api.index_classify(level='L1', src='SW')
            self._set_cache(cache_key, df)
            logger.info(f"Fetched sector classification: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get sector classification: {e}")
            return pd.DataFrame()

    def get_index_basic(self, ts_code: str = None) -> pd.DataFrame:
        """
        获取指数基本信息
        """
        if ts_code:
            cache_key = f"index_basic_{ts_code}"
        else:
            cache_key = "index_basic_all"

        cached = self._get_cache(cache_key, ttl=86400)
        if cached is not None:
            return cached

        try:
            df = self.api.index_basic(ts_code=ts_code)
            self._set_cache(cache_key, df)
            logger.info(f"Fetched index basic: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get index basic: {e}")
            return pd.DataFrame()

    def get_realtime_quotes(self, ts_codes: list = None) -> pd.DataFrame:
        """
        获取实时行情
        ts_codes: 股票代码列表，如 ['000001.SZ', '600000.SH']
        """
        try:
            if ts_codes:
                df = ts.realtime_quote(ts_code=','.join(ts_codes))
            else:
                df = ts.realtime_quote(ts_code='')
            logger.info(f"Fetched realtime quotes: {len(df)} records")
            return df
        except Exception as e:
            logger.error(f"Failed to get realtime quotes: {e}")
            return pd.DataFrame()


def format_trade_date(date_str: str = None) -> str:
    """格式化交易日期为YYYYMMDD格式"""
    if date_str is None:
        return datetime.now().strftime('%Y%m%d')
    if isinstance(date_str, str):
        return date_str.replace('-', '').replace('/', '')
    if isinstance(date_str, datetime):
        return date_str.strftime('%Y%m%d')
    if hasattr(date_str, 'strftime'):
        return date_str.strftime('%Y%m%d')
    return str(date_str)


# 全局客户端实例
_client: Optional[TushareClient] = None


def get_client() -> TushareClient:
    """获取全局Tushare客户端实例"""
    global _client
    if _client is None:
        _client = TushareClient()
    return _client
