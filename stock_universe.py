"""
Stock universe definitions for market scanning.
Contains lists of tickers for various indices.
"""

import pandas as pd
import requests
from typing import Optional


def get_sp500_tickers() -> list[str]:
    """
    Fetch current S&P 500 ticker list from Wikipedia.
    Falls back to a cached list if fetch fails.
    """
    try:
        url = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"
        tables = pd.read_html(url)
        df = tables[0]
        tickers = df['Symbol'].tolist()
        tickers = [t.replace('.', '-') for t in tickers]
        return tickers
    except Exception:
        return get_sp500_fallback()


def get_sp500_fallback() -> list[str]:
    """Fallback S&P 500 list (as of early 2026)."""
    return [
        "AAPL", "MSFT", "AMZN", "NVDA", "GOOGL", "GOOG", "META", "BRK-B", "UNH", "XOM",
        "LLY", "JPM", "JNJ", "V", "PG", "MA", "AVGO", "HD", "CVX", "MRK",
        "ABBV", "COST", "PEP", "KO", "ADBE", "WMT", "MCD", "CSCO", "CRM", "BAC",
        "PFE", "ACN", "TMO", "NFLX", "AMD", "ABT", "LIN", "DHR", "DIS", "ORCL",
        "CMCSA", "VZ", "INTC", "NKE", "PM", "TXN", "WFC", "COP", "NEE", "RTX",
        "UNP", "INTU", "BMY", "AMGN", "UPS", "HON", "QCOM", "IBM", "SPGI", "CAT",
        "BA", "LOW", "ELV", "GE", "SBUX", "DE", "AMAT", "NOW", "PLD", "MS",
        "BLK", "ISRG", "MDLZ", "GS", "AXP", "GILD", "LMT", "ADI", "BKNG", "TJX",
        "SYK", "VRTX", "MMC", "ADP", "REGN", "CVS", "SCHW", "PANW", "ETN", "CB",
        "LRCX", "C", "MO", "CI", "ZTS", "SO", "FI", "BDX", "DUK", "CME",
        "TMUS", "BSX", "EOG", "CL", "EQIX", "NOC", "MU", "ITW", "SLB", "AON",
        "ICE", "SNPS", "PYPL", "HUM", "WM", "CDNS", "CSX", "MCO", "PNC", "SHW",
        "ATVI", "FCX", "ORLY", "EMR", "APD", "CCI", "USB", "GD", "MAR", "PSX",
        "MMM", "MCK", "NSC", "KLAC", "FDX", "PGR", "F", "GM", "OXY", "AJG",
        "MPC", "AZO", "NXPI", "TGT", "ECL", "AEP", "HCA", "TDG", "VLO", "SRE",
        "MSCI", "D", "PCAR", "WELL", "APH", "AFL", "TRV", "HLT", "PSA", "NEM",
        "CMG", "EXC", "MCHP", "O", "AIG", "CTAS", "PXD", "JCI", "ADM", "ROP",
        "COF", "KMB", "ADSK", "MNST", "PH", "PAYX", "MET", "ROST", "IDXX", "DXCM",
        "A", "FTNT", "CARR", "KDP", "FAST", "GIS", "BK", "TEL", "OTIS", "KHC",
        "BIIB", "PRU", "AMP", "ODFL", "MRNA", "ALL", "CTSH", "VRSK", "ANET", "EW",
        "YUM", "DOW", "AME", "CPRT", "PCG", "CHTR", "EA", "HAL", "GWW", "HSY",
        "DLTR", "CSGP", "WEC", "KEYS", "IQV", "XEL", "KR", "DD", "STZ", "ED",
        "GEHC", "DHI", "VICI", "EIX", "MTD", "RMD", "WMB", "RSG", "ON", "OKE",
        "EL", "LEN", "CEG", "VMC", "ACGL", "ANSS", "EBAY", "AWK", "FANG", "CBRE",
        "HES", "PWR", "DVN", "EFX", "IT", "GPN", "ZBH", "IR", "GLW", "WTW",
        "ROK", "AVB", "HPQ", "PPG", "MLM", "TTWO", "DAL", "FTV", "TSCO", "WBD",
        "APTV", "LYB", "HPE", "ULTA", "URI", "WAB", "BRO", "K", "WST", "CDW",
        "XYL", "SBAC", "TROW", "CAH", "IFF", "MTB", "FSLR", "EQR", "ALB", "ES",
        "PPL", "RJF", "CHD", "PTC", "HBAN", "DTE", "FITB", "ARE", "FE", "VLTO",
        "AEE", "DFS", "DOV", "BR", "CLX", "CINF", "MOH", "HOLX", "STLD", "BALL",
        "EXR", "STT", "LH", "TDY", "WRB", "RF", "SWKS", "NUE", "IEX", "ILMN",
        "NTRS", "EXPD", "GPC", "STE", "COO", "BAX", "VRSN", "TER", "MAA", "CF",
        "LVS", "J", "CNP", "INVH", "FDS", "AXON", "WAT", "PKI", "DRI", "TSN",
        "WY", "MKC", "CMS", "LDOS", "SYF", "AMCR", "ATO", "PFG", "BBY", "TYL",
        "CAG", "POOL", "AES", "PODD", "IP", "NVR", "NTAP", "CFG", "SYY", "KEY",
        "LUV", "DGX", "KIM", "MAS", "ZBRA", "CE", "EVRG", "LYV", "CBOE", "SNA",
        "TRMB", "OMC", "VTRS", "NDAQ", "BXP", "DPZ", "L", "GEN", "NRG", "REG",
        "JBHT", "AVY", "SWK", "KMX", "APA", "EXPE", "EMN", "FMC", "HST", "IPG",
        "TAP", "TXT", "CRL", "UDR", "PEAK", "MGM", "AKAM", "PNR", "NI", "TECH",
        "ALLE", "LKQ", "WRK", "JKHY", "INCY", "CPT", "GRMN", "BEN", "IRM", "VTR",
        "ETSY", "BWA", "GL", "HRL", "HSIC", "HII", "TPR", "AAL", "PHM", "HAS",
        "CHRW", "WYNN", "LNT", "ROL", "CTLT", "NWSA", "CZR", "MKTX", "RHI", "AAP",
        "AIZ", "BBWI", "PAYC", "MTCH", "CPB", "FRT", "JNPR", "BIO", "QRVO", "UAL",
        "SEE", "WHR", "IVZ", "MOS", "XRAY", "DVA", "FFIV", "HWM", "PARA", "GNRC",
        "CDAY", "NWS", "CCL", "RCL", "SEDG", "CMA", "ZION", "NCLH", "RL", "ALK",
        "BF-B", "PNW", "FOXA", "FOX", "VFC", "DISH", "MHK", "LUMN"
    ]


