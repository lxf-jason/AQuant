"""布林带均值回归策略"""
from .base import BaseStrategy
from ..indicators import VolatilityIndicators, MomentumIndicators


class MeanReversionStrategy(BaseStrategy):
    """
    布林带均值回归策略
    价格触及下轨(BB%<entry_thresh)买入
    回归中轨或RSI超买卖出
    """
    name = "mean_rev"

    def __init__(self, params=None):
        defaults = {"entry_thresh": 0.1, "exit_thresh": 0.5}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        df = df.copy()
        df = VolatilityIndicators.compute(df)
        df = MomentumIndicators.compute(df)

        entry = df["bb_pct"] < self.params["entry_thresh"]
        exit_sig = (df["bb_pct"] > self.params["exit_thresh"]) | (df["rsi14"] > 75)

        df["signal"] = 0
        df.loc[entry, "signal"] = 1
        df.loc[exit_sig, "signal"] = -1
        return df
