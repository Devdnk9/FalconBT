from config.backtest_config import BacktestConfig

from data.loader import SignalLoader
from data.downloader import YahooDownloader

from engine.backtest_engine import BacktestEngine


config = BacktestConfig()

loader = SignalLoader()

signals = loader.load(
    "input/signals/signals.csv"
)

signals = signals[:100]

print(f"Signals Loaded : {len(signals)}")

downloader = YahooDownloader()

market = downloader.download_signals(
    signals
)

print(f"Market Data : {len(market)}")

engine = BacktestEngine(config)

portfolio = engine.run(
    signals,
    market,
)

print()
print(portfolio)

from reports.statistics import Statistics

stats = Statistics(
    portfolio.closed_trades
)

print(stats.summary())

stats = Statistics(
    portfolio.closed_trades
)

print(stats.summary())

from reports.exporter import ReportExporter

exporter = ReportExporter()

exporter.export_trades(
    portfolio.closed_trades
)

exporter.export_equity(
    portfolio
)