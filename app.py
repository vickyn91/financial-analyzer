"""
Financial F-Score Analyzer - Streamlit Application

A web app that analyzes stocks using the Piotroski F-Score and visualizes
them on a Price-to-Book scatter chart.
"""

import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import time
import json
import os
from datetime import datetime, timedelta

from data_fetcher import fetch_multiple_tickers, fetch_financial_data, search_stocks, resolve_to_ticker
from fscore import calculate_fscores, calculate_fscore, FScoreResult
from stock_universe import get_stock_universe


CACHE_FILE = "market_scan_cache.json"
CACHE_EXPIRY_HOURS = 24


def load_cache():
    """Load cached scan results if they exist and aren't expired."""
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, 'r') as f:
                cache = json.load(f)
            cache_time = datetime.fromisoformat(cache.get('timestamp', '2000-01-01'))
            if datetime.now() - cache_time < timedelta(hours=CACHE_EXPIRY_HOURS):
                return cache.get('results', []), cache.get('timestamp')
        except Exception:
            pass
    return None, None


def save_cache(results):
    """Save scan results to cache."""
    cache_data = {
        'timestamp': datetime.now().isoformat(),
        'results': results
    }
    try:
        with open(CACHE_FILE, 'w') as f:
            json.dump(cache_data, f)
    except Exception:
        pass


def get_color(score):
    """Get color based on F-Score."""
    if score >= 8:
        return "green"
    elif score >= 5:
        return "orange"
    else:
        return "red"


def calculate_value_score(result):
    """Higher F-Score and lower P/B = better value score."""
    if isinstance(result, dict):
        pb = result.get('price_to_book')
        score = result.get('total_score', 0)
    else:
        pb = result.price_to_book
        score = result.total_score
    
    if pb is None or pb <= 0:
        return -999
    pb_score = 1 / pb
    return score + pb_score


def display_top_picks(results, title="Top Value Picks"):
    """Display the top value picks section."""
    st.subheader(title)
    st.markdown("*Stocks ranked by highest F-Score and lowest Price-to-Book ratio*")
    
    if isinstance(results[0], dict):
        ranked = sorted(results, key=calculate_value_score, reverse=True)[:10]
        
        for i, r in enumerate(ranked, 1):
            ticker = r['ticker']
            yahoo_earnings_url = f"https://finance.yahoo.com/quote/{ticker}/analysis"
            sec_filings_url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={ticker}&type=10-&dateb=&owner=include&count=40"
            
            col_rank, col_info, col_metrics, col_links = st.columns([0.5, 2, 2, 2])
            
            with col_rank:
                score = r['total_score']
                if score >= 8:
                    st.markdown(f"### {i}. 🟢")
                elif score >= 5:
                    st.markdown(f"### {i}. 🟠")
                else:
                    st.markdown(f"### {i}. 🔴")
            
            with col_info:
                company_display = r.get('company_name') or ticker
                st.markdown(f"**{company_display}** ({ticker})")
                st.caption(f"F-Score: **{r['total_score']}**/9 | P/B: **{r['price_to_book']:.2f}**")
            
            with col_metrics:
                earnings_info = []
                if r.get('last_earnings_date'):
                    earnings_info.append(f"Last earnings: {r['last_earnings_date']}")
                if r.get('next_earnings_date'):
                    earnings_info.append(f"Next earnings: {r['next_earnings_date']}")
                if earnings_info:
                    st.caption(" | ".join(earnings_info))
                else:
                    st.caption("Earnings dates not available")
            
            with col_links:
                st.markdown(f"[Yahoo Finance Earnings]({yahoo_earnings_url}) | [SEC Filings]({sec_filings_url})")
            
            st.divider()
    else:
        ranked = sorted(results, key=calculate_value_score, reverse=True)[:10]
        
        for i, r in enumerate(ranked, 1):
            yahoo_earnings_url = f"https://finance.yahoo.com/quote/{r.ticker}/analysis"
            sec_filings_url = f"https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK={r.ticker}&type=10-&dateb=&owner=include&count=40"
            
            col_rank, col_info, col_metrics, col_links = st.columns([0.5, 2, 2, 2])
            
            with col_rank:
                if r.total_score >= 8:
                    st.markdown(f"### {i}. 🟢")
                elif r.total_score >= 5:
                    st.markdown(f"### {i}. 🟠")
                else:
                    st.markdown(f"### {i}. 🔴")
            
            with col_info:
                company_display = r.company_name if r.company_name else r.ticker
                st.markdown(f"**{company_display}** ({r.ticker})")
                st.caption(f"F-Score: **{r.total_score}**/9 | P/B: **{r.price_to_book:.2f}**")
            
            with col_metrics:
                earnings_info = []
                if r.last_earnings_date:
                    earnings_info.append(f"Last earnings: {r.last_earnings_date}")
                if r.next_earnings_date:
                    earnings_info.append(f"Next earnings: {r.next_earnings_date}")
                if earnings_info:
                    st.caption(" | ".join(earnings_info))
                else:
                    st.caption("Earnings dates not available")
            
            with col_links:
                st.markdown(f"[Yahoo Finance Earnings]({yahoo_earnings_url}) | [SEC Filings]({sec_filings_url})")
            
            st.divider()


