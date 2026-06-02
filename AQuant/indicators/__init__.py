"""指标计算模块"""
from .trend import TrendIndicators
from .momentum import MomentumIndicators
from .volatility import VolatilityIndicators
from .volume import VolumeIndicators
from .composite import CompositeIndicators


def compute_all(df):
    """计算全部指标"""
    df = TrendIndicators.compute(df)
    df = MomentumIndicators.compute(df)
    df = VolatilityIndicators.compute(df)
    df = VolumeIndicators.compute(df)
    df = CompositeIndicators.compute(df)
    return df


__all__ = ["TrendIndicators", "MomentumIndicators", "VolatilityIndicators",
           "VolumeIndicators", "CompositeIndicators", "compute_all"]
