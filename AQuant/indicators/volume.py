"""成交量指标: OBV, VWAP, 量比, MFI"""
import pandas as pd
import numpy as np
from ta.volume import OnBalanceVolumeIndicator, MFIIndicator


class VolumeIndicators:
    """成交量分析指标"""

    @staticmethod
    def compute(df):
        """计算成交量指标"""
        df = df.copy()

        # OBV
        obv = OnBalanceVolumeIndicator(close=df["close"], volume=df["volume"])
        df["obv"] = obv.on_balance_volume()
        df["obv_ma5"] = df["obv"].rolling(5).mean()

        # VWAP
        if "amount" in df.columns:
            df["vwap"] = df["amount"] / df["volume"]

        # 量比
        df["vol_ma5"] = df["volume"].rolling(5).mean()
        df["vol_ratio"] = df["volume"] / df["vol_ma5"].shift(1)
        df["vol_breakout"] = (df["vol_ratio"] > 1.5).astype(int)

        # MFI 资金流量指标
        df["mfi14"] = MFIIndicator(
            high=df["high"], low=df["low"], close=df["close"],
            volume=df["volume"], window=14
        ).money_flow_index()

        # 换手率均线
        if "turnover" in df.columns:
            df["turn_ma5"] = df["turnover"].rolling(5).mean()

        return df
