#!/usr/bin/env python
# -*- coding:utf-8 -*-
"""
Date: 2026/4/29
Desc: A股数据接口高可用封装
提供多个数据源的fallback机制，确保接口高可用
所有东方财富接口使用新浪/腾讯作为主数据源

主要接口:
- get_stock_spot(): A股实时行情 (新浪)
- get_stock_daily(symbol, start_date, end_date): 日K线 (腾讯优先, 新浪fallback)
- get_stock_minute(symbol, period): 分钟数据 (新浪)
- get_stock_info(symbol): 个股信息 (东方财富)
- get_stock_fund_flow(stock, market): 资金流向 (东方财富)
- get_stock_financial(stock, report_type): 财务报表 (新浪)
- get_stock_list(): 所有A股列表
"""

import pandas as pd
import time
from typing import Literal

import akshare as ak


def get_stock_spot() -> pd.DataFrame:
    """
    获取A股实时行情 - 新浪财经
    返回所有A股的实时行情数据

    :return: 实时行情DataFrame
        columns: 代码, 名称, 最新价, 涨跌额, 涨跌幅, 买入, 卖出, 昨收, 今开, 最高, 最低, 成交量, 成交额, 时间戳
    :rtype: pandas.DataFrame
    """
    try:
        return ak.stock_zh_a_spot()
    except Exception as e:
        print(f"获取实时行情失败: {e}")
        return pd.DataFrame()


