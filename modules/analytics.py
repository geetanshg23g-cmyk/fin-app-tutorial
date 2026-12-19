
import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data import get_multiple_stock_data


def render():

    st.title("Banking Sector - Financial Analytics")

    st.write(
        "Comparative analysis of City Union Bank, HDFC Bank, "
        "Federal Bank and Axis Bank."
    )

    # ============================================================
    # ASSET SELECTION - BANKING SECTOR
    # ============================================================

    stock_options = {
        "City Union Bank": "CUB.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "Federal Bank": "FEDERALBNK.NS",
        "Axis Bank": "AXISBANK.NS"
    }

    selected_assets = st.multiselect(
        "Select Banks",
        options=list(stock_options.keys()),
        default=list(stock_options.keys())
    )

    period = st.selectbox(
        "Analysis Period",
        ["6mo", "1y", "2y", "5y"],
        index=2
    )

    # ============================================================
    # VALIDATION AND DATA COLLECTION
    # ============================================================

    if not selected_assets:
        st.info("Select at least one bank.")
        return

    tickers = [
        stock_options[asset] for asset in selected_assets
    ]

    try:

        prices = get_multiple_stock_data(tickers, period).copy()

        if prices.empty:
            st.warning("No market data available.")
            return

        missing = [
            ticker for ticker in tickers
            if ticker not in prices.columns
        ]

        if missing:
            st.warning(
                f"Data unavailable for: {', '.join(missing)}"
            )
            return

        prices = prices[tickers].dropna()

        if len(prices) < 3:
            st.warning("Insufficient historical data.")
            return

        # Replace ticker symbols with bank names.

        ticker_to_bank = {
            ticker: bank
            for bank, ticker in stock_options.items()
        }

        prices = prices.rename(columns=ticker_to_bank)

        returns = prices.pct_change().dropna()

        # ========================================================
        # HISTORICAL STOCK PRICES
        # ========================================================

        st.subheader("Historical Stock Prices")

        st.dataframe(
            prices.tail(10).round(2),
            use_container_width=True
        )

        fig_prices = px.line(
            prices,
            title="Historical Banking Stock Prices"
        )

        fig_prices.update_layout(
            xaxis_title="Date",
            yaxis_title="Stock Price (INR)",
            legend_title="Bank",
            template="plotly_dark",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig_prices,
            use_container_width=True
        )

        # ========================================================
        # DESCRIPTIVE STATISTICS
        # ========================================================

        st.subheader("Descriptive Statistics - Stock Prices")

        st.dataframe(
            prices.describe().round(2),
            use_container_width=True
        )

        st.subheader("Descriptive Statistics - Daily Returns (%)")

        st.dataframe(
            (returns * 100).describe().round(4),
            use_container_width=True
        )

        # ========================================================
        # RISK AND RETURN ANALYSIS
        # ========================================================

        st.subheader("Comparative Risk and Return Analysis")

        annual_return = returns.mean() * 252 * 100

        annual_volatility = (
            returns.std() * (252 ** 0.5) * 100
        )

        cumulative_return = (
            (1 + returns).prod() - 1
        ) * 100

        risk_return = pd.DataFrame({
            "Mean Daily Return (%)": returns.mean() * 100,
            "Annualized Mean Return (%)": annual_return,
            "Annualized Volatility (%)": annual_volatility,
            "Cumulative Return (%)": cumulative_return,
            "Best Daily Return (%)": returns.max() * 100,
            "Worst Daily Return (%)": returns.min() * 100
        })

        st.dataframe(
            risk_return.round(2),
            use_container_width=True
        )

        st.caption(
            "Annualized mean return and volatility are calculated "
            "using 252 trading days per year."
        )

        # ========================================================
        # DAILY RETURNS
        # ========================================================

        st.subheader("Daily Returns")

        fig_returns = px.line(
            returns * 100,
            title="Daily Percentage Returns of Banking Stocks"
        )

        fig_returns.update_layout(
            xaxis_title="Date",
            yaxis_title="Daily Return (%)",
            legend_title="Bank",
            template="plotly_dark",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig_returns,
            use_container_width=True
        )

        # ========================================================
        # CUMULATIVE PERFORMANCE
        # ========================================================

        st.subheader("Cumulative Stock Performance")

        normalized_prices = (
            prices / prices.iloc[0]
        ) * 100

        fig_cumulative = px.line(
            normalized_prices,
            title="Growth of ₹100 Invested in Each Bank"
        )

        fig_cumulative.update_layout(
            xaxis_title="Date",
            yaxis_title="Investment Value (INR)",
            legend_title="Bank",
            template="plotly_dark",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig_cumulative,
            use_container_width=True
        )

        # ========================================================
        # RISK-RETURN COMPARISON
        # ========================================================

        st.subheader("Risk-Return Comparison")

        fig_risk = px.scatter(
            risk_return,
            x="Annualized Volatility (%)",
            y="Annualized Mean Return (%)",
            text=risk_return.index,
            color=risk_return.index,
            title="Annualized Risk vs Return of Banking Stocks"
        )

        fig_risk.update_traces(
            marker=dict(size=14),
            textposition="top center"
        )

        fig_risk.update_layout(
            template="plotly_dark",
            legend_title="Bank",
            height=500
        )

        st.plotly_chart(
            fig_risk,
            use_container_width=True
        )

        # ========================================================
        # CORRELATION MATRIX
        # ========================================================

        st.subheader("Correlation Matrix")

        if len(selected_assets) >= 2:

            correlation = returns.corr()

            fig_corr = px.imshow(
                correlation,
                text_auto=".2f",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1,
                title="Banking Stock Return Correlations"
            )

            fig_corr.update_layout(
                template="plotly_dark",
                height=500
            )

            st.plotly_chart(
                fig_corr,
                use_container_width=True
            )

        else:

            st.info(
                "Select at least two banks to analyse correlations."
            )

        # ========================================================
        # CITY UNION BANK - PEER COMPARISON
        # ========================================================

        if "City Union Bank" in returns.columns:

            st.subheader("City Union Bank - Peer Comparison")

            cub_return = annual_return["City Union Bank"]
            cub_volatility = annual_volatility["City Union Bank"]

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "CUB Annualized Mean Return",
                    f"{cub_return:.2f}%"
                )

            with col2:
                st.metric(
                    "CUB Annualized Volatility",
                    f"{cub_volatility:.2f}%"
                )

            with col3:
                st.metric(
                    "CUB Cumulative Return",
                    f"{cumulative_return['City Union Bank']:.2f}%"
                )

            if len(selected_assets) >= 2:

                peer_returns = annual_return.drop(
                    "City Union Bank"
                )

                peer_average = peer_returns.mean()

                difference = cub_return - peer_average

                if difference > 0:

                    st.success(
                        f"City Union Bank outperformed the average "
                        f"annualized mean return of the selected "
                        f"peer banks by {difference:.2f} "
                        f"percentage points."
                    )

                elif difference < 0:

                    st.warning(
                        f"City Union Bank underperformed the average "
                        f"annualized mean return of the selected "
                        f"peer banks by {abs(difference):.2f} "
                        f"percentage points."
                    )

                else:

                    st.info(
                        "City Union Bank generated the same annualized "
                        "mean return as the selected peer average."
                    )

        st.divider()

        st.caption(
            "Source: Yahoo Finance | NSE Listed Banking Stocks. "
            "Historical performance does not guarantee future returns. "
            "Analysis prepared for academic purposes."
        )

    except Exception as e:

        st.error(f"Unable to run analytics: {e}")
