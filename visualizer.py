"""
可视化模块

【知识点】
- 作为前端工程师，可视化对你来说应该不陌生
- 这里用 matplotlib 做静态图表，plotly 做交互式图表
- 量化分析中，可视化能帮你直观理解策略表现
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
import os
from config import OUTPUT_DIR

# 设置中文字体
matplotlib.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS"]
matplotlib.rcParams["axes.unicode_minus"] = False


def ensure_output_dir():
    """确保输出目录存在"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def plot_strategy_signals(signals: pd.DataFrame, strategy_name: str = "策略", save: bool = True):
    """
    绘制策略信号图：K线 + 均线 + 买卖点标记

    【图表说明】
    - 上方：股价走势和买卖信号
    - 下方：成交量
    - 绿色三角 ▲ = 买入点
    - 红色三角 ▼ = 卖出点
    """
    ensure_output_dir()

    fig, axes = plt.subplots(2, 1, figsize=(16, 10), height_ratios=[3, 1],
                              gridspec_kw={"hspace": 0.3})

    # === 上图：价格和信号 ===
    ax1 = axes[0]
    ax1.plot(signals.index, signals["close"], label="收盘价", color="#333333", linewidth=1.5)

    # 绘制均线（如果有的话）
    if "ma_short" in signals.columns:
        ax1.plot(signals.index, signals["ma_short"], label="短期均线", color="#FF6B6B",
                 linewidth=1, linestyle="--")
    if "ma_long" in signals.columns:
        ax1.plot(signals.index, signals["ma_long"], label="长期均线", color="#4ECDC4",
                 linewidth=1, linestyle="--")
    if "upper" in signals.columns:
        ax1.plot(signals.index, signals["upper"], label="布林上轨", color="#FF6B6B",
                 linewidth=0.8, linestyle=":")
        ax1.plot(signals.index, signals["lower"], label="布林下轨", color="#4ECDC4",
                 linewidth=0.8, linestyle=":")
        ax1.fill_between(signals.index, signals["upper"], signals["lower"],
                         alpha=0.1, color="#95E1D3")

    # 标记买卖点
    buy_signals = signals[signals["signal"] == 1]
    sell_signals = signals[signals["signal"] == -1]
    ax1.scatter(buy_signals.index, buy_signals["close"], marker="^", color="#00C851",
                s=100, label="买入", zorder=5)
    ax1.scatter(sell_signals.index, sell_signals["close"], marker="v", color="#FF4444",
                s=100, label="卖出", zorder=5)

    ax1.set_title(f"📈 {strategy_name} - 交易信号图", fontsize=14, fontweight="bold")
    ax1.set_ylabel("价格")
    ax1.legend(loc="upper left", fontsize=9)
    ax1.grid(True, alpha=0.3)

    # === 下图：成交量 ===
    if "volume" in signals.columns:
        ax2 = axes[1]
        colors = ["#FF4444" if signals["close"].iloc[i] < signals["close"].iloc[i - 1]
                  else "#00C851" for i in range(1, len(signals))]
        colors.insert(0, "#00C851")
        ax2.bar(signals.index, signals["volume"], color=colors, alpha=0.6, width=0.8)
        ax2.set_ylabel("成交量")
        ax2.set_title("成交量", fontsize=10)
        ax2.grid(True, alpha=0.3)

    plt.tight_layout()

    if save:
        filepath = os.path.join(OUTPUT_DIR, f"{strategy_name}_signals.png")
        plt.savefig(filepath, dpi=150, bbox_inches="tight")
        print(f"📊 信号图已保存: {filepath}")

    plt.show()


