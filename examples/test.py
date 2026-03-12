# @Time    : 2026/3/11 15:55
# @Author  : 郑懿
# @File    : test.py.py
# @Description :

import os
import sys

import pandas as pd

from deltafq.data import DataFetcher
from deltafq.indicators import TechnicalIndicators
from deltafq.strategy import SignalGenerator

# 设置代理
os.environ['HTTP_PROXY'] = 'http://127.0.0.1:14076'
os.environ['HTTPS_PROXY'] = 'http://127.0.0.1:14076'

project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))


def compare_series(name: str, custom_series: pd.Series, talib_series: pd.Series) -> None:
    diff = pd.DataFrame(
        {"custom": custom_series, "talib": talib_series, "diff": custom_series - talib_series}
    ).dropna().head()
    print(f"\n{name} (first rows)")
    print(diff)


def compare_frame(name: str, custom_df: pd.DataFrame, talib_df: pd.DataFrame) -> None:
    diff = custom_df.subtract(talib_df).dropna().head()
    print(f"\n{name} diff (first rows)")
    print(diff)


def main():
    # 1.下载数据
    feather = DataFetcher()
    data = feather.fetch_data(symbol="PDD", start_date="2024-01-01", end_date="2025-01-01")
    print(data.tail())

    # 2.计算指标
    indicators = TechnicalIndicators()
    close = data["Close"]
    sma_fast = indicators.sma(close, period=10)
    sma_slow = indicators.sma(close, period=20)
    ema = indicators.ema(close, period=20)
    rsi = indicators.rsi(close, period=14, method="rma")
    kdj = indicators.kdj(data["High"], data["Low"], close, n=9, m1=3, m2=3, method="sma")
    boll = indicators.boll(close, period=20, std_dev=2, method="population")
    obv = indicators.obv(close, data["Volume"])

    # 3.计算信号
    signals = SignalGenerator()
    signal_table = pd.DataFrame({
        "SMA": signals.sma_signals(sma_fast, sma_slow),
        "ema": signals.ema_signals(close, ema),
        "rsi": signals.rsi_signals(rsi),
        "kdj": signals.kdj_signals(kdj),
        "boll_touch": signals.boll_signals(close, boll, method="touch"),
        "boll_cross": signals.boll_signals(close, boll),
        "obv": signals.obv_signals(obv),
    })

    signal_table["combined"] = signals.combine_signals(
        {
            "sma": signal_table["SMA"],
            "ema": signal_table["ema"],
            "rsi": signal_table["rsi"],
            "kdj": signal_table["kdj"],
            "boll_touch": signal_table["boll_touch"],
            "boll_cross": signal_table["boll_cross"],
            "obv": signal_table["obv"],
        }
    )
    print(signal_table)

    # custom = TechnicalIndicators()
    # talib = TalibIndicators()

    # """
    # EMA/RSI/ATR：使用ewm和rma的区别，ewm反应最快，对新数据更敏感。适合趋势跟踪(MACD)，rma反应最慢，对新数据不敏感，适合需要稳定性的指标(RSI)。
    # BOLL: ddof=0是总体标准差，带宽较窄，更容易触及边界。ddof=1是样本标准差，带宽较宽，信号更保守。实际交易策略 → 用 ddof=1 更稳健
    # """
    # compare_series("SMA(14)", custom.sma(data["Close"], period=14), talib.sma(data["Close"], 14))
    # compare_series("EMA(14)", custom.ema(data["Close"], period=10, method="talib"), talib.ema(data["Close"], 10))
    # compare_series("RSI(14)", custom.rsi(data["Close"], period=10, method="rma"), talib.rsi(data["Close"], 10))
    # compare_series(
    #     "ATR(14)",
    #     custom.atr(data["High"], data["Low"], data["Close"], period=9, method="rma"),
    #     talib.atr(data["High"], data["Low"], data["Close"], period=9),
    # )
    # compare_series(
    #     "OBV",
    #     custom.obv(data["Close"], data["Volume"]),
    #     talib.obv(data["Close"], data["Volume"]),
    # )
    #
    # compare_frame(
    #     "KDJ(9,3,3)",
    #     custom.kdj(data["High"], data["Low"], data["Close"], n=9, m1=3, m2=3, method="sma"),
    #     talib.kdj(data["High"], data["Low"], data["Close"], n=9, m1=3, m2=3),
    # )
    # compare_frame(
    #     "BOLL(20,2)",
    #     custom.boll(data["Close"], period=20, std_dev=2, method="population"),
    #     talib.boll(data["Close"], period=20, std_dev=2),
    # )


if __name__ == '__main__':
    main()