def get_sp100_tickers() -> list[str]:
    """Get S&P 100 tickers (largest 100 companies)."""
    return [
        "AAPL", "ABBV", "ABT", "ACN", "ADBE", "AIG", "AMGN", "AMT", "AMZN", "AVGO",
        "AXP", "BA", "BAC", "BK", "BKNG", "BLK", "BMY", "BRK-B", "C", "CAT",
        "CHTR", "CL", "CMCSA", "COF", "COP", "COST", "CRM", "CSCO", "CVS", "CVX",
        "DHR", "DIS", "DOW", "DUK", "EMR", "EXC", "F", "FDX", "GD", "GE",
        "GILD", "GM", "GOOG", "GOOGL", "GS", "HD", "HON", "IBM", "INTC", "JNJ",
        "JPM", "KHC", "KO", "LIN", "LLY", "LMT", "LOW", "MA", "MCD", "MDLZ",
        "MDT", "MET", "META", "MMM", "MO", "MRK", "MS", "MSFT", "NEE", "NFLX",
        "NKE", "NVDA", "ORCL", "PEP", "PFE", "PG", "PM", "PYPL", "QCOM", "RTX",
        "SBUX", "SO", "SPG", "T", "TGT", "TMO", "TMUS", "TXN", "UNH", "UNP",
        "UPS", "USB", "V", "VZ", "WBA", "WFC", "WMT", "XOM"
    ]


def get_nasdaq100_tickers() -> list[str]:
    """Get NASDAQ 100 tickers."""
    return [
        "AAPL", "ABNB", "ADBE", "ADI", "ADP", "ADSK", "AEP", "AMAT", "AMD", "AMGN",
        "AMZN", "ANSS", "ASML", "ATVI", "AVGO", "AZN", "BIIB", "BKNG", "BKR", "CDNS",
        "CEG", "CHTR", "CMCSA", "COST", "CPRT", "CRWD", "CSCO", "CSGP", "CSX", "CTAS",
        "CTSH", "DDOG", "DLTR", "DXCM", "EA", "EBAY", "ENPH", "EXC", "FANG", "FAST",
        "FTNT", "GEHC", "GFS", "GILD", "GOOG", "GOOGL", "HON", "IDXX", "ILMN", "INTC",
        "INTU", "ISRG", "JD", "KDP", "KHC", "KLAC", "LRCX", "LCID", "LULU", "MAR",
        "MCHP", "MDLZ", "MELI", "META", "MNST", "MRNA", "MRVL", "MSFT", "MU", "NFLX",
        "NVDA", "NXPI", "ODFL", "ON", "ORLY", "PANW", "PAYX", "PCAR", "PDD", "PEP",
        "PYPL", "QCOM", "REGN", "RIVN", "ROST", "SBUX", "SGEN", "SIRI", "SNPS", "SPLK",
        "TEAM", "TMUS", "TSLA", "TXN", "VRSK", "VRTX", "WBA", "WBD", "WDAY", "XEL", "ZM", "ZS"
    ]


def get_stock_universe(universe_name: str) -> list[str]:
    """
    Get list of tickers for a given universe.
    
    Args:
        universe_name: One of 'sp500', 'sp100', 'nasdaq100', 'all'
        
    Returns:
        List of ticker symbols
    """
    if universe_name == "sp500":
        return get_sp500_tickers()
    elif universe_name == "sp100":
        return get_sp100_tickers()
    elif universe_name == "nasdaq100":
        return get_nasdaq100_tickers()
    elif universe_name == "all":
        all_tickers = set()
        all_tickers.update(get_sp500_tickers())
        all_tickers.update(get_sp100_tickers())
        all_tickers.update(get_nasdaq100_tickers())
        return list(all_tickers)
    else:
        return []
