"""量价突破策略"""
from .base import BaseStrategy
from ..indicators import TrendIndicators, VolumeIndicators


class VolumeBreakStrategy(BaseStrategy):
    """
    量价突破策略
    放量(量比>1.5) + 突破N日高点 + 站稳中期均线 → 买入
    缩量跌破N日低点 或 跌破中期均线 → 卖出
    默认: lookback=20, vol_ratio=1.5
    """
    name = "volume_break"

    def __init__(self, params=None):
        defaults = {"lookback": 20, "vol_ratio": 1.5}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        df = df.copy()
        df = TrendIndicators.compute(df)
        df = VolumeIndicators.compute(df)

        lb = self.params["lookback"]
        high_n = df["high"].rolling(lb).max().shift(1)
        low_n = df["low"].rolling(lb).min().shift(1)

        # 放量突破N日高点 + 站上20日线
        buy = (df["close"] > high_n) & (df["vol_ratio"] > self.params["vol_ratio"]) & (df["close"] > df["ma20"])

        # 缩量跌破N日低点 或 跌破20日线
        sell = (df["close"] < low_n) | (df["close"] < df["ma20"])

        # 辅助: 连续放量滞涨也是卖出信号
        sell |= (df["vol_ratio"] > 2.0) & (df["close"] < df["close"].shift(1))

        df["signal"] = 0
        df.loc[buy, "signal"] = 1
        df.loc[sell, "signal"] = -1
        return df