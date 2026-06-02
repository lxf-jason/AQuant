"""KDJ 随机指标策略"""
from .base import BaseStrategy
from ..indicators import MomentumIndicators


class KDJStrategy(BaseStrategy):
    """
    KDJ策略
    K上穿D 且处于低位(超卖区) → 买入
    K下穿D 且处于高位(超买区) → 卖出
    默认: oversold=20, overbought=80
    """
    name = "kdj"

    def __init__(self, params=None):
        defaults = {"oversold": 20, "overbought": 80}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        df = df.copy()
        df = MomentumIndicators.compute(df)

        p = self.params
        # 低位金叉买入
        buy = (df["kdj_cross"] == 1) & (df["d"] < p["overbought"])
        # 高位死叉卖出 或 J值>100超买
        sell = (df["kdj_cross"] == -1) | (df["j"] > 100)

        df["signal"] = 0
        df.loc[buy, "signal"] = 1
        df.loc[sell, "signal"] = -1
        return df