"""风险管理模块"""
from ..config import STOP_LOSS_RATIO, TAKE_PROFIT_RATIO, MAX_DRAWDOWN_LIMIT


class RiskManager:
    """
    风险管理
    - 止损: 持仓亏损超过5%
    - 止盈: 持仓盈利超过15%
    - 最大回撤限制: 20%
    """

    def __init__(self):
        self.stop_loss = STOP_LOSS_RATIO
        self.take_profit = TAKE_PROFIT_RATIO
        self.max_drawdown = MAX_DRAWDOWN_LIMIT

    def check_stop_loss(self, current_price, avg_cost, drawdown):
        """检查止损条件"""
        if drawdown <= -self.max_drawdown:
            return True
        if avg_cost > 0:
            pnl_pct = (current_price - avg_cost) / avg_cost
            if pnl_pct <= -self.stop_loss:
                return True
        return False

    def check_take_profit(self, current_price, avg_cost):
        """检查止盈条件"""
        if avg_cost > 0:
            return (current_price - avg_cost) / avg_cost >= self.take_profit
        return False
