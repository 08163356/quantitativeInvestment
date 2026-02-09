"""
量化交易策略模块

包含三个经典入门策略：
1. 双均线交叉策略（趋势跟踪）
2. 动量策略（追涨杀跌的量化版本）
3. 均值回归策略（布林带策略）

【知识点】
- 每个策略都实现了 generate_signals() 方法，返回买卖信号
- 信号值: 1 = 买入, -1 = 卖出, 0 = 持有不动
- 实际交易中，信号只是第一步，还需要考虑仓位管理、风险控制等
"""

import pandas as pd
import numpy as np
from config import STRATEGY_PARAMS


class MACrossStrategy:
    """
    策略一：双均线交叉策略（最经典的入门策略）

    【原理】
    - 短期均线上穿长期均线 → 买入信号（金叉）
    - 短期均线下穿长期均线 → 卖出信号（死叉）

    【逻辑】
    - 短期均线反映近期趋势，长期均线反映长期趋势
    - 金叉意味着短期走势开始强于长期走势，可能进入上升趋势
    - 死叉则相反

    【优缺点】
    - 优点：逻辑简单，能捕捉大趋势
    - 缺点：在震荡市中频繁发出假信号，会来回止损
    - 适合：趋势明显的市场环境

    【你的基金投资经验对接】
    - 很多基金定投策略也会参考均线位置
    - 比如"指数在250日均线下方加倍定投"就是均线策略的变体
    """

    def __init__(self, short_period: int = None, long_period: int = None):
        params = STRATEGY_PARAMS["ma_cross"]
        self.short_period = short_period or params["short_period"]
        self.long_period = long_period or params["long_period"]
        self.name = f"MA({self.short_period},{self.long_period})交叉策略"

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        生成交易信号

        参数:
            df: 必须包含 'close' 列的DataFrame

        返回:
            添加了信号列的DataFrame
        """
        signals = df.copy()

        # 计算均线
        signals["ma_short"] = signals["close"].rolling(window=self.short_period).mean()
        signals["ma_long"] = signals["close"].rolling(window=self.long_period).mean()

        # 生成信号
        signals["signal"] = 0
        # 金叉：短期均线从下向上穿越长期均线
        signals.loc[
            (signals["ma_short"] > signals["ma_long"]) &
            (signals["ma_short"].shift(1) <= signals["ma_long"].shift(1)),
            "signal"
        ] = 1
        # 死叉：短期均线从上向下穿越长期均线
        signals.loc[
            (signals["ma_short"] < signals["ma_long"]) &
            (signals["ma_short"].shift(1) >= signals["ma_long"].shift(1)),
            "signal"
        ] = -1

        # 持仓状态：1=持仓，0=空仓
        signals["position"] = 0
        position = 0
        for i in range(len(signals)):
            if signals["signal"].iloc[i] == 1:
                position = 1
            elif signals["signal"].iloc[i] == -1:
                position = 0
            signals.iloc[i, signals.columns.get_loc("position")] = position

        return signals


class MomentumStrategy:
    """
    策略二：动量策略

    【原理】
    - 过去一段时间涨得多的股票，未来短期内继续涨的概率较大
    - 反之亦然

    【逻辑】
    - 计算过去N天的收益率（动量值）
    - 动量值 > 0 且为正 → 买入
    - 动量值 < 0 → 卖出

    【优缺点】
    - 优点：有学术理论支撑（Jegadeesh & Titman 1993）
    - 缺点：在趋势反转时亏损巨大
    - 适合：中短期交易

    【你的基金投资经验对接】
    - 基金的"冠军魔咒"就是动量反转的例子
    - 去年的冠军基金今年往往表现平平
    """

    def __init__(self, lookback_period: int = None, hold_period: int = None):
        params = STRATEGY_PARAMS["momentum"]
        self.lookback_period = lookback_period or params["lookback_period"]
        self.hold_period = hold_period or params["hold_period"]
        self.name = f"动量策略(回看{self.lookback_period}天)"

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        signals = df.copy()

        # 计算动量：过去N天的收益率
        signals["momentum"] = signals["close"].pct_change(self.lookback_period)

        # 计算动量的移动平均，平滑信号
        signals["momentum_ma"] = signals["momentum"].rolling(window=5).mean()

        # 生成信号
        signals["signal"] = 0
        signals.loc[
            (signals["momentum_ma"] > 0) &
            (signals["momentum_ma"].shift(1) <= 0),
            "signal"
        ] = 1
        signals.loc[
            (signals["momentum_ma"] < 0) &
            (signals["momentum_ma"].shift(1) >= 0),
            "signal"
        ] = -1

        # 持仓状态
        signals["position"] = 0
        position = 0
        for i in range(len(signals)):
            if signals["signal"].iloc[i] == 1:
                position = 1
            elif signals["signal"].iloc[i] == -1:
                position = 0
            signals.iloc[i, signals.columns.get_loc("position")] = position

        return signals


class MeanReversionStrategy:
    """
    策略三：均值回归策略（布林带策略）

    【原理】
    - 价格围绕均值波动，偏离过远后会回归
    - 价格跌破下轨 → 超卖，买入
    - 价格突破上轨 → 超买，卖出

    【逻辑】
    - 布林带 = 均线 ± N倍标准差
    - 价格在布林带内波动约占95%的时间（假设正态分布）
    - 突破布林带边界是小概率事件，大概率会回归

    【优缺点】
    - 优点：在震荡市中表现很好
    - 缺点：在单边趋势行情中会逆势操作导致大亏
    - 适合：震荡市、箱体整理阶段

    【你的基金投资经验对接】
    - 基金"低买高卖"的网格交易策略就是均值回归思想
    - 当基金净值低于某个阈值时加仓，高于时减仓
    """

    def __init__(self, window: int = None, num_std: int = None):
        params = STRATEGY_PARAMS["mean_reversion"]
        self.window = window or params["window"]
        self.num_std = num_std or params["num_std"]
        self.name = f"均值回归策略(布林带{self.window},{self.num_std})"

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        signals = df.copy()

        # 计算布林带
        signals["middle"] = signals["close"].rolling(window=self.window).mean()
        signals["std"] = signals["close"].rolling(window=self.window).std()
        signals["upper"] = signals["middle"] + self.num_std * signals["std"]
        signals["lower"] = signals["middle"] - self.num_std * signals["std"]

        # 生成信号
        signals["signal"] = 0
        # 价格跌破下轨 → 买入（超卖）
        signals.loc[
            (signals["close"] < signals["lower"]) &
            (signals["close"].shift(1) >= signals["lower"].shift(1)),
            "signal"
        ] = 1
        # 价格突破上轨 → 卖出（超买）
        signals.loc[
            (signals["close"] > signals["upper"]) &
            (signals["close"].shift(1) <= signals["upper"].shift(1)),
            "signal"
        ] = -1

        # 持仓状态
        signals["position"] = 0
        position = 0
        for i in range(len(signals)):
            if signals["signal"].iloc[i] == 1:
                position = 1
            elif signals["signal"].iloc[i] == -1:
                position = 0
            signals.iloc[i, signals.columns.get_loc("position")] = position

        return signals


# ============ 策略工厂 ============

def get_strategy(name: str, **kwargs):
    """
    通过名称获取策略实例

    参数:
        name: 策略名称 "ma_cross" / "momentum" / "mean_reversion"
    """
    strategies = {
        "ma_cross": MACrossStrategy,
        "momentum": MomentumStrategy,
        "mean_reversion": MeanReversionStrategy,
    }

    if name not in strategies:
        raise ValueError(f"未知策略: {name}，可选: {list(strategies.keys())}")

    return strategies[name](**kwargs)
