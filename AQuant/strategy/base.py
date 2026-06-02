"""策略基类"""
from abc import ABC, abstractmethod


class BaseStrategy(ABC):
    """所有策略的基类"""
    name = "base"

    def __init__(self, params=None):
        self.params = params or {}

    @abstractmethod
    def generate_signals(self, df):
        """
        生成交易信号
        Args:
            df: 包含OHLCV的DataFrame
        Returns:
            添加了signal列的DataFrame (1=买入, -1=卖出, 0=无操作)
        """
        pass

    def __repr__(self):
        return f"<{self.name} params={self.params}>"

    def __str__(self):
        p = ", ".join(f"{k}={v}" for k, v in self.params.items())
        return f"{self.name}({p})" if p else self.name
