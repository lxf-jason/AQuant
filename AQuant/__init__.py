"""AQuant - A股量化交易系统 v1.0"""
__version__ = "1.0.0"
__author__ = "AQuant Team"

from .strategy import get_strategy, list_strategies
from .backtest import BacktestEngine, ReportGenerator
from .data import DataFetcher, DataCleaner
from .indicators import compute_all
