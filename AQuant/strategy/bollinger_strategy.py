"""布林带突破策略"""
from .base import BaseStrategy
from ..indicators import VolatilityIndicators, MomentumIndicators


class BollingerStrategy(BaseStrategy):
    """
    布林带突破策略
    股价触及下轨(bb_pct < entry)且开始回升 → 买入
    股价触及上轨(bb_pct > exit)且开始回落 → 卖出
    默认: entry=0.05, exit=0.95
    """
    name = "bollinger"

    def __init__(self, params=None):
        defaults = {"entry": 0.05, "exit": 0.95}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        df = df.copy()
        df = VolatilityIndicators.compute(df)
        df = MomentumIndicators.compute(df)

        p = self.params
        # 触及下轨反弹买入: 昨天在低位,今天回升
        buy = (df["bb_pct"].shift(1) < p["entry"]) & (df["bb_pct"] > df["bb_pct"].shift(1))
        # 触及上轨回落卖出: 昨天在高位,今天回落
        sell = (df["bb_pct"].shift(1) > p["exit"]) & (df["bb_pct"] < df["bb_pct"].shift(1))

        # 辅助: RSI极值
        buy |= (df["bb_pct"] < 0.02) & (df["rsi14"] < 35)
        sell |= (df["bb_pct"] > 0.98) & (df["rsi14"] > 65)

        df["signal"] = 0
        df.loc[buy, "signal"] = 1
        df.loc[sell, "signal"] = -1
        return df