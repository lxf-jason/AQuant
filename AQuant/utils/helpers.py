"""工具函数"""
import sys
from datetime import datetime


def log(msg, level="INFO"):
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] [{level}] {msg}", file=sys.stdout, flush=True)


def format_money(val):
    if abs(val) >= 1e8:
        return f"{val/1e8:.2f}亿"
    elif abs(val) >= 1e4:
        return f"{val/1e4:.2f}万"
    return f"{val:.2f}"


def pct_str(val):
    return f"{val*100:+.2f}%"
