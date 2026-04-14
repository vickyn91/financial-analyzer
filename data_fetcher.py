"""
Data fetcher module for retrieving financial data from yfinance.
"""

import yfinance as yf
import pandas as pd
import requests
from typing import Optional
from dataclasses import dataclass


@dataclass
class FinancialData:
    """Container for all financial data needed for F-Score calculation."""
    ticker: str
    current_price: Optional[float] = None
    book_value_per_share: Optional[float] = None
    
    # Current year data
    net_income: Optional[float] = None
    total_assets: Optional[float] = None
    operating_cash_flow: Optional[float] = None
    long_term_debt: Optional[float] = None
    current_assets: Optional[float] = None
    current_liabilities: Optional[float] = None
    shares_outstanding: Optional[float] = None
    gross_profit: Optional[float] = None
    revenue: Optional[float] = None
    
    # Prior year data (for YoY comparisons)
    net_income_prev: Optional[float] = None
    total_assets_prev: Optional[float] = None
    long_term_debt_prev: Optional[float] = None
    current_assets_prev: Optional[float] = None
    current_liabilities_prev: Optional[float] = None
    shares_outstanding_prev: Optional[float] = None
    gross_profit_prev: Optional[float] = None
    revenue_prev: Optional[float] = None
    
    # Earnings information
    last_earnings_date: Optional[str] = None
    next_earnings_date: Optional[str] = None
    company_name: Optional[str] = None
    
    error: Optional[str] = None
    
    @property
    def price_to_book(self) -> Optional[float]:
        """Calculate Price-to-Book ratio."""
        if self.current_price and self.book_value_per_share and self.book_value_per_share > 0:
            return self.current_price / self.book_value_per_share
        return None


@dataclass
class SearchResult:
    """Container for stock search results."""
    symbol: str
    name: str
    exchange: str = ""
    type: str = ""


def search_stocks(query: str, limit: int = 10) -> list[SearchResult]:
    """
    Search for stocks by company name or partial ticker.
    
    Args:
        query: Search term (company name or partial ticker)
        limit: Maximum number of results to return
        
    Returns:
        List of SearchResult objects
    """
    results = []
    
    try:
        url = "https://query2.finance.yahoo.com/v1/finance/search"
        params = {
            "q": query,
            "quotesCount": limit,
            "newsCount": 0,
            "listsCount": 0,
            "enableFuzzyQuery": True,
            "quotesQueryId": "tss_match_phrase_query"
        }
        headers = {"User-Agent": "Mozilla/5.0"}
        
        response = requests.get(url, params=params, headers=headers, timeout=5)
        data = response.json()
        
        for quote in data.get("quotes", []):
            if quote.get("quoteType") in ["EQUITY", "ETF"]:
                results.append(SearchResult(
                    symbol=quote.get("symbol", ""),
                    name=quote.get("shortname") or quote.get("longname") or quote.get("symbol", ""),
                    exchange=quote.get("exchange", ""),
                    type=quote.get("quoteType", "")
                ))
    except Exception:
        pass
    
    return results


def resolve_to_ticker(input_str: str) -> str:
    """
    Resolve an input string to a ticker symbol.
    If it looks like a ticker (short, uppercase), return as-is.
    Otherwise, search and return the best match.
    
    Args:
        input_str: User input (ticker or company name)
        
    Returns:
        Ticker symbol
    """
    input_str = input_str.strip()
    
    if len(input_str) <= 5 and input_str.replace("-", "").replace(".", "").isalpha():
        return input_str.upper()
    
    search_results = search_stocks(input_str, limit=1)
    if search_results:
        return search_results[0].symbol
    
    return input_str.upper()


def safe_get(df: pd.DataFrame, row_names: list, col_idx: int = 0) -> Optional[float]:
    """Safely extract a value from a DataFrame, trying multiple possible row names."""
    if df is None or df.empty:
        return None
    
    for name in row_names:
        if name in df.index:
            try:
                val = df.loc[name].iloc[col_idx]
                if pd.notna(val):
                    return float(val)
            except (IndexError, KeyError):
                continue
    return None


