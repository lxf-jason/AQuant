"""动量类指标: RSI, KDJ, WR, ROC"""
import pandas as pd
import numpy as np
from ta.momentum import RSIIndicator, StochasticOscillator, WilliamsRIndicator


class MomentumIndicators:
    """RSI + KDJ + WR 动量指标"""

    @staticmethod
    def rsi(df, period=14):
        return RSIIndicator(close=df["close"], window=period).rsi()

    @staticmethod
    def compute(df):
        """计算动量指标"""
        df = df.copy()
        # RSI 多周期
        for p in [6, 14, 24]:
            df[f"rsi{p}"] = MomentumIndicators.rsi(df, p)

        # KDJ
        stoch = StochasticOscillator(
            high=df["high"], low=df["low"], close=df["close"],
            window=9, smooth_window=3
        )
        df["k"] = stoch.stoch()
        df["d"] = stoch.stoch_signal()
        df["j"] = 3 * df["k"] - 2 * df["d"]

        # KDJ金叉死叉
        df["kdj_cross"] = 0
        up = (df["k"] > df["d"]) & (df["k"].shift(1) <= df["d"].shift(1))
        dn = (df["k"] < df["d"]) & (df["k"].shift(1) >= df["d"].shift(1))
        df.loc[up, "kdj_cross"] = 1
        df.loc[dn, "kdj_cross"] = -1

        # WR 威廉指标
        df["wr14"] = WilliamsRIndicator(
            high=df["high"], low=df["low"], close=df["close"], lbp=14
        ).williams_r()

        # ROC 变动率
        for p in [5, 10, 20]:
            df[f"roc{p}"] = df["close"] / df["close"].shift(p) - 1

        return df
