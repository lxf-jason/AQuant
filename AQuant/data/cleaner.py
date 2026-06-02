"""数据清洗"""
import pandas as pd
import numpy as np


class DataCleaner:
    """数据清洗与预处理"""

    @staticmethod
    def clean(df):
        """清洗OHLCV数据：去除非交易日、处理缺失值、OHLC逻辑校正"""
        df = df.copy()
        required = ["open", "high", "low", "close", "volume"]
        for col in required:
            if col not in df.columns:
                raise ValueError(f"缺少必要列: {col}")
        df = df[df["volume"] > 0].copy()
        df = df.ffill()
        df["high"] = df[["high", "open", "close"]].max(axis=1)
        df["low"] = df[["low", "open", "close"]].min(axis=1)
        df["close"] = df["close"].replace(0, np.nan).ffill()
        return df.reset_index(drop=True)

    @staticmethod
    def add_returns(df):
        """添加收益率列"""
        df = df.copy()
        df["returns"] = df["close"].pct_change()
        df["log_returns"] = np.log(df["close"] / df["close"].shift(1))
        return df
