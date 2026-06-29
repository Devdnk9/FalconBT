from config.backtest_config import BacktestConfig

from data.loader import SignalLoader
from data.downloader import YahooDownloader

from engine.backtest_engine import BacktestEngine

from reports.statistics import Statistics
from reports.audit import Audit
from reports.equity import Equity
from reports.drawdown import Drawdown
from reports.analytics import Analytics
from reports.score import StrategyScore
from reports.insights import Insights
from reports.exporter import ReportExporter
from reports.html_report import HTMLReport


# ==========================================================
# Configuration
# ==========================================================

config = BacktestConfig()

# ==========================================================
# Load Signals
# ==========================================================

loader = SignalLoader()

signals = loader.load(
    "input/signals/signals.csv"
)

print(f"Signals Loaded : {len(signals)}")

# ==========================================================
# Download Market Data
# ==========================================================

downloader = YahooDownloader()

market = downloader.download_signals(
    signals
)

print(f"Market Data : {len(market)}")

# ==========================================================
# Run Backtest
# ==========================================================

engine = BacktestEngine(config)

portfolio = engine.run(
    signals,
    market,
)

print()
print(portfolio)

# ==========================================================
# Statistics
# ==========================================================

stats = Statistics(
    portfolio.closed_trades
)

print(
    stats.summary()
)

# ==========================================================
# Audit
# ==========================================================

audit = Audit(
    portfolio
)

print(
    audit.summary()
)

# ==========================================================
# Equity
# ==========================================================

equity = Equity(
    trades=portfolio.closed_trades,
    initial_capital=config.initial_capital,
)

print(
    equity.summary()
)

# ==========================================================
# Drawdown
# ==========================================================

drawdown = Drawdown(
    equity
)

print(
    drawdown.summary()
)

# ==========================================================
# Analytics
# ==========================================================

analytics = Analytics(
    portfolio.closed_trades
)

print(
    analytics.summary()
)

# ==========================================================
# Strategy Score
# ==========================================================

score = StrategyScore(
    stats,
    drawdown,
)

print(
    score.summary()
)

# ==========================================================
# AI Insights
# ==========================================================

insights = Insights(
    statistics=stats,
    drawdown=drawdown,
    analytics=analytics,
    score=score,
)

print(
    insights.summary()
)

# ==========================================================
# Export Reports
# ==========================================================

exporter = ReportExporter()

exporter.export_trades(
    portfolio.closed_trades
)

exporter.export_equity(
    portfolio
)

exporter.export_analytics(
    analytics
)

exporter.export_charts(
    equity,
    analytics,
)

# ==========================================================
# HTML Report
# ==========================================================

html = HTMLReport(
    exporter.output_dir,
)

report = html.generate(
    statistics=stats,
    equity=equity,
    drawdown=drawdown,
    score=score,
)

print()
print(f"HTML Report : {report}")