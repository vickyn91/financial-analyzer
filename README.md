# Financial F-Score Analyzer

A Streamlit web app that analyzes stocks using the Piotroski F-Score and visualizes them on a Price-to-Book scatter chart.

## Features

- Enter multiple stock tickers for analysis
- Calculates Piotroski F-Score (1-9) based on 9 financial health criteria
- Interactive scatter plot: F-Score vs Price-to-Book ratio
- Detailed breakdown table of all metrics

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
streamlit run app.py
```

Then open your browser to http://localhost:8501

## Piotroski F-Score Criteria

The F-Score evaluates companies on 9 binary criteria (0 or 1 each):

**Profitability (4 points)**
- Positive Return on Assets (ROA)
- Positive Operating Cash Flow
- ROA increased vs prior year
- Cash Flow from Operations > Net Income (earnings quality)

**Leverage & Liquidity (3 points)**
- Long-term debt ratio decreased
- Current ratio increased
- No new shares issued (no dilution)

**Operating Efficiency (2 points)**
- Gross margin increased
- Asset turnover increased

Scores of 8-9 indicate strong financial health, while 0-2 suggest weakness.
