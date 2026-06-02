"""RSI 超买超卖策略"""
from .base import BaseStrategy
from ..indicators import MomentumIndicators


class RSIStrategy(BaseStrategy):
    """
    RSI策略
    RSI < 超卖线 买入（超卖反弹）
    RSI > 超买线 卖出（超买回落）
    默认: oversold=30, overbought=70
    """
    name = "rsi"

    def __init__(self, params=None):
        defaults = {"oversold": 30, "overbought": 70, "period": 14}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        df = df.copy()
        df = MomentumIndicators.compute(df)

        p = self.params
        col = f"rsi{p['period']}" if f"rsi{p['period']}" in df.columns else "rsi14"

        # RSI从超卖区向上穿越买入
        buy = (df[col] > p["oversold"]) & (df[col].shift(1) <= p["oversold"])
        # RSI从超买区向下穿越卖出
        sell = (df[col] < p["overbought"]) & (df[col].shift(1) >= p["overbought"])

        df["signal"] = 0
        df.loc[buy, "signal"] = 1
        df.loc[sell, "signal"] = -1
        return df