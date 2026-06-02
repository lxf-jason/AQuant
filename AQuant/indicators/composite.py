"""复合指标: 多指标共振信号 + 综合评分"""
import pandas as pd
import numpy as np


class CompositeIndicators:
    """多指标共振 + 综合评分体系"""

    @staticmethod
    def compute(df):
        """计算复合指标"""
        df = df.copy()

        # MACD + RSI 共振买点
        cond_macd = df["dif"] > df["dea"]
        cond_rsi_ok = (df["rsi14"] > 40) & (df["rsi14"] < 80)
        df["signal_buy"] = (cond_macd & cond_rsi_ok & (df["macd_cross"] == 1)).astype(int)
        df["signal_sell"] = ((df["macd_cross"] == -1) | (df["rsi14"] > 80)).astype(int)

        # 综合评分 0-100
        score = np.zeros(len(df))
        score += np.where(df["dif"] > df["dea"], 25, 0)
        score += np.where(df["rsi14"].between(30, 70), 15, 0)
        score += np.where(df["close"] > df["ma20"], 15, 0)
        score += np.where(df["vol_ratio"] > 1, 10, 0)
        score += np.where(df["ma_bullish"] == 1, 15, 0)
        score += np.where(df["kdj_cross"] == 1, 10, 0)
        score += np.where(df["bb_pct"] < 0.3, 10, 0)
        df["composite_score"] = score.astype(int)

        # 趋势状态分类
        conditions = [
            df["ma_bullish"] == 1,
            (df["close"] > df["ma20"]) & (df["close"] <= df["ma60"]),
            (df["close"] < df["ma20"]) & (df["close"] >= df["ma60"]),
            df["ma_bearish"] == 1,
        ]
        choices = ["强势上涨", "震荡偏多", "震荡偏空", "弱势下跌"]
        df["trend_state"] = np.select(conditions, choices, default="震荡")

        return df