st.set_page_config(
    page_title="F-Score Analyzer",
    page_icon="📊",
    layout="wide"
)

st.title("Financial F-Score Analyzer")
st.markdown("""
Analyze stocks using the **Piotroski F-Score** (1-9) and visualize their financial health 
against Price-to-Book ratio.
""")

with st.sidebar:
    st.header("About F-Score")
    st.markdown("""
    The **Piotroski F-Score** is a 9-point scoring system that evaluates:
    
    **Profitability (4 pts)**
    - Positive ROA
    - Positive Cash Flow
    - ROA Growth
    - Earnings Quality
    
    **Leverage (3 pts)**
    - Debt Reduction
    - Liquidity Improvement
    - No Share Dilution
    
    **Efficiency (2 pts)**
    - Margin Improvement
    - Asset Turnover Growth
    
    ---
    
    **Score Interpretation:**
    - **8-9**: Strong financial health
    - **5-7**: Average
    - **0-4**: Potential weakness
    """)

tab1, tab2 = st.tabs(["Manual Analysis", "S&P 500 Market Scanner"])

# =============================================================================
# TAB 1: Manual Analysis
# =============================================================================
with tab1:
    with st.expander("Search for stocks by company name", expanded=False):
        search_query = st.text_input(
            "Search company name",
            placeholder="e.g., Apple, Microsoft, Tesla...",
            key="search_input"
        )
        
        if search_query:
            with st.spinner("Searching..."):
                search_results = search_stocks(search_query, limit=8)
            
            if search_results:
                st.caption("Click a result to copy the ticker:")
                cols = st.columns(4)
                for i, result in enumerate(search_results):
                    with cols[i % 4]:
                        if st.button(f"{result.symbol}", key=f"search_{i}", help=result.name):
                            st.session_state["selected_ticker"] = result.symbol
                        st.caption(f"{result.name[:25]}..." if len(result.name) > 25 else result.name)
            else:
                st.info("No results found. Try a different search term.")

    selected = st.session_state.get("selected_ticker", "")
    if selected:
        st.success(f"Selected: **{selected}** - Add it to your ticker list below!")
        if st.button("Clear selection"):
            del st.session_state["selected_ticker"]
            st.rerun()

    ticker_input = st.text_input(
        "Enter stock tickers or company names (comma-separated)",
        placeholder="AAPL, Microsoft, GOOGL, Tesla, META",
        help="Enter ticker symbols OR company names separated by commas."
    )

    col1, col2 = st.columns([1, 5])
    with col1:
        analyze_button = st.button("Analyze", type="primary")

    if analyze_button and ticker_input:
        raw_inputs = [t.strip() for t in ticker_input.split(",") if t.strip()]
        
        if not raw_inputs:
            st.error("Please enter at least one valid ticker symbol or company name.")
        else:
            with st.spinner("Resolving company names to tickers..."):
                tickers = []
                resolved_map = {}
                for raw in raw_inputs:
                    ticker = resolve_to_ticker(raw)
                    tickers.append(ticker)
                    if raw.upper() != ticker:
                        resolved_map[raw] = ticker
                
                if resolved_map:
                    st.info("Resolved: " + ", ".join([f"'{k}' → {v}" for k, v in resolved_map.items()]))
            
            with st.spinner(f"Fetching data for {len(tickers)} ticker(s)..."):
                financial_data = fetch_multiple_tickers(tickers)
                results = calculate_fscores(financial_data)
            
            valid_results = [r for r in results if r.price_to_book is not None and r.error is None]
            error_results = [r for r in results if r.error or r.price_to_book is None]
            
            if error_results:
                with st.expander(f"⚠️ {len(error_results)} ticker(s) with issues", expanded=False):
                    for r in error_results:
                        if r.error:
                            st.warning(f"**{r.ticker}**: {r.error}")
                        else:
                            st.warning(f"**{r.ticker}**: Unable to calculate Price-to-Book ratio")
            
            if valid_results:
                st.subheader("F-Score vs Price-to-Book")
                
                colors = [get_color(r.total_score) for r in valid_results]
                
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=[r.total_score for r in valid_results],
                    y=[r.price_to_book for r in valid_results],
                    mode='markers+text',
                    marker=dict(size=15, color=colors, line=dict(width=1, color='white')),
                    text=[r.ticker for r in valid_results],
                    textposition="top center",
                    hovertemplate="<b>%{text}</b><br>F-Score: %{x}<br>P/B Ratio: %{y:.2f}<extra></extra>"
                ))
                
                fig.update_layout(
                    xaxis=dict(title="Piotroski F-Score", tickmode='linear', tick0=0, dtick=1, range=[0, 10], gridcolor='lightgray'),
                    yaxis=dict(title="Price-to-Book Ratio", gridcolor='lightgray'),
                    plot_bgcolor='white', height=500, showlegend=False
                )
                fig.add_vrect(x0=0, x1=4.5, fillcolor="red", opacity=0.05, line_width=0)
                fig.add_vrect(x0=4.5, x1=7.5, fillcolor="orange", opacity=0.05, line_width=0)
                fig.add_vrect(x0=7.5, x1=10, fillcolor="green", opacity=0.05, line_width=0)
                
                st.plotly_chart(fig, use_container_width=True)
                st.markdown('<div style="text-align: center; font-size: 0.85em; color: gray;">🔴 Weak (0-4) | 🟠 Average (5-7) | 🟢 Strong (8-9)</div>', unsafe_allow_html=True)
                
                st.subheader("Detailed Breakdown")
                breakdown_data = [{
                    "Ticker": r.ticker, "Total Score": r.total_score,
                    "P/B Ratio": round(r.price_to_book, 2) if r.price_to_book else None,
                    "ROA > 0": "✓" if r.positive_roa else "✗", "CFO > 0": "✓" if r.positive_cfo else "✗",
                    "ROA ↑": "✓" if r.roa_increasing else "✗", "CFO > NI": "✓" if r.cfo_greater_than_ni else "✗",
                    "Debt ↓": "✓" if r.debt_decreasing else "✗", "CR ↑": "✓" if r.current_ratio_increasing else "✗",
                    "No Dilution": "✓" if r.no_dilution else "✗", "GM ↑": "✓" if r.gross_margin_increasing else "✗",
                    "AT ↑": "✓" if r.asset_turnover_increasing else "✗",
                } for r in valid_results]
                
                st.dataframe(pd.DataFrame(breakdown_data), use_container_width=True, hide_index=True)
                
                with st.expander("Column Legend"):
                    st.markdown("""
| Column | Description |
|--------|-------------|
| ROA > 0 | Return on Assets is positive |
| CFO > 0 | Cash Flow from Operations is positive |
| ROA ↑ | ROA increased vs prior year |
| CFO > NI | Cash Flow exceeds Net Income |
| Debt ↓ | Long-term debt ratio decreased |
| CR ↑ | Current Ratio improved |
| No Dilution | No new shares issued |
| GM ↑ | Gross Margin improved |
| AT ↑ | Asset Turnover improved |
                    """)
                
                display_top_picks(valid_results)

                # Peer comparison scatter within sector/industry
                st.markdown("---")
                st.subheader("Peer Comparison (F-Score vs P/B)")
                selected_ticker = st.selectbox(
                    "Choose a ticker to highlight against peers",
                    [r.ticker for r in valid_results],
                )

                # Find financial data for the selected ticker
                try:
                    from data_fetcher import fetch_financial_data
                    selected_fd = next(
                        (fd for fd in fetch_multiple_tickers([selected_ticker]) if fd.ticker == selected_ticker),
                        None,
                    )
                except Exception:
                    selected_fd = None

                sector = getattr(selected_fd, "sector", None) if selected_fd else None
                industry = getattr(selected_fd, "industry", None) if selected_fd else None

                st.caption(
                    f"Selected ticker sector: **{sector or 'Unknown'}**, industry: **{industry or 'Unknown'}**"
                )

                if st.button("Load peer scatter", key="load_peer_scatter"):
                    from stock_universe import get_stock_universe

                    universe = get_stock_universe("all")
                    peers: list[FinancialData] = []
                    max_peers = 200

                    # If we know sector/industry, restrict to those; otherwise use all universe as peers.
                    with st.spinner(
                        f"Fetching peers across {len(universe)} large-cap US stocks..."
                    ):
                        for t in universe:
                            if t == selected_ticker:
                                continue
                            fd = fetch_financial_data(t)
                            if fd.error:
                                continue
                            if sector or industry:
                                if sector and fd.sector == sector:
                                    peers.append(fd)
                                elif not sector and industry and fd.industry == industry:
                                    peers.append(fd)
                            else:
                                peers.append(fd)
                            if len(peers) >= max_peers:
                                break

                    if not peers:
                        st.info("No suitable peers were found in the selected universe.")
                    else:
                        peer_results: list[FScoreResult] = []
                        for fd in peers:
                            res = calculate_fscore(fd)
                            if res.price_to_book is not None and res.error is None:
                                peer_results.append(res)

                        if not peer_results:
                            st.info("Unable to compute F-Score and P/B for peers.")
                        else:
                            fig_peers = go.Figure()

                            # Peers
                            fig_peers.add_trace(
                                go.Scatter(
                                    x=[r.total_score for r in peer_results],
                                    y=[r.price_to_book for r in peer_results],
                                    mode="markers",
                                    marker=dict(
                                        size=8,
                                        color=[get_color(r.total_score) for r in peer_results],
                                        opacity=0.7,
                                        line=dict(width=0.5, color="white"),
                                    ),
                                    text=[r.ticker for r in peer_results],
                                    name="Peers",
                                    hovertemplate="<b>%{text}</b><br>F-Score: %{x}<br>P/B: %{y:.2f}<extra></extra>",
                                )
                            )

                            # Selected ticker highlight
                            selected_result = next(
                                (r for r in valid_results if r.ticker == selected_ticker),
                                None,
                            )
                            if not selected_result and selected_fd:
                                selected_result = calculate_fscore(selected_fd)

                            if selected_result and selected_result.price_to_book is not None:
                                fig_peers.add_trace(
                                    go.Scatter(
                                        x=[selected_result.total_score],
                                        y=[selected_result.price_to_book],
                                        mode="markers+text",
                                        marker=dict(
                                            size=16,
                                            color="blue",
                                            symbol="star",
                                            line=dict(width=2, color="black"),
                                        ),
                                        text=[selected_ticker],
                                        textposition="top center",
                                        textfont=dict(size=14),
                                        name=f"{selected_ticker} (selected)",
                                        hovertemplate="<b>%{text}</b><br>F-Score: %{x}<br>P/B: %{y:.2f}<extra></extra>",
                                    )
                                )

                            fig_peers.update_layout(
                                title=f"{selected_ticker} vs peers (F-Score vs P/B)",
                                xaxis=dict(
                                    title="Piotroski F-Score",
                                    tickmode="linear",
                                    tick0=0,
                                    dtick=1,
                                    range=[0, 10],
                                    gridcolor="lightgray",
                                ),
                                yaxis=dict(
                                    title="Price-to-Book Ratio",
                                    gridcolor="lightgray",
                                ),
                                plot_bgcolor="white",
                                height=550,
                                showlegend=True,
                            )
                            fig_peers.add_vrect(
                                x0=0, x1=4.5, fillcolor="red", opacity=0.05, line_width=0
                            )
                            fig_peers.add_vrect(
                                x0=4.5, x1=7.5, fillcolor="orange", opacity=0.05, line_width=0
                            )
                            fig_peers.add_vrect(
                                x0=7.5, x1=10, fillcolor="green", opacity=0.05, line_width=0
                            )
                            st.plotly_chart(fig_peers, use_container_width=True)
            else:
                st.error("No valid data could be retrieved for the provided tickers.")

    elif analyze_button:
        st.warning("Please enter at least one ticker symbol.")
    else:
        st.info("👆 Enter ticker symbols above and click **Analyze** to get started.")
        st.markdown("### Example Tickers to Try")
        st.code("AAPL, MSFT, GOOGL, BRK-B, JPM, JNJ, PG, XOM")


