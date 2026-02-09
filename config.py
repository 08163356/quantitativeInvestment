"""
量化投资项目配置文件
"""

# ============ 数据源配置 ============
# AKShare: 免费开源，无需注册，推荐入门使用
# Tushare: 需要注册获取token，数据更全面
TUSHARE_TOKEN = ""  # 如需使用tushare，在 https://tushare.pro 注册获取

# ============ 回测配置 ============
BACKTEST_CONFIG = {
    "initial_cash": 100000,     # 初始资金 10万
    "commission": 0.0003,       # 手续费率 万三
    "stamp_duty": 0.001,        # 印花税 千一（卖出时收取）
    "slippage": 0.002,          # 滑点 0.2%
}

# ============ 策略默认参数 ============
STRATEGY_PARAMS = {
    "ma_cross": {
        "short_period": 5,      # 短期均线周期
        "long_period": 20,      # 长期均线周期
    },
    "momentum": {
        "lookback_period": 20,  # 动量回看周期
        "hold_period": 5,       # 持有周期
    },
    "mean_reversion": {
        "window": 20,           # 布林带窗口
        "num_std": 2,           # 标准差倍数
    },
}

# ============ 输出配置 ============
OUTPUT_DIR = "output"           # 输出目录
CHART_STYLE = "seaborn-v0_8"   # matplotlib样式
