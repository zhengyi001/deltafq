# @Time    : 2026/3/12 15:30
# @Author  : 郑懿
# @File    : backtest_boll_signals.py
# @Description :
import os
import sys

from deltafq.backtest import BacktestEngine
from deltafq.data import DataFetcher
from deltafq.indicators import TechnicalIndicators
from deltafq.strategy import SignalGenerator

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# 设置代理
os.environ['HTTP_PROXY'] = 'http://127.0.0.1:14076'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:14076'


def main():
    fetcher = DataFetcher()
    indicators = TechnicalIndicators()
    generator = SignalGenerator()
    engine = BacktestEngine()

    symbol = "AAPL"
    start_date = "2024-01-01"
    end_date = "2024-06-30"
    data = fetcher.fetch_data(symbol, start_date, end_date, True)

    boll = indicators.boll(data['Close'], period=20, std_dev=2, method="population")
    signals = generator.boll_signals(price=data['Close'], bands=boll, method="touch")

    trades_df, values_df = engine.run_backtest(symbol, signals, data['Close'], strategy_name="BOLL")

    print("Trades:")
    print(trades_df)
    print("\nPortfolio values:")
    print(values_df)


if __name__ == '__main__':
    main()
