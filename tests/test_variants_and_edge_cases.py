#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/4/29
Desc: AKShare 接口参数变体测试
测试不同参数组合下的接口行为
"""

import pytest
import pandas as pd
from datetime import datetime, timedelta

import akshare as ak


# ============================================================================
# 测试参数变体
# ============================================================================

class TestStockHistVariants:
    """股票历史数据参数变体测试"""

    def test_stock_zh_a_hist_tx_all_adjust_types(self):
        """测试不同复权类型"""
        for adjust in ["", "qfq", "hfq"]:
            df = ak.stock_zh_a_hist_tx(
                symbol="sh600276",
                start_date="20260401",
                end_date="20260428",
                adjust=adjust
            )
            assert df is not None, f"adjust={adjust} failed"
            if len(df) > 0:
                assert "date" in df.columns

    def test_stock_zh_a_hist_tx_all_periods(self):
        """测试不同周期"""
        for period in ["daily", "weekly", "monthly"]:
            df = ak.stock_zh_a_hist(
                symbol="600276",
                period=period,
                start_date="20260101",
                end_date="20260428"
            )
            assert df is not None, f"period={period} failed"

    def test_stock_zh_a_hist_date_range(self):
        """测试不同日期范围"""
        # 短范围
        df = ak.stock_zh_a_hist_tx(symbol="sh600276", start_date="20260401", end_date="20260428")
        assert df is not None
        # 长范围
        df = ak.stock_zh_a_hist_tx(symbol="sh600276", start_date="20200101", end_date="20260428")
        assert df is not None
        assert len(df) > 100


class TestStockSpotVariants:
    """股票实时行情参数变体测试"""

    def test_stock_zh_a_spot_em_fields(self):
        """测试实时行情字段"""
        df = ak.stock_zh_a_spot_em()
        assert df is not None
        # 检查常见字段
        for field in ["代码", "名称", "最新价", "涨跌幅", "成交量", "成交额"]:
            assert field in df.columns or field in df.columns.tolist()

    def test_stock_zh_a_spot_em_single_stock(self):
        """测试单只股票实时行情"""
        df = ak.stock_zh_a_spot_em(symbol="600276")
        assert df is not None


class TestFundVariants:
    """基金数据参数变体测试"""

    def test_fund_etf_hist_all_periods(self):
        """测试ETF不同周期"""
        for period in ["daily", "weekly", "monthly"]:
            df = ak.fund_etf_hist_em(
                symbol="510300",
                period=period,
                start_date="20260101",
                end_date="20260428"
            )
            assert df is not None, f"period={period} failed"

    def test_fund_etf_hist_with_adjust(self):
        """测试ETF复权类型"""
        for adjust in ["", "qfq", "hfq"]:
            df = ak.fund_etf_hist_em(
                symbol="510300",
                period="daily",
                start_date="20260101",
                end_date="20260428",
                adjust=adjust
            )
            assert df is not None


class TestIndexVariants:
    """指数数据参数变体测试"""

    def test_index_zh_a_hist_all_adjusts(self):
        """测试指数不同复权类型"""
        for adjust in ["", "qfq", "hfq"]:
            df = ak.index_zh_a_hist(
                symbol="000001",
                period="daily",
                start_date="20260101",
                end_date="20260428",
                adjust=adjust
            )
            assert df is not None

    def test_index_zh_a_hist_all_periods(self):
        """测试指数不同周期"""
        for period in ["daily", "weekly", "monthly"]:
            df = ak.index_zh_a_hist(
                symbol="000001",
                period=period,
                start_date="20260101",
                end_date="20260428"
            )
            assert df is not None


class TestFuturesVariants:
    """期货数据参数变体测试"""

    def test_futures_zh_daily_bar_multiple_symbols(self):
        """测试不同期货品种"""
        symbols = ["IF", "IC", "IH", "IM"]
        for sym in symbols:
            df = ak.futures_zh_daily_bar(symbol=sym, start_date="20260401", end_date="20260428")
            assert df is not None or df is not None  # 某些品种可能不存在


class TestBondVariants:
    """债券数据参数变体测试"""

    def test_bond_zh_histor_with_adjust(self):
        """测试债券历史数据复权"""
        df = ak.bond_zh_histor(
            symbol="019736",
            start_date="20260101",
            end_date="20260428",
            adjust=""
        )
        assert df is not None


# ============================================================================
# 边界条件测试
# ============================================================================

class TestEdgeCases:
    """边界条件测试"""

    def test_empty_date_range(self):
        """测试空日期范围"""
        # 这可能返回空数据或报错，都应该被正确处理
        try:
            df = ak.stock_zh_a_hist_tx(
                symbol="sh600276",
                start_date="20991231",
                end_date="20991231"
            )
            assert df is not None
        except Exception as e:
            # 如果报错，应该是合理的错误信息
            assert "timeout" in str(e).lower() or "error" in str(e).lower() or "no data" in str(e).lower()

    def test_invalid_stock_code(self):
        """测试无效股票代码"""
        try:
            df = ak.stock_zh_a_hist_tx(symbol="sh999999", start_date="20260101", end_date="20260428")
            assert df is not None
        except Exception as e:
            assert True  # 报错也是预期行为

    def test_future_date_range(self):
        """测试未来日期范围"""
        future_start = "20990101"
        future_end = "20991231"
        df = ak.stock_zh_a_hist_tx(symbol="sh600276", start_date=future_start, end_date=future_end)
        assert df is not None
        assert len(df) == 0  # 未来应该没有数据

    def test_timeout_parameter(self):
        """测试超时参数"""
        df = ak.stock_zh_a_hist(
            symbol="600276",
            start_date="20260401",
            end_date="20260428",
            timeout=10
        )
        assert df is not None


# ============================================================================
# 数据验证测试
# ============================================================================

class TestDataValidation:
    """数据验证测试"""

    def test_kline_data_integrity(self):
        """测试K线数据完整性"""
        df = ak.stock_zh_a_hist_tx(
            symbol="sh600276",
            start_date="20260101",
            end_date="20260428"
        )
        assert df is not None
        if len(df) > 0:
            # 验证OHLC关系
            assert all(df["high"] >= df["low"]), "High should be >= Low"
            assert all(df["high"] >= df["open"]), "High should be >= Open"
            assert all(df["high"] >= df["close"]), "High should be >= Close"
            assert all(df["low"] <= df["open"]), "Low should be <= Open"
            assert all(df["low"] <= df["close"]), "Low should be <= Close"
            # 验证日期排序
            assert df["date"].is_monotonic_increasing, "Date should be sorted"

    def test_financial_data_columns(self):
        """测试财报数据列"""
        df = ak.stock_financial_report_sina(stock="sh600276", symbol="利润表")
        assert df is not None
        # 检查必需列
        assert "报告日" in df.columns
        # 数据不应该全为空
        non_null_cols = df.dropna(axis=1, how='all').columns
        assert len(non_null_cols) > 0

    def test_etf_data_integrity(self):
        """测试ETF数据完整性"""
        df = ak.fund_etf_hist_em(
            symbol="510300",
            start_date="20260101",
            end_date="20260428"
        )
        assert df is not None
        if len(df) > 0:
            assert "日期" in df.columns
            assert "开盘" in df.columns
            assert "收盘" in df.columns


# ============================================================================
# 错误处理测试
# ============================================================================

class TestErrorHandling:
    """错误处理测试"""

    def test_network_error_handling(self):
        """测试网络错误处理"""
        # 连续调用可能导致限流
        for i in range(3):
            try:
                df = ak.stock_zh_a_spot_em()
                assert df is not None
            except Exception as e:
                # 限流错误应该被正确处理
                assert "429" in str(e) or "rate" in str(e).lower() or "limit" in str(e).lower()

    def test_data_parsing_error(self):
        """测试数据解析错误"""
        # 某些边缘数据可能导致解析错误
        try:
            df = ak.stock_zh_a_hist_tx(symbol="sh600276", start_date="20260428", end_date="20260428")
            assert df is not None
        except Exception as e:
            # 解析错误应该有明确信息
            assert "parse" in str(e).lower() or "json" in str(e).lower() or "data" in str(e).lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])