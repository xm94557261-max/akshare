#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/4/29
Desc: yfinance 数据接口封装
提供美股、港股、A股等全球股票数据
"""

import pandas as pd
from typing import Literal, Optional
from datetime import datetime

import yfinance as yf


def _format_yf_ticker(symbol: str) -> str:
    """
    格式化股票代码为 yfinance 格式

    :param symbol: 股票代码，如 '600276', 'sh600276', '000001.SZ', '0700.HK', 'AAPL'
    :return: yfinance 格式的股票代码
    """
    symbol = str(symbol).strip().upper()

    # 已经是完整格式，保持原样
    if '.SS' in symbol or '.SZ' in symbol or '.BJ' in symbol or '.HK' in symbol:
        return symbol

    # 移除 sh/sz 前缀
    plain = symbol.replace('SH', '').replace('SZ', '').replace('sh', '').replace('sz', '')

    # 判断市场
    if plain.startswith('6'):
        return f"{plain}.SS"  # 上海
    elif plain.startswith(('0', '3')):
        return f"{plain}.SZ"  # 深圳
    elif plain.startswith(('8', '4')):
        return f"{plain}.BJ"  # 北京
    else:
        # 其他情况当作美股处理
        return plain


def get_yf_spot(symbol: str) -> pd.DataFrame:
    """
    获取实时行情 - yfinance

    :param symbol: 股票代码，如 '600276.SS' 或 '600276' (会自动转换)
    :return: 实时行情 dict
    """
    try:
        ticker = yf.Ticker(_format_yf_ticker(symbol))
        info = ticker.info
        return {
            'symbol': symbol,
            'name': info.get('longName', info.get('shortName', '')),
            'price': info.get('currentPrice', info.get('regularMarketPrice', None)),
            'open': info.get('open', None),
            'high': info.get('dayHigh', None),
            'low': info.get('dayLow', None),
            'close': info.get('currentPrice', info.get('regularMarketPrice', None)),
            'volume': info.get('volume', None),
            'market_cap': info.get('marketCap', None),
            'pe': info.get('trailingPE', None),
            'pb': info.get('priceToBook', None),
        }
    except Exception as e:
        print(f"yfinance 获取实时行情失败: {e}")
        return {}


def get_yf_daily(
    symbol: str,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None,
    period: str = "1mo",
    adjust: bool = True
) -> pd.DataFrame:
    """
    获取日K线数据 - yfinance

    :param symbol: 股票代码，如 '600276.SS' 或 '600276'
    :param start_date: 开始日期，如 '2024-01-01'
    :param end_date: 结束日期，如 '2024-12-31'
    :param period: 数据周期，如 '1mo', '1y', '5y', 'max'
    :param adjust: 是否前复权
    :return: 日K线DataFrame
        columns: Date, Open, High, Low, Close, Volume, Dividends, Stock Splits
    """
    try:
        ticker = yf.Ticker(_format_yf_ticker(symbol))

        if start_date and end_date:
            # 使用日期范围
            df = ticker.history(start=start_date, end=end_date, auto_adjust=adjust)
        else:
            # 使用周期
            df = ticker.history(period=period, auto_adjust=adjust)

        if df is not None and len(df) > 0:
            df = df.reset_index()
            df.columns = [c.replace('Date', 'date').replace('Open', 'open').replace('High', 'high')
                          .replace('Low', 'low').replace('Close', 'close').replace('Volume', 'volume')
                          .lower() for c in df.columns]
            return df
        return pd.DataFrame()
    except Exception as e:
        print(f"yfinance 获取日K失败: {e}")
        return pd.DataFrame()


def get_yf_info(symbol: str) -> dict:
    """
    获取股票详细信息 - yfinance

    :param symbol: 股票代码
    :return: 股票信息 dict
    """
    try:
        ticker = yf.Ticker(_format_yf_ticker(symbol))
        return ticker.info
    except Exception as e:
        print(f"yfinance 获取信息失败: {e}")
        return {}


def get_yf_financials(symbol: str) -> pd.DataFrame:
    """
    获取财务报表 (利润表) - yfinance

    :param symbol: 股票代码
    :return: 利润表 DataFrame
    """
    try:
        ticker = yf.Ticker(_format_yf_ticker(symbol))
        df = ticker.financials
        if df is not None:
            df = df.reset_index()
            df.columns = ['日期'] + list(df.columns[1:])
        return df if df is not None else pd.DataFrame()
    except Exception as e:
        print(f"yfinance 获取利润表失败: {e}")
        return pd.DataFrame()


def get_yf_balance_sheet(symbol: str) -> pd.DataFrame:
    """
    获取资产负债表 - yfinance

    :param symbol: 股票代码
    :return: 资产负债表 DataFrame
    """
    try:
        ticker = yf.Ticker(_format_yf_ticker(symbol))
        df = ticker.balance_sheet
        if df is not None:
            df = df.reset_index()
            df.columns = ['日期'] + list(df.columns[1:])
        return df if df is not None else pd.DataFrame()
    except Exception as e:
        print(f"yfinance 获取资产负债表失败: {e}")
        return pd.DataFrame()


def get_yf_cashflow(symbol: str) -> pd.DataFrame:
    """
    获取现金流量表 - yfinance

    :param symbol: 股票代码
    :return: 现金流量表 DataFrame
    """
    try:
        ticker = yf.Ticker(_format_yf_ticker(symbol))
        df = ticker.cashflow
        if df is not None:
            df = df.reset_index()
            df.columns = ['日期'] + list(df.columns[1:])
        return df if df is not None else pd.DataFrame()
    except Exception as e:
        print(f"yfinance 获取现金流量表失败: {e}")
        return pd.DataFrame()


def get_yf_holders(symbol: str) -> dict:
    """
    获取主要股东信息 - yfinance

    :param symbol: 股票代码
    :return: 股东信息 dict
    """
    try:
        ticker = yf.Ticker(_format_yf_ticker(symbol))
        return {
            'major_holders': ticker.major_holders,
            'institutional_holders': ticker.institutional_holders,
        }
    except Exception as e:
        print(f"yfinance 获取股东信息失败: {e}")
        return {}


def get_yf_fundamentals(symbol: str) -> dict:
    """
    获取完整基本面数据 - yfinance

    :param symbol: 股票代码
    :return: 包含所有财务数据的 dict
    """
    try:
        ticker = yf.Ticker(_format_yf_ticker(symbol))
        info = ticker.info

        fundamentals = {
            # 基本信息
            'symbol': symbol,
            'name': info.get('longName', ''),
            'sector': info.get('sector', ''),
            'industry': info.get('industry', ''),
            'market_cap': info.get('marketCap', 0),
            'pe_ratio': info.get('trailingPE', None),
            'forward_pe': info.get('forwardPE', None),
            'pb_ratio': info.get('priceToBook', None),
            'ps_ratio': info.get('priceToSalesTrailing12Months', None),
            'peg_ratio': info.get('trailingPegRatio', None),

            # 估值
            'revenue': info.get('totalRevenue', 0),
            'gross_margins': info.get('grossMargins', 0),
            'operating_margins': info.get('operatingMargins', 0),
            'profit_margins': info.get('profitMargins', 0),

            # 每股数据
            'eps': info.get('trailingEps', 0),
            'forward_eps': info.get('forwardEps', 0),
            'book_value': info.get('bookValue', 0),
            'dividend_yield': info.get('dividendYield', 0),

            # 交易数据
            'current_price': info.get('currentPrice', 0),
            '52w_high': info.get('fiftyTwoWeekHigh', 0),
            '52w_low': info.get('fiftyTwoWeekLow', 0),
            '50d_avg': info.get('fiftyDayAverage', 0),
            '200d_avg': info.get('twoHundredDayAverage', 0),

            # 市场状态
            'exchange': info.get('exchange', ''),
            'currency': info.get('currency', ''),
        }
        return fundamentals
    except Exception as e:
        print(f"yfinance 获取基本面数据失败: {e}")
        return {}


# 便捷函数
def spot(symbol: str) -> dict:
    """获取实时行情"""
    return get_yf_spot(symbol)


def daily(symbol: str, start_date: str = None, end_date: str = None, period: str = "1mo") -> pd.DataFrame:
    """获取日K线"""
    return get_yf_daily(symbol, start_date, end_date, period)


def info(symbol: str) -> dict:
    """获取股票信息"""
    return get_yf_info(symbol)


def financials(symbol: str) -> pd.DataFrame:
    """获取利润表"""
    return get_yf_financials(symbol)


def balance_sheet(symbol: str) -> pd.DataFrame:
    """获取资产负债表"""
    return get_yf_balance_sheet(symbol)


def cashflow(symbol: str) -> pd.DataFrame:
    """获取现金流量表"""
    return get_yf_cashflow(symbol)


def fundamentals(symbol: str) -> dict:
    """获取完整基本面数据"""
    return get_yf_fundamentals(symbol)


# 导出
__all__ = [
    'get_yf_spot',
    'get_yf_daily',
    'get_yf_info',
    'get_yf_financials',
    'get_yf_balance_sheet',
    'get_yf_cashflow',
    'get_yf_holders',
    'get_yf_fundamentals',
    # 便捷函数
    'spot',
    'daily',
    'info',
    'financials',
    'balance_sheet',
    'cashflow',
    'fundamentals',
]