def plot_portfolio_performance(result: dict, strategy_name: str = "策略",
                                benchmark: pd.DataFrame = None, save: bool = True):
    """
    绘制组合绩效图

    【图表说明】
    - 第一行左：累计收益曲线（vs 基准）
    - 第一行右：每日收益分布
    - 第二行左：回撤曲线
    - 第二行右：滚动夏普比率
    """
    ensure_output_dir()

    portfolio = result["portfolio"]
    fig, axes = plt.subplots(2, 2, figsize=(16, 10))

    # === 1. 累计收益曲线 ===
    ax1 = axes[0, 0]
    ax1.plot(portfolio.index, portfolio["cumulative_return"] * 100,
             label=strategy_name, color="#667EEA", linewidth=2)

    if benchmark is not None and len(benchmark) > 0:
        bench_return = benchmark["close"] / benchmark["close"].iloc[0] - 1
        ax1.plot(bench_return.index, bench_return * 100,
                 label="基准(买入持有)", color="#999999", linewidth=1.5, linestyle="--")

    ax1.axhline(y=0, color="black", linewidth=0.5)
    ax1.set_title("累计收益率 (%)", fontsize=12, fontweight="bold")
    ax1.set_ylabel("收益率 (%)")
    ax1.legend()
    ax1.grid(True, alpha=0.3)

    # === 2. 每日收益分布 ===
    ax2 = axes[0, 1]
    daily_returns = portfolio["daily_return"].dropna()
    ax2.hist(daily_returns * 100, bins=50, color="#667EEA", alpha=0.7, edgecolor="white")
    ax2.axvline(x=daily_returns.mean() * 100, color="red", linestyle="--",
                label=f"均值: {daily_returns.mean() * 100:.3f}%")
    ax2.set_title("日收益率分布", fontsize=12, fontweight="bold")
    ax2.set_xlabel("日收益率 (%)")
    ax2.set_ylabel("频次")
    ax2.legend()
    ax2.grid(True, alpha=0.3)

    # === 3. 回撤曲线 ===
    ax3 = axes[1, 0]
    cummax = portfolio["total_value"].cummax()
    drawdown = (portfolio["total_value"] - cummax) / cummax * 100
    ax3.fill_between(drawdown.index, drawdown, 0, color="#FF6B6B", alpha=0.5)
    ax3.plot(drawdown.index, drawdown, color="#FF4444", linewidth=1)
    ax3.set_title(f"回撤曲线 (最大回撤: {drawdown.min():.2f}%)", fontsize=12, fontweight="bold")
    ax3.set_ylabel("回撤 (%)")
    ax3.grid(True, alpha=0.3)

    # === 4. 资产变化 ===
    ax4 = axes[1, 1]
    ax4.plot(portfolio.index, portfolio["total_value"], color="#667EEA", linewidth=1.5)
    ax4.axhline(y=portfolio["total_value"].iloc[0], color="gray", linestyle="--", alpha=0.5)
    ax4.set_title("总资产变化", fontsize=12, fontweight="bold")
    ax4.set_ylabel("资产 (¥)")
    ax4.grid(True, alpha=0.3)

    fig.suptitle(f"📊 {strategy_name} - 回测绩效报告", fontsize=16, fontweight="bold", y=1.02)
    plt.tight_layout()

    if save:
        filepath = os.path.join(OUTPUT_DIR, f"{strategy_name}_performance.png")
        plt.savefig(filepath, dpi=150, bbox_inches="tight")
        print(f"📊 绩效图已保存: {filepath}")

    plt.show()


def plot_compare_strategies(results: dict, save: bool = True):
    """
    多策略对比图

    参数:
        results: {策略名: 回测结果} 的字典
    """
    ensure_output_dir()

    fig, ax = plt.subplots(figsize=(14, 7))

    colors = ["#667EEA", "#FF6B6B", "#4ECDC4", "#FFE66D", "#95E1D3"]

    for idx, (name, result) in enumerate(results.items()):
        portfolio = result["portfolio"]
        color = colors[idx % len(colors)]
        ax.plot(portfolio.index, portfolio["cumulative_return"] * 100,
                label=f"{name} ({result['总收益率']})",
                color=color, linewidth=2)

    ax.axhline(y=0, color="black", linewidth=0.5)
    ax.set_title("📊 策略对比 - 累计收益率", fontsize=14, fontweight="bold")
    ax.set_ylabel("累计收益率 (%)")
    ax.set_xlabel("日期")
    ax.legend(fontsize=10)
    ax.grid(True, alpha=0.3)
    plt.tight_layout()

    if save:
        filepath = os.path.join(OUTPUT_DIR, "strategy_comparison.png")
        plt.savefig(filepath, dpi=150, bbox_inches="tight")
        print(f"📊 对比图已保存: {filepath}")

    plt.show()
