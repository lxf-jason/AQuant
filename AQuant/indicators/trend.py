"""趋势类指标: MA, EMA, MACD"""
import pandas as pd
import numpy as np


class TrendIndicators:
    """均线 + MACD 趋势指标"""

    @staticmethod
    def ma(df, col="close", period=20):
        return df[col].rolling(period).mean()

    @staticmethod
    def ema(df, col="close", period=20):
        return df[col].ewm(span=period, adjust=False).mean()

    @staticmethod
    def compute(df):
        """计算全部趋势指标"""
        df = df.copy()
        # 多周期均线
        for p in [5, 10, 20, 60, 120, 250]:
            df[f"ma{p}"] = TrendIndicators.ma(df, "close", p)
            df[f"ema{p}"] = TrendIndicators.ema(df, "close", p)

        # MACD
        ema12 = TrendIndicators.ema(df, "close", 12)
        ema26 = TrendIndicators.ema(df, "close", 26)
        df["dif"] = ema12 - ema26
        df["dea"] = df["dif"].ewm(span=9, adjust=False).mean()
        df["macd"] = 2 * (df["dif"] - df["dea"])

        # MACD金叉(1)/死叉(-1)
        df["macd_cross"] = 0
        up = (df["dif"] > df["dea"]) & (df["dif"].shift(1) <= df["dea"].shift(1))
        dn = (df["dif"] < df["dea"]) & (df["dif"].shift(1) >= df["dea"].shift(1))
        df.loc[up, "macd_cross"] = 1
        df.loc[dn, "macd_cross"] = -1

        # 多头排列 / 空头排列
        df["ma_bullish"] = (
            (df["ma5"] > df["ma10"]) &
            (df["ma10"] > df["ma20"]) &
            (df["ma20"] > df["ma60"])
        ).astype(int)
        df["ma_bearish"] = (
            (df["ma5"] < df["ma10"]) &
            (df["ma10"] < df["ma20"]) &
            (df["ma20"] < df["ma60"])
        ).astype(int)

        return df