# =============================================================================
# TAB 2: S&P 500 Market Scanner
# =============================================================================
with tab2:
    st.subheader("S&P 500 Value Stock Scanner")
    st.markdown("""
    Scan all ~500 stocks in the S&P 500 index to find the best value opportunities 
    based on high F-Score and low Price-to-Book ratio.
    """)
    
    cached_results, cache_timestamp = load_cache()
    
    if cached_results:
        cache_time = datetime.fromisoformat(cache_timestamp)
        st.success(f"Using cached results from {cache_time.strftime('%Y-%m-%d %H:%M')} ({len(cached_results)} stocks analyzed)")
    
    col1, col2, col3 = st.columns([2, 2, 2])
    
    with col1:
        scan_button = st.button("🔍 Start Full Scan", type="primary", help="Scan all S&P 500 stocks (~10-15 minutes)")
    
    with col2:
        if cached_results:
            use_cache = st.button("📊 View Cached Results", help="View results from the last scan")
        else:
            use_cache = False
    
    with col3:
        if cached_results:
            clear_cache = st.button("🗑️ Clear Cache", help="Delete cached results and force a fresh scan")
            if clear_cache:
                if os.path.exists(CACHE_FILE):
                    os.remove(CACHE_FILE)
                st.rerun()
    
    if scan_button:
        tickers = get_stock_universe("sp500")
        total = len(tickers)
        
        st.info(f"Scanning {total} S&P 500 stocks. This will take approximately 10-15 minutes...")
        
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        all_results = []
        errors = 0
        
        for i, ticker in enumerate(tickers):
            try:
                status_text.text(f"Analyzing {ticker}... ({i+1}/{total})")
                
                financial_data = fetch_financial_data(ticker)
                result = calculate_fscore(financial_data)
                
                if result.price_to_book is not None and result.error is None:
                    all_results.append({
                        'ticker': result.ticker,
                        'total_score': result.total_score,
                        'price_to_book': result.price_to_book,
                        'company_name': result.company_name,
                        'last_earnings_date': result.last_earnings_date,
                        'next_earnings_date': result.next_earnings_date,
                        'positive_roa': result.positive_roa,
                        'positive_cfo': result.positive_cfo,
                        'roa_increasing': result.roa_increasing,
                        'cfo_greater_than_ni': result.cfo_greater_than_ni,
                        'debt_decreasing': result.debt_decreasing,
                        'current_ratio_increasing': result.current_ratio_increasing,
                        'no_dilution': result.no_dilution,
                        'gross_margin_increasing': result.gross_margin_increasing,
                        'asset_turnover_increasing': result.asset_turnover_increasing,
                    })
                else:
                    errors += 1
            except Exception:
                errors += 1
            
            progress_bar.progress((i + 1) / total)
            time.sleep(0.1)
        
        progress_bar.empty()
        status_text.empty()
        
        save_cache(all_results)
        
        st.success(f"Scan complete! Analyzed {len(all_results)} stocks successfully ({errors} errors).")
        cached_results = all_results
    
    if use_cache or (scan_button and cached_results):
        results_to_display = cached_results
        
        if results_to_display:
            st.subheader("S&P 500 F-Score vs Price-to-Book")
            
            fig = go.Figure()
            
            colors = [get_color(r['total_score']) for r in results_to_display]
            
            fig.add_trace(go.Scatter(
                x=[r['total_score'] for r in results_to_display],
                y=[r['price_to_book'] for r in results_to_display],
                mode='markers',
                marker=dict(size=8, color=colors, opacity=0.7, line=dict(width=0.5, color='white')),
                text=[r['ticker'] for r in results_to_display],
                hovertemplate="<b>%{text}</b><br>F-Score: %{x}<br>P/B: %{y:.2f}<extra></extra>"
            ))
            
            fig.update_layout(
                xaxis=dict(title="Piotroski F-Score", tickmode='linear', tick0=0, dtick=1, range=[0, 10], gridcolor='lightgray'),
                yaxis=dict(title="Price-to-Book Ratio", gridcolor='lightgray', type='log'),
                plot_bgcolor='white', height=600, showlegend=False
            )
            fig.add_vrect(x0=0, x1=4.5, fillcolor="red", opacity=0.05, line_width=0)
            fig.add_vrect(x0=4.5, x1=7.5, fillcolor="orange", opacity=0.05, line_width=0)
            fig.add_vrect(x0=7.5, x1=10, fillcolor="green", opacity=0.05, line_width=0)
            
            st.plotly_chart(fig, use_container_width=True)
            
            st.markdown("---")
            
            display_top_picks(results_to_display, "Top 10 S&P 500 Value Picks")
            
            st.subheader("All Results")
            
            min_fscore = st.slider("Minimum F-Score", 0, 9, 5)
            max_pb = st.slider("Maximum Price-to-Book", 0.1, 20.0, 5.0)
            
            filtered = [r for r in results_to_display if r['total_score'] >= min_fscore and r['price_to_book'] <= max_pb]
            filtered = sorted(filtered, key=calculate_value_score, reverse=True)
            
            st.caption(f"Showing {len(filtered)} of {len(results_to_display)} stocks")
            
            df = pd.DataFrame([{
                'Ticker': r['ticker'],
                'Company': r.get('company_name', r['ticker']),
                'F-Score': r['total_score'],
                'P/B Ratio': round(r['price_to_book'], 2),
            } for r in filtered])
            
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.warning("No cached results available. Click 'Start Full Scan' to analyze the S&P 500.")
    
    elif not scan_button and not cached_results:
        st.info("👆 Click **Start Full Scan** to analyze all S&P 500 stocks and find the best value opportunities.")
        st.markdown("""
        **What this scanner does:**
        - Fetches financial data for all ~500 S&P 500 companies
        - Calculates F-Score and Price-to-Book for each stock
        - Ranks them to find the best value opportunities (high F-Score + low P/B)
        - Caches results for 24 hours to avoid repeated scanning
        
        **Expected time:** 10-15 minutes for a full scan
        """)
