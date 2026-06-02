"""MACD + RSI 过滤策略"""
from .base import BaseStrategy
from ..indicators import TrendIndicators, MomentumIndicators


class MACDStrategy(BaseStrategy):
    """
    MACD策略
    MACD金叉买入 (RSI<70 避免追高)
    MACD死叉或RSI>70卖出
    """
    name = "macd"

    def __init__(self, params=None):
        defaults = {"rsi_buy_max": 70, "rsi_sell_min": 70}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        df = df.copy()
        df = TrendIndicators.compute(df)
        df = MomentumIndicators.compute(df)

        p = self.params
        buy = (df["macd_cross"] == 1) & (df["rsi14"] < p["rsi_buy_max"])
        sell = (df["macd_cross"] == -1) | (df["rsi14"] > p["rsi_sell_min"])

        df["signal"] = 0
        df.loc[buy, "signal"] = 1
        df.loc[sell, "signal"] = -1
        return df
