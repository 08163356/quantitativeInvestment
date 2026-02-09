"""
回测引擎模块

【知识点】
- 回测 = 用历史数据模拟交易，验证策略是否有效
- 这是量化投资中最核心的环节之一
- 注意：回测好不代表实盘一定好（过拟合风险）

【重要概念】
- 年化收益率：把收益率折算成年度，方便比较
- 最大回撤：从最高点到最低点的最大跌幅，衡量风险
- 夏普比率：(收益率-无风险利率)/波动率，衡量风险调整后的收益
- 胜率：盈利交易占比
"""

import pandas as pd
import numpy as np
from config import BACKTEST_CONFIG


class BacktestEngine:
    """
    简易回测引擎

    【设计理念】
    - 作为前端工程师，你可以把这个回测引擎理解为一个"事件处理器"
    - 它遍历每一天的数据，根据信号执行买入/卖出操作
    - 记录每笔交易和每日净值，最后计算绩效指标
    """

    def __init__(self, initial_cash: float = None, commission: float = None):
        self.initial_cash = initial_cash or BACKTEST_CONFIG["initial_cash"]
        self.commission = commission or BACKTEST_CONFIG["commission"]
        self.stamp_duty = BACKTEST_CONFIG["stamp_duty"]

    def run(self, signals: pd.DataFrame) -> dict:
        """
        运行回测

        参数:
            signals: 包含 'close', 'signal', 'position' 列的DataFrame

        返回:
            包含回测结果的字典
        """
        cash = self.initial_cash
        shares = 0
        total_value = []
        trades = []

        for i in range(len(signals)):
            date = signals.index[i]
            price = signals["close"].iloc[i]
            signal = signals["signal"].iloc[i]

            # 买入信号
            if signal == 1 and shares == 0:
                # 满仓买入（实际中不建议满仓，这里简化）
                max_shares = int(cash / (price * (1 + self.commission)))
                # A股最少买100股（1手）
                max_shares = (max_shares // 100) * 100
                if max_shares > 0:
                    cost = max_shares * price * (1 + self.commission)
                    cash -= cost
                    shares = max_shares
                    trades.append({
                        "date": date,
                        "action": "买入",
                        "price": round(price, 2),
                        "shares": shares,
                        "cost": round(cost, 2),
                        "cash_left": round(cash, 2),
                    })

            # 卖出信号
            elif signal == -1 and shares > 0:
                revenue = shares * price * (1 - self.commission - self.stamp_duty)
                cash += revenue
                trades.append({
                    "date": date,
                    "action": "卖出",
                    "price": round(price, 2),
                    "shares": shares,
                    "revenue": round(revenue, 2),
                    "cash_left": round(cash, 2),
                })
                shares = 0

            # 记录每日总资产
            total = cash + shares * price
            total_value.append({
                "date": date,
                "total_value": total,
                "cash": cash,
                "stock_value": shares * price,
            })

        # 计算绩效指标
        portfolio = pd.DataFrame(total_value).set_index("date")
        portfolio["daily_return"] = portfolio["total_value"].pct_change()
        portfolio["cumulative_return"] = portfolio["total_value"] / self.initial_cash - 1

        metrics = self._calculate_metrics(portfolio, trades)
        metrics["portfolio"] = portfolio
        metrics["trades"] = pd.DataFrame(trades)

        return metrics

    def _calculate_metrics(self, portfolio: pd.DataFrame, trades: list) -> dict:
        """
        计算绩效指标

        【核心指标解释】
        - 总收益率：最终资产 / 初始资金 - 1
        - 年化收益率：把总收益率折算到年度
        - 最大回撤：最痛苦的时刻亏了多少，越小越好
        - 夏普比率：每承担1单位风险获得多少超额收益，越大越好（>1算不错，>2算优秀）
        - 胜率：赚钱的交易占比
        """
        total_days = len(portfolio)
        if total_days == 0:
            return {"error": "没有数据"}

        final_value = portfolio["total_value"].iloc[-1]
        total_return = final_value / self.initial_cash - 1
        annual_return = (1 + total_return) ** (252 / total_days) - 1

        # 最大回撤
        cummax = portfolio["total_value"].cummax()
        drawdown = (portfolio["total_value"] - cummax) / cummax
        max_drawdown = drawdown.min()

        # 夏普比率（假设无风险利率3%）
        risk_free_rate = 0.03
        daily_excess = portfolio["daily_return"] - risk_free_rate / 252
        sharpe_ratio = np.sqrt(252) * daily_excess.mean() / daily_excess.std() if daily_excess.std() != 0 else 0

        # 交易统计
        trade_df = pd.DataFrame(trades)
        num_trades = len(trade_df[trade_df["action"] == "买入"]) if len(trade_df) > 0 else 0

        # 计算每笔交易盈亏
        win_trades = 0
        loss_trades = 0
        if len(trade_df) >= 2:
            buy_trades = trade_df[trade_df["action"] == "买入"].reset_index(drop=True)
            sell_trades = trade_df[trade_df["action"] == "卖出"].reset_index(drop=True)
            for j in range(min(len(buy_trades), len(sell_trades))):
                if sell_trades["price"].iloc[j] > buy_trades["price"].iloc[j]:
                    win_trades += 1
                else:
                    loss_trades += 1

        win_rate = win_trades / (win_trades + loss_trades) if (win_trades + loss_trades) > 0 else 0

        return {
            "初始资金": f"¥{self.initial_cash:,.0f}",
            "最终资产": f"¥{final_value:,.2f}",
            "总收益率": f"{total_return:.2%}",
            "年化收益率": f"{annual_return:.2%}",
            "最大回撤": f"{max_drawdown:.2%}",
            "夏普比率": f"{sharpe_ratio:.2f}",
            "交易次数": num_trades,
            "胜率": f"{win_rate:.2%}",
            "盈利交易": win_trades,
            "亏损交易": loss_trades,
        }


def print_backtest_result(result: dict):
    """格式化打印回测结果"""
    from tabulate import tabulate

    print("\n" + "=" * 50)
    print("          📊 回测结果报告")
    print("=" * 50)

    # 绩效指标
    metrics_data = []
    for key, value in result.items():
        if key not in ("portfolio", "trades"):
            metrics_data.append([key, value])

    print(tabulate(metrics_data, headers=["指标", "数值"], tablefmt="grid"))

    # 交易记录
    trades = result.get("trades")
    if trades is not None and len(trades) > 0:
        print(f"\n📋 交易记录（共 {len(trades)} 笔）:")
        print(tabulate(
            trades.head(20).values.tolist(),
            headers=trades.columns.tolist(),
            tablefmt="grid",
            showindex=False,
        ))
        if len(trades) > 20:
            print(f"  ... 还有 {len(trades) - 20} 笔交易未显示")
    print("=" * 50)
