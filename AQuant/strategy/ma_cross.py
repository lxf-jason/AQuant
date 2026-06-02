"""双均线交叉策略"""
from .base import BaseStrategy


class MACrossStrategy(BaseStrategy):
    """
    双均线交叉策略
    金叉(快线上穿慢线)买入，死叉(快线下穿慢线)卖出
    默认参数: fast=5, slow=20
    """
    name = "ma_cross"

    def __init__(self, params=None):
        defaults = {"fast": 5, "slow": 20}
        defaults.update(params or {})
        super().__init__(defaults)

    def generate_signals(self, df):
        f, s = self.params["fast"], self.params["slow"]
        df = df.copy()
        df[f"ma{f}"] = df["close"].rolling(f).mean()
        df[f"ma{s}"] = df["close"].rolling(s).mean()

        cross_up = (df[f"ma{f}"] > df[f"ma{s}"]) & (df[f"ma{f}"].shift(1) <= df[f"ma{s}"].shift(1))
        cross_down = (df[f"ma{f}"] < df[f"ma{s}"]) & (df[f"ma{f}"].shift(1) >= df[f"ma{s}"].shift(1))

        df["signal"] = 0
        df.loc[cross_up, "signal"] = 1
        df.loc[cross_down, "signal"] = -1
        return df
