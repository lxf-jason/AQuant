"""策略模块 - 可插拔策略框架"""
from .base import BaseStrategy
from .ma_cross import MACrossStrategy
from .macd_strategy import MACDStrategy
from .mean_reversion import MeanReversionStrategy
from .momentum_break import MomentumBreakStrategy
from .rsi_strategy import RSIStrategy
from .kdj_strategy import KDJStrategy
from .bollinger_strategy import BollingerStrategy
from .triple_ma import TripleMAStrategy
from .volume_break import VolumeBreakStrategy

STRATEGY_MAP = {
    "ma_cross": MACrossStrategy,
    "macd": MACDStrategy,
    "mean_rev": MeanReversionStrategy,
    "momentum": MomentumBreakStrategy,
    "rsi": RSIStrategy,
    "kdj": KDJStrategy,
    "bollinger": BollingerStrategy,
    "triple_ma": TripleMAStrategy,
    "volume_break": VolumeBreakStrategy,
}


def get_strategy(name, params=None):
    """获取策略实例"""
    cls = STRATEGY_MAP.get(name)
    if cls is None:
        raise ValueError(f"未知策略: {name}, 可选: {list(STRATEGY_MAP.keys())}")
    return cls(params)


def list_strategies():
    """列出所有策略及其说明"""
    return {
        "ma_cross": "双均线交叉 - 金叉买入·死叉卖出",
        "macd": "MACD + RSI过滤 - 金叉确认+超买回避",
        "mean_rev": "布林带均值回归 - 下轨买入·中轨卖出",
        "momentum": "动量突破 - 突破N日高点+放量确认",
        "rsi": "RSI超买超卖 - RSI<30买入·RSI>70卖出",
        "kdj": "KDJ随机指标 - 低位金叉买入·高位死叉卖出",
        "bollinger": "布林带突破 - 触及下轨买入·触及上轨卖出",
        "triple_ma": "三均线排列 - 短中长多头排列买入",
        "volume_break": "量价突破 - 放量突破高点买入·缩量跌破卖出",
    }