def get_stock_daily(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    获取A股日K线 - 腾讯证券为主，新浪财经为备用

    :param symbol: 股票代码，如 '600276' 或 'sh600276'
    :param start_date: 开始日期，如 '20260101'
    :param end_date: 结束日期，如 '20260428'
    :return: 日K线DataFrame
        columns: date, open, close, high, low, amount
    :rtype: pandas.DataFrame
    """
    # 格式化腾讯股票代码
    if not symbol.startswith('sh') and not symbol.startswith('sz'):
        symbol = f'sh{symbol}' if symbol.startswith('6') else f'sz{symbol}'

    # 首先尝试腾讯证券
    try:
        df = ak.stock_zh_a_hist_tx(
            symbol=symbol,
            start_date=start_date,
            end_date=end_date,
            adjust=''
        )
        if df is not None and len(df) > 0:
            return df
    except Exception as e:
        print(f"腾讯日K失败: {e}")

    # 回退到新浪财经
    try:
        sina_symbol = symbol if symbol.startswith('sh') or symbol.startswith('sz') else f'sh{symbol}'
        df = ak.stock_zh_a_daily(
            symbol=sina_symbol,
            start_date=start_date,
            end_date=end_date
        )
        if df is not None and len(df) > 0:
            return df
    except Exception as e:
        print(f"新浪日K失败: {e}")

    return pd.DataFrame()


def get_stock_minute(symbol: str, period: str = '5', adjust: str = '') -> pd.DataFrame:
    """
    获取A股分钟数据 - 新浪财经

    :param symbol: 股票代码，如 'sh600276'
    :param period: 分钟周期，支持: '1', '5', '15', '30', '60'
    :param adjust: 复权类型，'' = 不复权, 'qfq' = 前复权, 'hfq' = 后复权
    :return: 分钟数据DataFrame
        columns: day, open, high, low, close, volume, amount
    :rtype: pandas.DataFrame
    """
    try:
        return ak.stock_zh_a_minute(symbol=symbol, period=period, adjust=adjust)
    except Exception as e:
        print(f"获取分钟数据失败: {e}")
        return pd.DataFrame()


def get_stock_info(symbol: str) -> pd.DataFrame:
    """
    获取个股信息 - 东方财富为主，新浪实时行情为备用

    :param symbol: 股票代码，如 '600276' 或 'sh600276'
    :return: 个股信息DataFrame
        columns: 代码, 名称, 最新价, 涨跌额, 涨跌幅, 买入, 卖出, 昨收, 今开, 最高, 最低, 成交量, 成交额, 时间戳
    :rtype: pandas.DataFrame
    """
    # 格式化股票代码
    if not symbol.startswith('sh') and not symbol.startswith('sz'):
        symbol = f'sh{symbol}' if symbol.startswith('6') else f'sz{symbol}'

    # 首先尝试东方财富
    try:
        df = ak.stock_individual_info_em(symbol=symbol.replace('sh', '').replace('sz', ''))
        if df is not None and len(df) > 0:
            return df
    except Exception as e:
        print(f"东方财富个股信息失败: {e}")

    # 回退到新浪实时行情 - 筛选单只股票
    try:
        spot_df = ak.stock_zh_a_spot()
        # 移除 sh/sz 前缀进行匹配
        plain_symbol = symbol.replace('sh', '').replace('sz', '')
        stock_info = spot_df[spot_df['代码'] == symbol]
        if len(stock_info) == 0:
            # 尝试模糊匹配
            stock_info = spot_df[spot_df['代码'].str.contains(plain_symbol, na=False)]
        if len(stock_info) > 0:
            return stock_info
    except Exception as e:
        print(f"新浪个股信息失败: {e}")

    return pd.DataFrame()


def get_stock_fund_flow(stock: str, market: str = 'sh') -> pd.DataFrame:
    """
    获取资金流向 - 东方财富

    :param stock: 股票代码，如 '600276'
    :param market: 市场，如 'sh' 或 'sz'
    :return: 资金流向DataFrame
    :rtype: pandas.DataFrame
    """
    try:
        return ak.stock_individual_fund_flow(stock=stock, market=market)
    except Exception as e:
        print(f"获取资金流向失败: {e}")
        return pd.DataFrame()


def get_stock_financial(stock: str, report_type: Literal['利润表', '资产负债表', '现金流量表'] = '利润表') -> pd.DataFrame:
    """
    获取财务报表 - 新浪财经

    :param stock: 股票代码，如 'sh600276' 或 '600276'
    :param report_type: 报表类型
        - '利润表': 利润表
        - '资产负债表': 资产负债表
        - '现金流量表': 现金流量表
    :return: 财务报表DataFrame
    :rtype: pandas.DataFrame
    """
    if not stock.startswith('sh') and not stock.startswith('sz'):
        stock = f'sh{stock}' if stock.startswith('6') else f'sz{stock}'

    try:
        return ak.stock_financial_report_sina(stock=stock, symbol=report_type)
    except Exception as e:
        print(f"获取财务报表失败: {e}")
        return pd.DataFrame()


def get_stock_list() -> pd.DataFrame:
    """
    获取所有A股股票列表

    :return: 股票列表DataFrame
        columns: code, name
    :rtype: pandas.DataFrame
    """
    try:
        return ak.stock_info_a_code_name()
    except Exception as e:
        print(f"获取股票列表失败: {e}")
        return pd.DataFrame()


def get_stock_ah_name() -> pd.DataFrame:
    """
    获取AH股对应名称

    :return: AH股名称对应表
    :rtype: pandas.DataFrame
    """
    try:
        return ak.stock_zh_ah_name()
    except Exception as e:
        print(f"获取AH名称失败: {e}")
        return pd.DataFrame()


def get_stock_gdhs(date: str = '20251231') -> pd.DataFrame:
    """
    获取股东户数数据

    :param date: 报告期，如 '20251231'
    :return: 股东户数DataFrame
    :rtype: pandas.DataFrame
    """
    try:
        return ak.stock_zh_a_gdhs(symbol=date)
    except Exception as e:
        print(f"获取股东户数失败: {e}")
        return pd.DataFrame()


def get_profit_forecast(symbol: str) -> pd.DataFrame:
    """
    获取盈利预测数据 - 同花顺

    :param symbol: 股票代码，如 '600276'
    :return: 盈利预测DataFrame
    :rtype: pandas.DataFrame
    """
    try:
        return ak.stock_profit_forecast_ths(symbol=symbol)
    except Exception as e:
        print(f"获取盈利预测失败: {e}")
        return pd.DataFrame()


# 便捷函数
def spot() -> pd.DataFrame:
    """获取A股实时行情"""
    return get_stock_spot()


def daily(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """获取A股日K线"""
    return get_stock_daily(symbol, start_date, end_date)


def minute(symbol: str, period: str = '5') -> pd.DataFrame:
    """获取A股分钟数据"""
    return get_stock_minute(symbol, period)


def info(symbol: str) -> pd.DataFrame:
    """获取个股信息"""
    return get_stock_info(symbol)


def fund_flow(stock: str, market: str = 'sh') -> pd.DataFrame:
    """获取资金流向"""
    return get_stock_fund_flow(stock, market)


def financial(stock: str, report_type: Literal['利润表', '资产负债表', '现金流量表'] = '利润表') -> pd.DataFrame:
    """获取财务报表"""
    return get_stock_financial(stock, report_type)


def list_all() -> pd.DataFrame:
    """获取所有A股列表"""
    return get_stock_list()


# 导出
__all__ = [
    'get_stock_spot',
    'get_stock_daily',
    'get_stock_minute',
    'get_stock_info',
    'get_stock_fund_flow',
    'get_stock_financial',
    'get_stock_list',
    'get_stock_ah_name',
    'get_stock_gdhs',
    'get_profit_forecast',
    # 便捷函数
    'spot',
    'daily',
    'minute',
    'info',
    'fund_flow',
    'financial',
    'list_all',
]