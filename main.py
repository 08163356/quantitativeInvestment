"""
==========================================================
  🚀 量化投资入门项目 - 主入口
==========================================================

【项目说明】
这是一个面向有编程基础的投资者的量化投资入门项目。
你可以用它来：
1. 获取真实的A股/基金行情数据
2. 学习和测试经典的量化策略
3. 回测策略在历史数据上的表现
4. 可视化分析交易信号和收益曲线

【快速开始】
1. 安装依赖: pip install -r requirements.txt
2. 运行示例: python main.py

【项目结构】
├── main.py           # 主入口（你现在看的文件）
├── config.py         # 配置文件（参数都在这里调）
├── data_fetcher.py   # 数据获取（股票、基金、指数）
├── strategies.py     # 策略模块（三个经典策略）
├── backtest.py       # 回测引擎（模拟交易）
├── visualizer.py     # 可视化（图表展示）
├── requirements.txt  # Python依赖
└── output/           # 输出的图表文件
==========================================================
"""

from data_fetcher import get_stock_data, get_fund_data, get_index_data, generate_sample_data
from strategies import MACrossStrategy, MomentumStrategy, MeanReversionStrategy, get_strategy
from backtest import BacktestEngine, print_backtest_result
from visualizer import plot_strategy_signals, plot_portfolio_performance, plot_compare_strategies


def demo_single_strategy():
    """
    🎯 Demo 1：单策略回测
    用贵州茅台测试双均线交叉策略

    这是最基础的操作流程：获取数据 → 生成信号 → 回测 → 分析
    """
    print("\n" + "=" * 60)
    print("  🎯 Demo 1：双均线交叉策略 - 单股回测")
    print("=" * 60)

    # Step 1: 获取数据
    # 先尝试获取真实数据，失败则用模拟数据
    print("\n📡 Step 1: 获取数据...")
    try:
        data = get_stock_data("600519", start_date="20240101", end_date="20251231")
        if data.empty:
            raise Exception("数据为空")
        stock_name = "贵州茅台(600519)"
    except Exception:
        print("⚠️  真实数据获取失败，使用模拟数据演示...")
        data = generate_sample_data(days=500)
        stock_name = "模拟股票"

    # Step 2: 创建策略并生成信号
    print(f"\n📊 Step 2: 应用策略到 {stock_name}...")
    strategy = MACrossStrategy(short_period=5, long_period=20)
    signals = strategy.generate_signals(data)

    buy_count = len(signals[signals["signal"] == 1])
    sell_count = len(signals[signals["signal"] == -1])
    print(f"  策略: {strategy.name}")
    print(f"  信号: {buy_count} 次买入, {sell_count} 次卖出")

    # Step 3: 回测
    print("\n💰 Step 3: 执行回测...")
    engine = BacktestEngine()
    result = engine.run(signals)
    print_backtest_result(result)

    # Step 4: 可视化
    print("\n📈 Step 4: 生成图表...")
    plot_strategy_signals(signals, strategy_name=f"{stock_name}_{strategy.name}")
    plot_portfolio_performance(result, strategy_name=f"{stock_name}_{strategy.name}",
                                benchmark=data)

    return result


def demo_compare_strategies():
    """
    🎯 Demo 2：多策略对比
    在同一只股票上对比三个策略的表现

    【意义】
    - 不同策略适合不同的市场环境
    - 没有"万能策略"，关键是理解每个策略的适用场景
    """
    print("\n" + "=" * 60)
    print("  🎯 Demo 2：三大策略对比")
    print("=" * 60)

    # 获取数据
    print("\n📡 获取数据...")
    try:
        data = get_stock_data("000001", start_date="20240101", end_date="20251231")
        if data.empty:
            raise Exception("数据为空")
        stock_name = "平安银行(000001)"
    except Exception:
        print("⚠️  真实数据获取失败，使用模拟数据演示...")
        data = generate_sample_data(days=500)
        stock_name = "模拟股票"

    # 三个策略分别回测
    strategies = {
        "双均线交叉": get_strategy("ma_cross"),
        "动量策略": get_strategy("momentum"),
        "均值回归": get_strategy("mean_reversion"),
    }

    results = {}
    engine = BacktestEngine()

    for name, strategy in strategies.items():
        signals = strategy.generate_signals(data)
        result = engine.run(signals)
        results[name] = result
        print(f"\n{'─' * 40}")
        print(f"  策略: {name}")
        print(f"  收益率: {result['总收益率']}  |  最大回撤: {result['最大回撤']}  |  夏普: {result['夏普比率']}")

    # 对比图
    print("\n📊 生成策略对比图...")
    plot_compare_strategies(results)

    return results