def fetch_financial_data(ticker_symbol: str) -> FinancialData:
    """
    Fetch all required financial data for a given ticker.
    
    Args:
        ticker_symbol: Stock ticker symbol (e.g., 'AAPL')
        
    Returns:
        FinancialData object containing all metrics needed for F-Score calculation
    """
    data = FinancialData(ticker=ticker_symbol.upper())
    
    try:
        ticker = yf.Ticker(ticker_symbol)
        info = ticker.info
        
        # Get current price and book value
        data.current_price = info.get('currentPrice') or info.get('regularMarketPrice')
        data.book_value_per_share = info.get('bookValue')
        
        # Get financial statements
        income_stmt = ticker.financials
        balance_sheet = ticker.balance_sheet
        cash_flow = ticker.cashflow
        
        # Current year (most recent column, index 0)
        # Prior year (second column, index 1)
        
        # Income Statement data
        data.net_income = safe_get(income_stmt, ['Net Income', 'Net Income Common Stockholders'])
        data.net_income_prev = safe_get(income_stmt, ['Net Income', 'Net Income Common Stockholders'], 1)
        
        data.revenue = safe_get(income_stmt, ['Total Revenue', 'Revenue'])
        data.revenue_prev = safe_get(income_stmt, ['Total Revenue', 'Revenue'], 1)
        
        data.gross_profit = safe_get(income_stmt, ['Gross Profit'])
        data.gross_profit_prev = safe_get(income_stmt, ['Gross Profit'], 1)
        
        # Balance Sheet data
        data.total_assets = safe_get(balance_sheet, ['Total Assets'])
        data.total_assets_prev = safe_get(balance_sheet, ['Total Assets'], 1)
        
        data.long_term_debt = safe_get(balance_sheet, ['Long Term Debt', 'Long Term Debt And Capital Lease Obligation'])
        data.long_term_debt_prev = safe_get(balance_sheet, ['Long Term Debt', 'Long Term Debt And Capital Lease Obligation'], 1)
        
        data.current_assets = safe_get(balance_sheet, ['Current Assets', 'Total Current Assets'])
        data.current_assets_prev = safe_get(balance_sheet, ['Current Assets', 'Total Current Assets'], 1)
        
        data.current_liabilities = safe_get(balance_sheet, ['Current Liabilities', 'Total Current Liabilities'])
        data.current_liabilities_prev = safe_get(balance_sheet, ['Current Liabilities', 'Total Current Liabilities'], 1)
        
        data.shares_outstanding = safe_get(balance_sheet, ['Ordinary Shares Number', 'Share Issued', 'Common Stock Shares Outstanding'])
        data.shares_outstanding_prev = safe_get(balance_sheet, ['Ordinary Shares Number', 'Share Issued', 'Common Stock Shares Outstanding'], 1)
        
        # If shares not in balance sheet, try from info
        if data.shares_outstanding is None:
            data.shares_outstanding = info.get('sharesOutstanding')
        
        # Cash Flow data
        data.operating_cash_flow = safe_get(cash_flow, ['Operating Cash Flow', 'Cash Flow From Continuing Operating Activities'])
        
        # Company name
        data.company_name = info.get('shortName') or info.get('longName') or ticker_symbol.upper()
        
        # Earnings dates
        try:
            earnings_dates = ticker.earnings_dates
            if earnings_dates is not None and not earnings_dates.empty:
                from datetime import datetime
                now = datetime.now()
                past_earnings = earnings_dates[earnings_dates.index.tz_localize(None) < now]
                future_earnings = earnings_dates[earnings_dates.index.tz_localize(None) >= now]
                
                if not past_earnings.empty:
                    data.last_earnings_date = past_earnings.index[0].strftime('%Y-%m-%d')
                if not future_earnings.empty:
                    data.next_earnings_date = future_earnings.index[-1].strftime('%Y-%m-%d')
        except Exception:
            pass
        
    except Exception as e:
        data.error = str(e)
    
    return data


def fetch_multiple_tickers(tickers: list[str]) -> list[FinancialData]:
    """
    Fetch financial data for multiple tickers.
    
    Args:
        tickers: List of ticker symbols
        
    Returns:
        List of FinancialData objects
    """
    results = []
    for ticker in tickers:
        ticker = ticker.strip().upper()
        if ticker:
            results.append(fetch_financial_data(ticker))
    return results
