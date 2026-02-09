"""
数据获取模块
使用 AKShare（免费、无需注册）获取A股和基金数据

【知识点】
- AKShare 是一个免费的金融数据接口库，数据来源于公开网站
- 获取的数据格式为 pandas DataFrame，这是量化分析的基础数据结构
- 你需要了解 OHLCV（开盘、最高、最低、收盘、成交量）这五个核心字段
"""

import akshare as ak
import pandas as pd
from datetime import datetime, timedelta


def get_stock_data(symbol: str, start_date: str = None, end_date: str = None) -> pd.DataFrame:
    """
    获取A股股票日线数据

    参数:
        symbol: 股票代码，如 "000001"（平安银行）、"600519"（贵州茅台）
        start_date: 开始日期，格式 "20230101"
        end_date: 结束日期，格式 "20231231"

    返回:
        DataFrame，包含 date, open, high, low, close, volume 等列

    【新手提示】
    - A股股票代码：6位数字
    - 60xxxx 是上交所股票，00xxxx/30xxxx 是深交所股票
    - 建议先用沪深300成分股来练习，这些都是大盘蓝筹股
    """
    if start_date is None:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
    if end_date is None:
        end_date = datetime.now().strftime("%Y%m%d")

    try:
        # akshare 获取个股日线数据
        df = ak.stock_zh_a_hist(
            symbol=symbol,
            period="daily",
            start_date=start_date,
            end_date=end_date,
            adjust="qfq"  # 前复权，消除除权除息的影响
        )

        # 统一列名为英文，方便后续处理
        df = df.rename(columns={
            "日期": "date",
            "开盘": "open",
            "收盘": "close",
            "最高": "high",
            "最低": "low",
            "成交量": "volume",
            "成交额": "amount",
            "振幅": "amplitude",
            "涨跌幅": "pct_change",
            "涨跌额": "change",
            "换手率": "turnover",
        })

        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date").sort_index()
        print(f"✅ 成功获取 {symbol} 的数据，共 {len(df)} 条记录")
        return df

    except Exception as e:
        print(f"❌ 获取股票数据失败: {e}")
        return pd.DataFrame()


def get_fund_data(fund_code: str) -> pd.DataFrame:
    """
    获取基金净值数据

    参数:
        fund_code: 基金代码，如 "110011"（易方达中小盘）、"000961"（天弘沪深300）

    返回:
        DataFrame，包含日期、单位净值、累计净值、日增长率

    【新手提示】
    - 作为有基金投资经验的你，这个接口可以帮你回测你持有的基金
    - 单位净值：当前每份基金的价格
    - 累计净值：考虑分红后的总价值，更能反映基金的真实收益
    """
    try:
        df = ak.fund_open_fund_info_em(symbol=fund_code, indicator="累计净值走势")
        df.columns = ["date", "nav"]  # nav = Net Asset Value 净资产值
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date").sort_index()
        # 计算日收益率
        df["daily_return"] = df["nav"].pct_change()
        print(f"✅ 成功获取基金 {fund_code} 的数据，共 {len(df)} 条记录")
        return df

    except Exception as e:
        print(f"❌ 获取基金数据失败: {e}")
        return pd.DataFrame()


def get_index_data(symbol: str = "000300", start_date: str = None, end_date: str = None) -> pd.DataFrame:
    """
    获取指数数据（如沪深300、上证指数）

    参数:
        symbol: 指数代码
            - "000300" 沪深300（最常用的基准指数）
            - "000001" 上证指数
            - "399006" 创业板指

    【新手提示】
    - 指数数据常用作"基准"，用来衡量你的策略是否跑赢了大盘
    - 如果你的策略连沪深300都跑不赢，那不如直接买指数基金
    """
    if start_date is None:
        start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
    if end_date is None:
        end_date = datetime.now().strftime("%Y%m%d")

    try:
        df = ak.stock_zh_index_daily(symbol=f"sh{symbol}")
        df = df.rename(columns={
            "date": "date",
            "open": "open",
            "close": "close",
            "high": "high",
            "low": "low",
            "volume": "volume",
        })
        df["date"] = pd.to_datetime(df["date"])
        df = df.set_index("date").sort_index()
        df = df[start_date:end_date]
        print(f"✅ 成功获取指数 {symbol} 的数据，共 {len(df)} 条记录")
        return df

    except Exception as e:
        print(f"❌ 获取指数数据失败: {e}")
        return pd.DataFrame()


def get_stock_list() -> pd.DataFrame:
    """
    获取A股股票列表

    【新手提示】
    - 刚入门建议先关注沪深300成分股
    - 这些股票流动性好、数据质量高，适合策略测试
    """
    try:
        df = ak.stock_zh_a_spot_em()
        df = df[["代码", "名称", "最新价", "涨跌幅", "总市值"]].copy()
        df.columns = ["code", "name", "price", "pct_change", "market_cap"]
        print(f"✅ 成功获取股票列表，共 {len(df)} 只股票")
        return df
    except Exception as e:
        print(f"❌ 获取股票列表失败: {e}")
        return pd.DataFrame()


# ============ 辅助函数 ============

def generate_sample_data(days: int = 252) -> pd.DataFrame:
    """
    生成模拟股票数据（离线测试用，不需要网络）

    参数:
        days: 生成的天数，252约为一年交易日

    【新手提示】
    - 当网络不通或者API有问题时，可以用这个函数生成模拟数据
    - 模拟数据使用几何布朗运动模型，这是金融学中最基础的股价模型
    - 真实市场比这复杂得多，但用来测试代码逻辑足够了
    """
    import numpy as np

    np.random.seed(42)
    dates = pd.bdate_range(end=datetime.now(), periods=days)

    # 几何布朗运动模拟股价
    initial_price = 50.0
    daily_returns = np.random.normal(0.0005, 0.02, days)  # 均值0.05%，标准差2%
    prices = initial_price * np.cumprod(1 + daily_returns)

    df = pd.DataFrame({
        "open": prices * (1 + np.random.uniform(-0.01, 0.01, days)),
        "high": prices * (1 + np.abs(np.random.normal(0, 0.015, days))),
        "low": prices * (1 - np.abs(np.random.normal(0, 0.015, days))),
        "close": prices,
        "volume": np.random.randint(100000, 10000000, days).astype(float),
    }, index=dates)

    df.index.name = "date"
    print(f"✅ 生成模拟数据，共 {len(df)} 条记录")
    return df
