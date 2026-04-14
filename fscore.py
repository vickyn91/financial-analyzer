"""
Piotroski F-Score calculation module.

The F-Score is a 9-point scoring system that evaluates the financial strength
of a company based on profitability, leverage/liquidity, and operating efficiency.
"""

from dataclasses import dataclass
from typing import Optional
from data_fetcher import FinancialData


@dataclass
class FScoreResult:
    """Container for F-Score calculation results."""
    ticker: str
    total_score: int
    price_to_book: Optional[float]
    
    # Individual criteria scores (0 or 1)
    positive_roa: int = 0
    positive_cfo: int = 0
    roa_increasing: int = 0
    cfo_greater_than_ni: int = 0
    debt_decreasing: int = 0
    current_ratio_increasing: int = 0
    no_dilution: int = 0
    gross_margin_increasing: int = 0
    asset_turnover_increasing: int = 0
    
    # Calculated metrics for display
    roa_current: Optional[float] = None
    roa_previous: Optional[float] = None
    current_ratio_current: Optional[float] = None
    current_ratio_previous: Optional[float] = None
    gross_margin_current: Optional[float] = None
    gross_margin_previous: Optional[float] = None
    asset_turnover_current: Optional[float] = None
    asset_turnover_previous: Optional[float] = None
    
    # Earnings information
    company_name: Optional[str] = None
    last_earnings_date: Optional[str] = None
    next_earnings_date: Optional[str] = None
    
    error: Optional[str] = None


def calculate_fscore(data: FinancialData) -> FScoreResult:
    """
    Calculate the Piotroski F-Score for a given set of financial data.
    
    Args:
        data: FinancialData object containing all required financial metrics
        
    Returns:
        FScoreResult object with scores and calculated metrics
    """
    result = FScoreResult(
        ticker=data.ticker,
        total_score=0,
        price_to_book=data.price_to_book,
        company_name=data.company_name,
        last_earnings_date=data.last_earnings_date,
        next_earnings_date=data.next_earnings_date,
        error=data.error
    )
    
    if data.error:
        return result
    
    # Calculate intermediate metrics
    
    # ROA = Net Income / Total Assets
    roa_current = None
    roa_previous = None
    if data.net_income is not None and data.total_assets and data.total_assets > 0:
        roa_current = data.net_income / data.total_assets
        result.roa_current = roa_current
    if data.net_income_prev is not None and data.total_assets_prev and data.total_assets_prev > 0:
        roa_previous = data.net_income_prev / data.total_assets_prev
        result.roa_previous = roa_previous
    
    # Current Ratio = Current Assets / Current Liabilities
    cr_current = None
    cr_previous = None
    if data.current_assets and data.current_liabilities and data.current_liabilities > 0:
        cr_current = data.current_assets / data.current_liabilities
        result.current_ratio_current = cr_current
    if data.current_assets_prev and data.current_liabilities_prev and data.current_liabilities_prev > 0:
        cr_previous = data.current_assets_prev / data.current_liabilities_prev
        result.current_ratio_previous = cr_previous
    
    # Gross Margin = Gross Profit / Revenue
    gm_current = None
    gm_previous = None
    if data.gross_profit is not None and data.revenue and data.revenue > 0:
        gm_current = data.gross_profit / data.revenue
        result.gross_margin_current = gm_current
    if data.gross_profit_prev is not None and data.revenue_prev and data.revenue_prev > 0:
        gm_previous = data.gross_profit_prev / data.revenue_prev
        result.gross_margin_previous = gm_previous
    
    # Asset Turnover = Revenue / Total Assets
    at_current = None
    at_previous = None
    if data.revenue and data.total_assets and data.total_assets > 0:
        at_current = data.revenue / data.total_assets
        result.asset_turnover_current = at_current
    if data.revenue_prev and data.total_assets_prev and data.total_assets_prev > 0:
        at_previous = data.revenue_prev / data.total_assets_prev
        result.asset_turnover_previous = at_previous
    
    # Long-term debt ratios
    debt_ratio_current = None
    debt_ratio_previous = None
    if data.long_term_debt is not None and data.total_assets and data.total_assets > 0:
        debt_ratio_current = data.long_term_debt / data.total_assets
    if data.long_term_debt_prev is not None and data.total_assets_prev and data.total_assets_prev > 0:
        debt_ratio_previous = data.long_term_debt_prev / data.total_assets_prev
    
    # ============================================
    # PROFITABILITY CRITERIA (4 points)
    # ============================================
    
    # 1. Positive ROA
    if roa_current is not None and roa_current > 0:
        result.positive_roa = 1
    
    # 2. Positive Operating Cash Flow
    if data.operating_cash_flow is not None and data.operating_cash_flow > 0:
        result.positive_cfo = 1
    
    # 3. ROA increasing (current year > prior year)
    if roa_current is not None and roa_previous is not None and roa_current > roa_previous:
        result.roa_increasing = 1
    
    # 4. Cash Flow from Operations > Net Income (quality of earnings)
    if data.operating_cash_flow is not None and data.net_income is not None:
        if data.operating_cash_flow > data.net_income:
            result.cfo_greater_than_ni = 1
    
    # ============================================
    # LEVERAGE & LIQUIDITY CRITERIA (3 points)
    # ============================================
    
    # 5. Long-term debt ratio decreased
    if debt_ratio_current is not None and debt_ratio_previous is not None:
        if debt_ratio_current < debt_ratio_previous:
            result.debt_decreasing = 1
    elif data.long_term_debt is not None and data.long_term_debt == 0:
        # No debt is good
        result.debt_decreasing = 1
    
    # 6. Current ratio increasing
    if cr_current is not None and cr_previous is not None and cr_current > cr_previous:
        result.current_ratio_increasing = 1
    
    # 7. No new shares issued (no dilution)
    if data.shares_outstanding is not None and data.shares_outstanding_prev is not None:
        if data.shares_outstanding <= data.shares_outstanding_prev:
            result.no_dilution = 1
    elif data.shares_outstanding is not None and data.shares_outstanding_prev is None:
        # Can't compare, give benefit of doubt
        result.no_dilution = 1
    
    # ============================================
    # OPERATING EFFICIENCY CRITERIA (2 points)
    # ============================================
    
    # 8. Gross margin increasing
    if gm_current is not None and gm_previous is not None and gm_current > gm_previous:
        result.gross_margin_increasing = 1
    
    # 9. Asset turnover increasing
    if at_current is not None and at_previous is not None and at_current > at_previous:
        result.asset_turnover_increasing = 1
    
    # Calculate total score
    result.total_score = (
        result.positive_roa +
        result.positive_cfo +
        result.roa_increasing +
        result.cfo_greater_than_ni +
        result.debt_decreasing +
        result.current_ratio_increasing +
        result.no_dilution +
        result.gross_margin_increasing +
        result.asset_turnover_increasing
    )
    
    return result


def calculate_fscores(financial_data_list: list[FinancialData]) -> list[FScoreResult]:
    """
    Calculate F-Scores for multiple stocks.
    
    Args:
        financial_data_list: List of FinancialData objects
        
    Returns:
        List of FScoreResult objects
    """
    return [calculate_fscore(data) for data in financial_data_list]