def demo_fund_analysis():
    """
    🎯 Demo 3：基金分析
    作为有基金投资经验的你，可以分析自己持有的基金

    【新手提示】
    - 把你持有的基金代码替换下面的代码
    - 看看你的基金历史表现如何
    """
    print("\n" + "=" * 60)
    print("  🎯 Demo 3：基金数据分析")
    print("=" * 60)

    # 热门基金列表（你可以替换成自己持有的基金）
    funds = {
        "110011": "易方达中小盘",
        "000961": "天弘沪深300ETF联接A",
        "005827": "易方达蓝筹精选",
    }

    print("\n📡 获取基金数据...")
    for code, name in funds.items():
        try:
            fund_data = get_fund_data(code)
            if fund_data.empty:
                print(f"  ⚠️ {name}({code}) 数据为空，跳过")
                continue

            # 计算关键指标
            total_return = (fund_data["nav"].iloc[-1] / fund_data["nav"].iloc[0] - 1) * 100
            max_drawdown = ((fund_data["nav"] / fund_data["nav"].cummax() - 1) * 100).min()
            annual_vol = fund_data["daily_return"].std() * (252 ** 0.5) * 100

            print(f"\n  📊 {name} ({code}):")
            print(f"     数据区间: {fund_data.index[0].strftime('%Y-%m-%d')} ~ {fund_data.index[-1].strftime('%Y-%m-%d')}")
            print(f"     累计收益: {total_return:.2f}%")
            print(f"     最大回撤: {max_drawdown:.2f}%")
            print(f"     年化波动: {annual_vol:.2f}%")

        except Exception as e:
            print(f"  ❌ {name}({code}) 获取失败: {e}")


def interactive_mode():
    """
    🎮 交互模式：按照提示一步步操作
    """
    print("\n" + "=" * 60)
    print("  🎮 量化投资学习助手 - 交互模式")
    print("=" * 60)
    print("""
    请选择要运行的示例：

    [1] 📈 单策略回测 Demo（双均线策略，推荐新手先看这个）
    [2] 📊 多策略对比 Demo（三个策略横向对比）
    [3] 💰 基金分析 Demo（分析基金表现）
    [4] 🔄 运行全部 Demo
    [5] 🛠️  自定义回测（输入股票代码和策略参数）
    [0] 退出

    """)

    while True:
        choice = input("请输入选项编号: ").strip()

        if choice == "1":
            demo_single_strategy()
        elif choice == "2":
            demo_compare_strategies()
        elif choice == "3":
            demo_fund_analysis()
        elif choice == "4":
            demo_single_strategy()
            demo_compare_strategies()
            demo_fund_analysis()
        elif choice == "5":
            custom_backtest()
        elif choice == "0":
            print("👋 再见！祝投资顺利！")
            break
        else:
            print("❌ 无效选项，请重新输入")

        print("\n" + "-" * 40)
        print("继续选择其他示例，或输入 0 退出")


def custom_backtest():
    """
    🛠️ 自定义回测：输入你想要的参数
    """
    print("\n" + "=" * 60)
    print("  🛠️  自定义回测")
    print("=" * 60)

    # 输入股票代码
    symbol = input("\n请输入股票代码（如 600519，直接回车默认 600519）: ").strip()
    if not symbol:
        symbol = "600519"

    # 选择策略
    print("\n选择策略:")
    print("  [1] 双均线交叉策略")
    print("  [2] 动量策略")
    print("  [3] 均值回归策略（布林带）")
    strategy_choice = input("请选择策略 (1/2/3，默认1): ").strip() or "1"

    strategy_map = {"1": "ma_cross", "2": "momentum", "3": "mean_reversion"}
    strategy_name = strategy_map.get(strategy_choice, "ma_cross")

    # 获取数据
    print(f"\n📡 获取 {symbol} 的数据...")
    try:
        data = get_stock_data(symbol, start_date="20240101", end_date="20251231")
        if data.empty:
            raise Exception("数据为空")
    except Exception:
        print("⚠️  获取失败，使用模拟数据")
        data = generate_sample_data(days=500)

    # 运行策略
    strategy = get_strategy(strategy_name)
    signals = strategy.generate_signals(data)

    # 回测
    engine = BacktestEngine()
    result = engine.run(signals)

    # 输出
    print_backtest_result(result)
    plot_strategy_signals(signals, strategy_name=f"{symbol}_{strategy.name}")
    plot_portfolio_performance(result, strategy_name=f"{symbol}_{strategy.name}", benchmark=data)


# ============ 主入口 ============

if __name__ == "__main__":
    print("""
    ╔══════════════════════════════════════════════════════════╗
    ║                                                          ║
    ║         🚀 量化投资入门学习项目                           ║
    ║                                                          ║
    ║    适合：有编程基础 + 投资经验的入门者                     ║
    ║    功能：数据获取 → 策略生成 → 回测验证 → 可视化分析      ║
    ║                                                          ║
    ╚══════════════════════════════════════════════════════════╝
    """)

    interactive_mode()
