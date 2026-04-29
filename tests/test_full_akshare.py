#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/4/29
Desc: AKShare 全功能测试用例
覆盖所有主要模块：stock, fund, futures, economic, index, bond, option 等
"""

import pytest
import asyncio
from pathlib import Path

import akshare as ak
from akshare.utils.context import get_proxies, set_proxies, ProxyContext


# ============================================================================
# 测试工具函数
# ============================================================================

def format_dataframe_info(df):
    """格式化DataFrame信息用于测试验证"""
    return {
        "rows": len(df),
        "columns": len(df.columns),
        "column_names": list(df.columns),
        "dtypes": df.dtypes.to_dict()
    }


# ============================================================================
# 测试配置
# ============================================================================

class TestConfig:
    """测试配置类"""
    # 股票代码
    STOCK_CODE_SH = "600276"  # 恒瑞医药
    STOCK_CODE_SZ = "000001"  # 平安银行
    STOCK_CODE_BJ = "430001"  # 北交所

    # 基金代码
    FUND_CODE_EM = "000001"  # 东方红

    # 日期范围
    START_DATE = "20240101"
    END_DATE = "20260428"

    # 代理配置（可选）
    PROXIES = None  # 或 {'http': 'http://127.0.0.1:7890', 'https': 'http://127.0.0.1:7890'}


# ============================================================================
# 股票模块测试 (stock)
# ============================================================================

class TestStockModule:
    """股票模块测试类"""

    def test_stock_info_a_code_name(self):
        """测试股票基础信息-A股代码名称获取"""
        df = ak.stock_info_a_code_name()
        assert df is not None
        assert len(df) > 0
        assert "code" in df.columns
        assert "name" in df.columns
        # 验证特定股票存在
        hengrui = df[df["name"].str.contains("恒瑞", na=False)]
        assert len(hengrui) > 0

    def test_stock_zh_a_spot_em(self):
        """测试A股实时行情"""
        df = ak.stock_zh_a_spot_em()
        assert df is not None
        assert len(df) > 0
        assert "代码" in df.columns

    def test_stock_zh_a_hist_tx(self):
        """测试腾讯证券K线数据"""
        df = ak.stock_zh_a_hist_tx(
            symbol="sh600276",
            start_date=TestConfig.START_DATE,
            end_date=TestConfig.END_DATE,
            adjust=""
        )
        assert df is not None
        assert len(df) > 0
        assert "date" in df.columns
        assert "open" in df.columns
        assert "close" in df.columns
        assert "high" in df.columns
        assert "low" in df.columns

    def test_stock_zh_a_hist_tx_with_adjust(self):
        """测试腾讯证券K线数据-前复权"""
        df = ak.stock_zh_a_hist_tx(
            symbol="sh600276",
            start_date="20260101",
            end_date=TestConfig.END_DATE,
            adjust="qfq"
        )
        # 前复权数据不应该全为负
        assert df is not None
        if len(df) > 0:
            assert df["close"].max() > 0 or df["close"].min() > -100

    def test_stock_zh_a_hist_min_em(self):
        """测试东方财富分钟K线数据"""
        df = ak.stock_zh_a_hist_min_em(
            symbol="600276",
            start_date="2026-04-28 09:30:00",
            end_date="2026-04-28 15:00:00",
            period="1",
            adjust=""
        )
        assert df is not None
        assert len(df) > 0

    def test_stock_board_industry_spot_em(self):
        """测试行业板块实时行情"""
        df = ak.stock_board_industry_spot_em()
        assert df is not None
        assert len(df) > 0

    def test_stock_board_concept_spot_em(self):
        """测试概念板块实时行情"""
        df = ak.stock_board_concept_spot_em()
        assert df is not None
        assert len(df) > 0

    def test_stock_individual_info_em(self):
        """测试个股信息"""
        df = ak.stock_individual_info_em(symbol="600276")
        assert df is not None
        assert len(df) > 0

    def test_stock_fund_flow(self):
        """测试资金流向"""
        df = ak.stock_individual_fund_flow(stock="600276", market="sh")
        assert df is not None

    def test_stock_hsgt_hold_stock_em(self):
        """测试沪深港通持股明细"""
        df = ak.stock_hsgt_hold_stock_em(symbol="北向", date="2026-03-31")
        assert df is not None

    def test_stock_hsgt_hol_red_zf(self):
        """测试沪深港通持股变动统计"""
        df = ak.stock_hsgt_hol_red_zf(symbol="北向", date="2026-03-31")
        assert df is not None

    def test_stock_zh_a_toshare(self):
        """测试股票转托管"""
        df = ak.stock_zh_a_toshare(date="2026-03-31")
        assert df is not None


# ============================================================================
# 股票基本面测试 (stock_fundamental)
# ============================================================================

class TestStockFundamental:
    """股票基本面测试类"""

    def test_stock_financial_report_sina_income(self):
        """测试利润表"""
        df = ak.stock_financial_report_sina(
            stock="sh600079",
            symbol="利润表"
        )
        assert df is not None
        assert len(df) > 0
        assert "报告日" in df.columns

    def test_stock_financial_report_sina_balance(self):
        """测试资产负债表"""
        df = ak.stock_financial_report_sina(
            stock="sh600079",
            symbol="资产负债表"
        )
        assert df is not None
        assert len(df) > 0

    def test_stock_financial_report_sina_cashflow(self):
        """测试现金流量表"""
        df = ak.stock_financial_report_sina(
            stock="sh600079",
            symbol="现金流量表"
        )
        assert df is not None
        assert len(df) > 0

    def test_stock_financial_analysis_indicator_em(self):
        """测试财务指标"""
        df = ak.stock_financial_analysis_indicator_em(
            symbol="600276",
            start_date="20240101",
            end_date="20260428"
        )
        assert df is not None
        assert len(df) > 0

    def test_stock_notice(self):
        """测试个股公告"""
        df = ak.stock_notice(symbol="600276", date="202603")
        assert df is not None

    def test_stock_profit_forecast_ths(self):
        """测试盈利预测"""
        df = ak.stock_profit_forecast_ths(symbol="600276")
        assert df is not None


# ============================================================================
# 基金模块测试 (fund)
# ============================================================================

class TestFundModule:
    """基金模块测试类"""

    def test_fund_open_fund_info_em(self):
        """测试公募基金基本信息"""
        df = ak.fund_open_fund_info_em(symbol="000001")
        assert df is not None
        assert len(df) > 0

    def test_fund_etf_spot_em(self):
        """测试ETF实时行情"""
        df = ak.fund_etf_spot_em()
        assert df is not None
        assert len(df) > 0

    def test_fund_etf_hist_em(self):
        """测试ETF历史K线"""
        df = ak.fund_etf_hist_em(
            symbol="510300",
            period="daily",
            start_date=TestConfig.START_DATE,
            end_date=TestConfig.END_DATE,
            adjust=""
        )
        assert df is not None
        assert len(df) > 0

    def test_fund_etf_fund_info_em(self):
        """测试ETF基金信息"""
        df = ak.fund_etf_fund_info_em(symbol="510300")
        assert df is not None

    def test_fund_individual_basic_info_xq(self):
        """测试基金基本信息-雪球"""
        df = ak.fund_individual_basic_info_xq(symbol="US504")
        # 可能为空或返回错误，这是正常的
        assert df is not None

    def test_fund_amac_manager(self):
        """测试基金管理人"""
        df = ak.fund_amac_manager()
        assert df is not None
        assert len(df) > 0

    def test_fund_amac_fund(self):
        """测试基金信息"""
        df = ak.fund_amac_fund()
        assert df is not None
        assert len(df) > 0


# ============================================================================
# 期货模块测试 (futures)
# ============================================================================

class TestFuturesModule:
    """期货模块测试类"""

    def test_futures_zh_spot(self):
        """测试国内期货实时行情"""
        df = ak.futures_zh_spot()
        assert df is not None
        assert len(df) > 0

    def test_futures_zh_daily_bar(self):
        """测试期货日线数据"""
        df = ak.futures_zh_daily_bar(symbol="IF", start_date="20260101", end_date="20260428")
        assert df is not None
        assert len(df) > 0

    def test_futures_zh_minute_em(self):
        """测试期货分钟数据"""
        df = ak.futures_zh_minute_bar(symbol="IF", start_date="2026-04-28 09:30:00", end_date="2026-04-28 15:00:00", period="1")
        assert df is not None

    def test_futures_foreign_spot(self):
        """测试外盘期货实时行情"""
        df = ak.futures_foreign_spot()
        assert df is not None
        assert len(df) > 0

    def test_futures_settlement_price(self):
        """测试期货结算价"""
        df = ak.futures_settlement_price(symbol="IF", date="2026-04-28")
        assert df is not None

    def test_futures_warehouse_receipt(self):
        """测试期货仓单"""
        df = ak.futures_warehouse_receipt(symbol="铜")
        assert df is not None


# ============================================================================
# 宏观经济模块测试 (economic)
# ============================================================================

class TestEconomicModule:
    """宏观经济模块测试类"""

    def test_macro_china_cpi(self):
        """测试中国CPI数据"""
        df = ak.macro_china_cpi()
        assert df is not None
        assert len(df) > 0

    def test_macro_china_ppi(self):
        """测试中国PPI数据"""
        df = ak.macro_china_ppi()
        assert df is not None
        assert len(df) > 0

    def test_macro_china_gdp(self):
        """测试中国GDP数据"""
        df = ak.macro_china_gdp()
        assert df is not None
        assert len(df) > 0

    def test_macro_china_m2(self):
        """测试中国M2货币供应"""
        df = ak.macro_china_m2_yearly()
        assert df is not None
        assert len(df) > 0

    def test_macro_china_lpr(self):
        """测试贷款市场报价利率"""
        df = ak.macro_china_lpr()
        assert df is not None
        assert len(df) > 0

    def test_macro_china_reserve_requirement_ratio(self):
        """测试存款准备金率"""
        df = ak.macro_china_reserve_requirement_ratio()
        assert df is not None

    def test_macro_bank_china_interest_rate(self):
        """测试中国央行利率"""
        df = ak.macro_bank_china_interest_rate()
        assert df is not None

    def test_macro_usa_cpi(self):
        """测试美国CPI数据"""
        df = ak.macro_usa_cpi()
        assert df is not None
        assert len(df) > 0

    def test_macro_usa_gdp(self):
        """测试美国GDP数据"""
        df = ak.macro_usa_gdp()
        assert df is not None

    def test_macro_usa_unemployment_rate(self):
        """测试美国失业率"""
        df = ak.macro_usa_unemployment_rate()
        assert df is not None

    def test_macro_euro_cpi_yoy(self):
        """测试欧元区CPI"""
        df = ak.macro_euro_cpi_yoy()
        assert df is not None


# ============================================================================
# 指数模块测试 (index)
# ============================================================================

class TestIndexModule:
    """指数模块测试类"""

    def test_index_zh_a_spot_em(self):
        """测试A股指数实时行情"""
        df = ak.index_zh_a_spot_em()
        assert df is not None
        assert len(df) > 0

    def test_index_zh_a_hist(self):
        """测试A股指数历史K线"""
        df = ak.index_zh_a_hist(
            symbol="000001",
            period="daily",
            start_date=TestConfig.START_DATE,
            end_date=TestConfig.END_DATE,
            adjust=""
        )
        assert df is not None
        assert len(df) > 0

    def test_index_zh_a_stock_cons(self):
        """测试指数成分股"""
        df = ak.index_zh_a_stock_cons(symbol="000001")
        assert df is not None
        assert len(df) > 0

    def test_index_global_sina(self):
        """测试全球指数-新浪"""
        df = ak.index_global_sina(symbol="普标500")
        assert df is not None

    def test_index_hsgt_navi(self):
        """测试沪深港通导航指数"""
        df = ak.index_hsgt_navi()
        assert df is not None


# ============================================================================
# 债券模块测试 (bond)
# ============================================================================

class TestBondModule:
    """债券模块测试类"""

    def test_bond_zh_spot(self):
        """测试债券实时行情"""
        df = ak.bond_zh_spot()
        assert df is not None
        assert len(df) > 0

    def test_bond_zh_histor(self):
        """测试债券历史K线"""
        df = ak.bond_zh_histor(symbol="019736", start_date="20260101", end_date="20260428")
        assert df is not None

    def test_bond_zh_cov(self):
        """测试可转债实时行情"""
        df = ak.bond_zh_cov()
        assert df is not None
        assert len(df) > 0

    def test_bond_spot_cnbs(self):
        """测试债券报价-中国债券信息网"""
        df = ak.bond_spot_cnbs()
        assert df is not None


# ============================================================================
# 期权模块测试 (option)
# ============================================================================

class TestOptionModule:
    """期权模块测试类"""

    def test_option_sse_spot(self):
        """测试上交所期权行情"""
        df = ak.option_sse_spot()
        assert df is not None
        assert len(df) > 0

    def test_option_cffex_hf(self):
        """测试中金所期权行情"""
        df = ak.option_cffex_hf()
        assert df is not None

    def test_option_commodity_sina(self):
        """测试商品期权-新浪"""
        df = ak.option_commodity_sina(symbol="铜期权")
        assert df is not None

    def test_option_zh_hist(self):
        """测试期权历史K线"""
        df = ak.option_zh_hist(symbol="10004084", start_date="20260101", end_date="20260428")
        assert df is not None


# ============================================================================
# 外汇模块测试 (forex/currency)
# ============================================================================

class TestForexModule:
    """外汇模块测试类"""

    def test_currency_spot(self):
        """测试外汇实时行情"""
        df = ak.currency_spot()
        assert df is not None
        assert len(df) > 0

    def test_currency_history(self):
        """测试外汇历史数据"""
        df = ak.currency_history(symbol="USDCNY", start_date=TestConfig.START_DATE, end_date=TestConfig.END_DATE)
        assert df is not None

    def test_fx_spot(self):
        """测试Forex实时行情"""
        df = ak.fx_spot()
        assert df is not None


# ============================================================================
# 加密货币模块测试 (crypto)
# ============================================================================

class TestCryptoModule:
    """加密货币模块测试类"""

    def test_crypto_bitcoin_cme(self):
        """测试比特币期货-CME"""
        df = ak.crypto_bitcoin_cme()
        assert df is not None

    def test_crypto_hold(self):
        """测试加密货币持仓"""
        df = ak.crypto_hold()
        assert df is not None


# ============================================================================
# 能源模块测试 (energy)
# ============================================================================

class TestEnergyModule:
    """能源模块测试类"""

    def test_energy_oil_em(self):
        """测试原油数据"""
        df = ak.energy_oil_em()
        assert df is not None

    def test_energy_carbon(self):
        """测试碳排放权数据"""
        df = ak.energy_carbon()
        assert df is not None


# ============================================================================
# 其他模块测试
# ============================================================================

class TestOtherModules:
    """其他模块测试类"""

    def test_movie_yien(self):
        """测试电影票房"""
        df = ak.movie_yien()
        assert df is not None
        assert len(df) > 0

    def test_air_zhenqi(self):
        """测试空气质量问题"""
        df = ak.air_zhenqi(city="北京")
        assert df is not None

    def test_news_stock(self):
        """测试股票新闻"""
        df = ak.news_stock()
        assert df is not None

    def test_fortune_rank(self):
        """测试财富排名"""
        df = ak.fortune_rank()
        assert df is not None


# ============================================================================
# 工具函数测试
# ============================================================================

class TestUtils:
    """工具函数测试类"""

    def test_proxy_context(self):
        """测试代理上下文管理器"""
        proxies = {"http": "http://127.0.0.1:7890", "https": "http://127.0.0.1:7890"}
        with ProxyContext(proxies):
            current = get_proxies()
            assert current == proxies
        # 退出后应该恢复
        assert get_proxies() is None

    def test_proxies_set_get(self):
        """测试代理设置和获取"""
        original = get_proxies()
        test_proxies = {"http": "http://test:8080", "https": "http://test:8080"}
        set_proxies(test_proxies)
        assert get_proxies() == test_proxies
        set_proxies(original)  # 恢复

    def test_get_ths_js(self):
        """测试获取同花顺JS文件"""
        from akshare.datasets import get_ths_js
        path = get_ths_js("ths.js")
        assert path is not None
        assert path.exists()

    def test_get_crypto_info_csv(self):
        """测试获取加密货币信息CSV"""
        from akshare.datasets import get_crypto_info_csv
        path = get_crypto_info_csv("crypto_info.zip")
        assert path is not None
        assert path.exists()


# ============================================================================
# 集成测试
# ============================================================================

class TestIntegration:
    """集成测试类"""

    def test_stock_full_workflow(self):
        """测试股票完整工作流"""
        # 1. 获取股票列表
        stocks = ak.stock_info_a_code_name()
        assert len(stocks) > 0
        # 2. 获取K线数据
        kline = ak.stock_zh_a_hist_tx(
            symbol="sh600276",
            start_date=TestConfig.START_DATE,
            end_date=TestConfig.END_DATE
        )
        assert len(kline) > 0
        # 3. 获取基本面数据
        income = ak.stock_financial_report_sina(stock="sh600079", symbol="利润表")
        assert len(income) > 0

    def test_fund_full_workflow(self):
        """测试基金完整工作流"""
        # 1. 获取ETF列表
        etfs = ak.fund_etf_spot_em()
        assert len(etfs) > 0
        # 2. 获取ETF K线
        kline = ak.fund_etf_hist_em(symbol="510300", start_date=TestConfig.START_DATE, end_date=TestConfig.END_DATE)
        assert len(kline) > 0

    def test_index_full_workflow(self):
        """测试指数完整工作流"""
        # 1. 获取指数列表
        indexes = ak.index_zh_a_spot_em()
        assert len(indexes) > 0
        # 2. 获取指数K线
        kline = ak.index_zh_a_hist(symbol="000001", start_date=TestConfig.START_DATE, end_date=TestConfig.END_DATE)
        assert len(kline) > 0


# ============================================================================
# 运行测试
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])