"""波动率指标: 布林带, ATR, 历史波动率"""
import pandas as pd
import numpy as np
from ta.volatility import BollingerBands, AverageTrueRange


class VolatilityIndicators:
    """布林带 + ATR + 波动率"""

    @staticmethod
    def compute(df):
        """计算波动率指标"""
        df = df.copy()

        # 布林带
        bb = BollingerBands(close=df["close"], window=20, window_dev=2)
        df["bb_upper"] = bb.bollinger_hband()
        df["bb_mid"] = bb.bollinger_mavg()
        df["bb_lower"] = bb.bollinger_lband()
        df["bb_width"] = (df["bb_upper"] - df["bb_lower"]) / df["bb_mid"]
        df["bb_pct"] = (df["close"] - df["bb_lower"]) / (df["bb_upper"] - df["bb_lower"])

        # 布林带信号
        df["bb_signal"] = 0
        df.loc[df["bb_pct"] < 0.1, "bb_signal"] = 1
        df.loc[df["bb_pct"] > 0.9, "bb_signal"] = -1

        # ATR
        atr = AverageTrueRange(high=df["high"], low=df["low"], close=df["close"], window=14)
        df["atr14"] = atr.average_true_range()
        df["atr_pct"] = df["atr14"] / df["close"]

        # 历史波动率 20日
        if "log_returns" in df.columns:
            df["hv20"] = df["log_returns"].rolling(20).std() * np.sqrt(252)
        else:
            ret = np.log(df["close"] / df["close"].shift(1))
            df["hv20"] = ret.rolling(20).std() * np.sqrt(252)

        return df
