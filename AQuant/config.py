"""AQuant - A股量化交易系统配置"""

import os
from pathlib import Path

# 项目根目录
ROOT_DIR = Path(__file__).parent

# 数据缓存目录
DATA_DIR = ROOT_DIR / "data" / "cache"
DATA_DIR.mkdir(parents=True, exist_ok=True)

# 输出目录
OUTPUT_DIR = ROOT_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# 交易成本
COMMISSION_RATE = 0.0003      # 万三佣金
STAMP_TAX_RATE = 0.001        # 千分之一印花税（仅卖出）
SLIPPAGE = 0.001              # 千分之一滑点

# 初始资金
INITIAL_CAPITAL = 1_000_000     # 10万

# 风险控制
MAX_POSITION_RATIO = 0.95     # 最大仓位比例
MAX_SINGLE_POSITION = 0.30    # 单只股票最大仓位
STOP_LOSS_RATIO = 0.05        # 止损线 5%
TAKE_PROFIT_RATIO = 0.15      # 止盈线 15%
MAX_DRAWDOWN_LIMIT = 0.20     # 最大回撤限制 20%

# 回测默认参数
DEFAULT_START_DATE = "20230101"
DEFAULT_END_DATE = "20250601"
DEFAULT_PERIOD = "daily"      # daily / weekly / monthly

# A股交易规则
A_SHARE_RULES = {
    "t_plus_1": True,          # T+1
    "limit_up": 0.10,          # 涨停 10%
    "limit_down": -0.10,       # 跌停 -10%
    "min_lot": 100,            # 最小交易单位 100股
}
