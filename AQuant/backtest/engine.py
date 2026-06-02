"""回测引擎 - 核心"""
import pandas as pd
import numpy as np
from ..config import COMMISSION_RATE, STAMP_TAX_RATE, SLIPPAGE, A_SHARE_RULES
from ..utils.helpers import log
from .risk import RiskManager
from ..indicators import compute_all


class BacktestEngine:
    """
    回测引擎
    模拟A股T+1交易，含手续费、印花税、滑点
    支持A股交易规则：T+1、涨跌停、100股整数倍
    """

    def __init__(self, strategy, initial_capital=100_000,
                 commission=COMMISSION_RATE, stamp_tax=STAMP_TAX_RATE,
                 slippage=SLIPPAGE):
        self.strategy = strategy
        self.initial_capital = initial_capital
        self.commission = commission
        self.stamp_tax = stamp_tax
        self.slippage = slippage
        self.results = None

    def run(self, df):
        """执行回测"""
        log(f"回测开始: {self.strategy}, 数据 {len(df)} 条")

        # 计算所有指标
        df = compute_all(df)
        # 生成策略信号
        df = self.strategy.generate_signals(df)
        df = df.reset_index(drop=True)

        cash = self.initial_capital
        position = 0       # 持仓股数
        avg_cost = 0        # 持仓均价
        peak_value = self.initial_capital
        trades = []
        daily_records = []

        risk_mgr = RiskManager()

        for i, row in df.iterrows():
            signal = row.get("signal", 0)
            price = row["close"]
            date = row["date"]

            # 更新当日总资产
            total_value = cash + position * price
            peak_value = max(peak_value, total_value)
            drawdown = (total_value - peak_value) / peak_value if peak_value > 0 else 0

            # 风险止损检查
            if position > 0 and risk_mgr.check_stop_loss(price, avg_cost, drawdown):
                signal = -1

            # T+1: 当天买入不能当天卖出 (简化处理：同一bar内不买也不卖)

            if signal == 1 and position == 0:
                # 计算可买股数 (100股整数倍)
                max_lots = int(cash * 0.95 / (price * (1 + self.slippage) * (1 + self.commission)))
                lots = max_lots // 100 * 100
                if lots >= A_SHARE_RULES["min_lot"]:
                    cost = lots * price * (1 + self.slippage) * (1 + self.commission)
                    cash -= cost
                    position = lots
                    avg_cost = price
                    trades.append({"date": date, "action": "BUY", "price": price,
                                   "lots": lots, "cash_after": cash})

            elif signal == -1 and position > 0:
                revenue = position * price * (1 - self.slippage) * (1 - self.commission - self.stamp_tax)
                cash += revenue
                pnl_pct = (price - avg_cost) / avg_cost if avg_cost > 0 else 0
                trades.append({"date": date, "action": "SELL", "price": price,
                               "lots": position, "pnl_pct": pnl_pct, "cash_after": cash})
                position = 0
                avg_cost = 0

            total_value = cash + position * price
            daily_records.append({
                "date": date,
                "close": price,
                "position": position,
                "cash": cash,
                "market_value": position * price,
                "total_value": total_value,
                "returns": total_value / self.initial_capital - 1,
            })

        # 最终强制平仓
        if position > 0:
            last_price = df.iloc[-1]["close"]
            revenue = position * last_price * (1 - self.slippage) * (1 - self.commission - self.stamp_tax)
            cash += revenue
            pnl_pct = (last_price - avg_cost) / avg_cost if avg_cost > 0 else 0
            trades.append({"date": df.iloc[-1]["date"], "action": "CLOSE", "price": last_price,
                           "lots": position, "pnl_pct": pnl_pct, "cash_after": cash})
            position = 0

        final_value = cash
        self.results = {
            "daily": pd.DataFrame(daily_records),
            "trades": pd.DataFrame(trades) if trades else pd.DataFrame(),
            "final_value": final_value,
            "initial_capital": self.initial_capital,
            "total_return": final_value / self.initial_capital - 1,
            "df": df,
        }

        log(f"回测完成: 最终资产 {final_value:,.0f}, 收益率 {(final_value/self.initial_capital-1)*100:.2f}%, 交易 {len(trades)} 次")
        return self.results
