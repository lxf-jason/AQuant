"""绩效报告生成"""
import numpy as np
import pandas as pd
from ..utils.helpers import format_money, pct_str


class ReportGenerator:
    """生成详细绩效报告"""

    @staticmethod
    def generate(results):
        """生成回测绩效指标"""
        daily = results["daily"]
        trades = results["trades"]
        init_cap = results["initial_capital"]
        final_val = results["final_value"]

        total_return = final_val / init_cap - 1

        # 日收益率序列
        daily["daily_ret"] = daily["total_value"].pct_change()
        valid_ret = daily["daily_ret"].dropna()

        # 夏普比率
        if len(valid_ret) > 1 and valid_ret.std() > 0:
            sharpe = np.sqrt(252) * valid_ret.mean() / valid_ret.std()
        else:
            sharpe = 0

        # 最大回撤
        cummax = daily["total_value"].expanding().max()
        drawdown_series = (daily["total_value"] - cummax) / cummax
        max_dd = drawdown_series.min()

        # 年化收益率
        days = len(daily)
        years = days / 252
        annual_return = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0

        # Calmar比率
        calmar = annual_return / abs(max_dd) if max_dd != 0 else 0

        # 胜率
        if not trades.empty:
            sell_trades = trades[trades["action"].isin(["SELL", "CLOSE"])]
            if "pnl_pct" in sell_trades.columns:
                win_count = (sell_trades["pnl_pct"] > 0).sum()
                total = len(sell_trades)
                win_rate = win_count / total if total > 0 else 0
                avg_win = sell_trades[sell_trades["pnl_pct"] > 0]["pnl_pct"].mean() if win_count > 0 else 0
                avg_loss = sell_trades[sell_trades["pnl_pct"] <= 0]["pnl_pct"].mean() if win_count < total else 0
            else:
                win_rate = avg_win = avg_loss = 0
        else:
            win_rate = avg_win = avg_loss = 0

        return {
            "初始资金": format_money(init_cap),
            "最终资产": format_money(final_val),
            "总收益率": pct_str(total_return),
            "年化收益率": pct_str(annual_return),
            "夏普比率": f"{sharpe:.2f}",
            "最大回撤": pct_str(max_dd),
            "Calmar比率": f"{calmar:.2f}",
            "交易次数": len(trades),
            "胜率": pct_str(win_rate),
            "平均盈利": pct_str(avg_win),
            "平均亏损": pct_str(avg_loss),
            "回测天数": days,
            "收益走势": daily[["date", "total_value"]].copy(),
        }
