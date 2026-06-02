"""三均线排列策略"""
from .base import BaseStrategy
from ..indicators import TrendIndicators


class TripleMAStrategy(BaseStrategy):
    """
    三均线策略
    短>中>长 多头排列刚形成 → 买入
    短<中 死叉 或 跌破长线 → 卖出
    默认: short=5, mid=20, long=60
    """
    name = "triple_ma"

    def __init__(self, params=None):
        defaults = {"short": 5, "mid": 20, "long": 60}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        df = df.copy()
        df = TrendIndicators.compute(df)

        s, m, l = f"ma{self.params['short']}", f"ma{self.params['mid']}", f"ma{self.params['long']}"

        # 多头排列刚形成: 今天短>中>长, 昨天不是
        bullish_today = (df[s] > df[m]) & (df[m] > df[l])
        bullish_yest = (df[s].shift(1) > df[m].shift(1)) & (df[m].shift(1) > df[l].shift(1))
        buy = bullish_today & ~bullish_yest

        # 短线下穿中线 或 跌破长线
        sell = ((df[s] < df[m]) & (df[s].shift(1) >= df[m].shift(1))) | (df["close"] < df[l])

        df["signal"] = 0
        df.loc[buy, "signal"] = 1
        df.loc[sell, "signal"] = -1
        return df