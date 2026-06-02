"""动量突破策略"""
from .base import BaseStrategy
from ..indicators import TrendIndicators, MomentumIndicators, VolumeIndicators


class MomentumBreakStrategy(BaseStrategy):
    """
    动量突破策略
    价格突破N日高点+放量确认买入
    跌破N日低点或跌破20日均线卖出
    """
    name = "momentum"

    def __init__(self, params=None):
        defaults = {"lookback": 20, "vol_ratio_min": 1.2}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        df = df.copy()
        df = TrendIndicators.compute(df)
        df = MomentumIndicators.compute(df)
        df = VolumeIndicators.compute(df)

        lb = self.params["lookback"]
        high_n = df["high"].rolling(lb).max().shift(1)
        low_n = df["low"].rolling(lb).min().shift(1)

        vol_ok = df["vol_ratio"] > self.params["vol_ratio_min"]
        trend_ok = df["close"] > df["ma60"]

        buy = (df["close"] > high_n) & vol_ok & trend_ok
        sell = (df["close"] < low_n) | (df["close"] < df["ma20"])

        df["signal"] = 0
        df.loc[buy, "signal"] = 1
        df.loc[sell, "signal"] = -1
        return df
