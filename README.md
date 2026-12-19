
# Financial Analytics - 11

### Banking Sector Analysis | HRSSGY | Group 11

## About the Project

Financial Analytics - 11 is an interactive financial analytics
application developed using Python and Streamlit.

The project focuses on analysing the historical performance,
risk, volatility and investment characteristics of City Union
Bank and its selected peer banks.

The application integrates financial modelling, statistical
analysis, portfolio management and algorithmic trading into
a single interactive platform.

## Selected Banks

| Bank | NSE Ticker | Classification |
| --- | --- | --- |
| City Union Bank | CUB.NS | Primary Bank |
| HDFC Bank | HDFCBANK.NS | Peer Bank |
| Federal Bank | FEDERALBNK.NS | Peer Bank |
| Axis Bank | AXISBANK.NS | Peer Bank |

## Application Modules

### 1. Portfolio Analysis

- Equal-weight portfolio allocation
- City Union Bank-focused allocation
- Custom portfolio weights
- Annualized risk and return
- Cumulative return and CAGR
- Sharpe ratio and maximum drawdown
- Portfolio diversification analysis
- Portfolio comparison with City Union Bank

### 2. GARCH Volatility Modelling

- GARCH(1,1) model estimation
- Conditional volatility analysis
- Normal, Student's t and skewed t distributions
- Volatility persistence
- Long-run volatility
- Volatility shock half-life
- Future volatility forecasting
- AIC and BIC analysis

### 3. Algorithmic Trading

- Simple Moving Average crossover strategy
- Customizable short and long SMA periods
- Historical buy and sell signals
- Strategy backtesting
- Buy-and-hold comparison
- Excess return analysis

### 4. Moving Average Analysis

- Multiple and customizable SMA periods
- Daily, weekly and monthly data intervals
- Historical stock price trends
- Price deviation from moving averages
- Golden Cross and Death Cross analysis
- Historical crossover identification

### 5. Financial Analytics

- Historical stock price analysis
- Descriptive statistics
- Daily and cumulative returns
- Annualized returns and volatility
- Risk-return comparison
- Correlation matrix
- City Union Bank peer comparison

## Technology Stack

- Python
- Streamlit
- Pandas
- NumPy
- Plotly
- yfinance
- ARCH
- GitHub

## Data Source

Historical market data is retrieved from Yahoo Finance
through the yfinance Python library.

The analysis focuses on selected NSE-listed banking stocks.
Data availability depends on the Yahoo Finance service.

## Getting Started

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd fin-app-tutorial
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
streamlit run app.py
```

## Project Structure

```text
fin-app-tutorial/
|
|-- app.py
|-- requirements.txt
|-- README.md
|-- LICENSE
|
|-- modules/
|   |-- __init__.py
|   |-- portfolio.py
|   |-- garch.py
|   |-- algorithmic_trading.py
|   |-- moving_averages.py
|   |-- analytics.py
|
|-- utils/
    |-- data.py
```

## Project Objectives

- Analyse the historical performance of City Union Bank.
- Compare City Union Bank with its selected peer banks.
- Evaluate the relationship between financial risk and return.
- Understand portfolio diversification.
- Estimate and forecast stock market volatility.
- Evaluate systematic trading strategies.
- Apply financial analytics concepts using Python.

## Methodology and Assumptions

- Annualization assumes 252 trading days per year.
- Portfolio calculations assume daily rebalancing.
- The risk-free rate is a user-defined assumption.
- Transaction costs, taxes and slippage are excluded.
- Financial forecasts are based on historical market data
  and statistical model assumptions.

## Development Team

**Application Name:** Financial Analytics - 11

**Group Number:** 11

**Team Initials:** HRSSGY

Developed as part of an academic Financial Analytics project.

## Acknowledgements

This application is adapted from the original open-source
FINA Template.

The original framework has been customized and extended
by Group 11 to incorporate banking sector analysis,
additional financial models, risk calculations and
interactive visualizations.

## Disclaimer

This project is intended for educational and academic
research purposes only.

It does not constitute investment advice. Historical
performance does not guarantee future returns.

---

**Financial Analytics - 11 | HRSSGY | Group 11**
