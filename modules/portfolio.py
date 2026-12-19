
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from utils.data import get_multiple_stock_data


def render():

    st.title("Banking Sector - Portfolio Analysis")

    st.write(
        "Analyse portfolio allocation, investment performance, "
        "risk and diversification across City Union Bank "
        "and its selected peer banks."
    )

    # ============================================================
    # BANKING SECTOR PORTFOLIO SELECTION
    # ============================================================

    stock_options = {
        "City Union Bank": "CUB.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "Federal Bank": "FEDERALBNK.NS",
        "Axis Bank": "AXISBANK.NS"
    }

    selected_assets = st.multiselect(
        "Select Portfolio Banks",
        options=list(stock_options.keys()),
        default=list(stock_options.keys())
    )

    period = st.selectbox(
        "Portfolio Period",
        ["6mo", "1y", "2y", "5y"],
        index=2
    )

    initial_investment = st.number_input(
        "Initial Investment (INR)",
        min_value=1000,
        max_value=100000000,
        value=100000,
        step=10000
    )

    risk_free_rate = st.number_input(
        "Annual Risk-Free Rate (%)",
        min_value=0.0,
        max_value=20.0,
        value=6.5,
        step=0.25
    ) / 100

    # ============================================================
    # DATA VALIDATION AND COLLECTION
    # ============================================================

    if not selected_assets:

        st.info("Select at least one bank.")
        return

    tickers = [
        stock_options[asset]
        for asset in selected_assets
    ]

    try:

        prices = get_multiple_stock_data(
            tickers, period
        ).copy()

        if prices.empty or len(prices.columns) == 0:

            st.warning("Unable to retrieve portfolio data.")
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

        prices = prices.rename(
            columns=ticker_to_bank
        )

        # Calculate daily returns before portfolio returns.

        returns = prices.pct_change().dropna()

        # ========================================================
        # PORTFOLIO WEIGHT ALLOCATION
        # ========================================================

        st.subheader("Portfolio Weight Allocation")

        allocation_options = [
            "Equal Weight",
            "Custom Weight"
        ]

        if (
            "City Union Bank" in prices.columns
            and len(prices.columns) > 1
        ):

            allocation_options.insert(
                1, "City Union Bank Focused"
            )

        allocation_method = st.selectbox(
            "Portfolio Allocation Method",
            allocation_options
        )

        n = len(prices.columns)

        if allocation_method == "City Union Bank Focused":

            cub_weight = st.slider(
                "City Union Bank Allocation (%)",
                min_value=10,
                max_value=90,
                value=40,
                step=5
            ) / 100

            weights = [
                cub_weight
                if bank == "City Union Bank"
                else (1 - cub_weight) / (n - 1)
                for bank in prices.columns
            ]

        elif allocation_method == "Custom Weight":

            custom_weights = []

            for bank in prices.columns:

                weight = st.number_input(
                    f"{bank} Weight (%)",
                    min_value=0.0,
                    max_value=100.0,
                    value=round(100 / n, 2),
                    step=1.0,
                    key=f"portfolio_weight_{bank}"
                )

                custom_weights.append(weight)

            total_weight = sum(custom_weights)

            st.write(
                f"Total Entered Weight: {total_weight:.2f}%"
            )

            if not np.isclose(
                total_weight, 100, atol=0.02, rtol=0
            ):

                st.warning(
                    "Portfolio weights must add up to 100%."
                )
                return

            weights = [
                weight / total_weight
                for weight in custom_weights
            ]

        else:

            weights = [1 / n] * n

        weights = pd.Series(
            weights,
            index=prices.columns
        )

        # ========================================================
        # PORTFOLIO ALLOCATION TABLE
        # ========================================================

        allocation = pd.DataFrame({
            "Bank": prices.columns,
            "Weight (%)": weights.values * 100,
            "Investment (INR)":
                weights.values * initial_investment
        })

        st.dataframe(
            allocation.round(2),
            use_container_width=True,
            hide_index=True
        )

        fig_allocation = px.pie(
            allocation,
            names="Bank",
            values="Weight (%)",
            title="Banking Portfolio Allocation",
            hole=0.4
        )

        fig_allocation.update_traces(
            textposition="inside",
            textinfo="percent+label"
        )

        fig_allocation.update_layout(
            template="plotly_dark"
        )

        st.plotly_chart(
            fig_allocation,
            use_container_width=True
        )

        # ========================================================
        # PORTFOLIO RETURN CALCULATION
        # ========================================================

        portfolio_returns = returns.dot(weights)

        cumulative_returns = (
            1 + portfolio_returns
        ).cumprod()

        portfolio_growth = pd.concat([
            pd.Series(
                [1.0],
                index=[prices.index[0]]
            ),
            cumulative_returns
        ])

        portfolio_value = (
            portfolio_growth * initial_investment
        )

        final_value = portfolio_value.iloc[-1]

        cumulative_return = (
            portfolio_growth.iloc[-1] - 1
        )

        investment_profit = (
            final_value - initial_investment
        )

        # ========================================================
        # ANNUALIZED RISK AND RETURN
        # ========================================================

        annual_return = (
            portfolio_returns.mean() * 252
        )

        annual_volatility = (
            portfolio_returns.std() * np.sqrt(252)
        )

        if annual_volatility > 0:

            sharpe_ratio = (
                annual_return - risk_free_rate
            ) / annual_volatility

        else:

            sharpe_ratio = np.nan

        elapsed_years = (
            prices.index[-1] - prices.index[0]
        ).total_seconds() / (365.25 * 24 * 60 * 60)

        if elapsed_years > 0:

            cagr = (
                portfolio_growth.iloc[-1]
                ** (1 / elapsed_years)
            ) - 1

        else:

            cagr = np.nan

        # ========================================================
        # MAXIMUM DRAWDOWN
        # ========================================================

        running_peak = portfolio_growth.cummax()

        drawdown = (
            portfolio_growth / running_peak
        ) - 1

        max_drawdown = drawdown.min()

        # ========================================================
        # PORTFOLIO PERFORMANCE METRICS
        # ========================================================

        st.subheader("Portfolio Performance Summary")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Initial Investment",
                f"₹{initial_investment:,.2f}"
            )

        with col2:

            st.metric(
                "Final Portfolio Value",
                f"₹{final_value:,.2f}"
            )

        with col3:

            st.metric(
                "Total Profit / Loss",
                f"₹{investment_profit:,.2f}",
                delta=f"{cumulative_return * 100:.2f}%"
            )

        st.subheader("Portfolio Risk and Return")

        col4, col5, col6 = st.columns(3)

        with col4:

            st.metric(
                "Cumulative Return",
                f"{cumulative_return * 100:.2f}%"
            )

        with col5:

            st.metric(
                "Annualized Mean Return",
                f"{annual_return * 100:.2f}%"
            )

        with col6:

            st.metric(
                "CAGR",
                f"{cagr * 100:.2f}%"
            )

        col7, col8, col9 = st.columns(3)

        with col7:

            st.metric(
                "Annualized Volatility",
                f"{annual_volatility * 100:.2f}%"
            )

        with col8:

            st.metric(
                "Sharpe Ratio",
                f"{sharpe_ratio:.3f}"
            )

        with col9:

            st.metric(
                "Maximum Drawdown",
                f"{max_drawdown * 100:.2f}%"
            )

        # ========================================================
        # PORTFOLIO PERFORMANCE CHART
        # ========================================================

        st.subheader("Portfolio Growth")

        fig = go.Figure()

        fig.add_trace(
            go.Scatter(
                x=portfolio_value.index,
                y=portfolio_value,
                name="Banking Portfolio",
                line=dict(
                    color="royalblue",
                    width=3
                )
            )
        )

        # Compare with standalone City Union Bank investment.

        if "City Union Bank" in prices.columns:

            cub_growth = (
                prices["City Union Bank"]
                / prices["City Union Bank"].iloc[0]
            ) * initial_investment

            fig.add_trace(
                go.Scatter(
                    x=cub_growth.index,
                    y=cub_growth,
                    name="City Union Bank Only",
                    line=dict(
                        color="orange",
                        width=2
                    )
                )
            )

        fig.update_layout(
            title="Portfolio vs City Union Bank Performance",
            xaxis_title="Date",
            yaxis_title="Investment Value (INR)",
            template="plotly_dark",
            hovermode="x unified",
            height=550
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ========================================================
        # INDIVIDUAL BANK PERFORMANCE
        # ========================================================

        st.subheader("Individual Bank Performance")

        asset_returns = (
            prices.iloc[-1] / prices.iloc[0] - 1
        ) * 100

        asset_annual_returns = (
            returns.mean() * 252 * 100
        )

        asset_volatility = (
            returns.std() * np.sqrt(252) * 100
        )

        asset_sharpe = (
            asset_annual_returns
            - risk_free_rate * 100
        ) / asset_volatility.replace(0, np.nan)

        asset_performance = pd.DataFrame({
            "Portfolio Weight (%)":
                weights * 100,
            "Cumulative Return (%)":
                asset_returns,
            "Annualized Mean Return (%)":
                asset_annual_returns,
            "Annualized Volatility (%)":
                asset_volatility,
            "Sharpe Ratio":
                asset_sharpe
        })

        st.dataframe(
            asset_performance.round(3),
            use_container_width=True
        )

        fig_assets = px.bar(
            asset_returns.rename(
                "Cumulative Return (%)"
            ).reset_index(),
            x="index",
            y="Cumulative Return (%)",
            color="index",
            title="Individual Banking Stock Returns",
            labels={"index": "Bank"},
            text_auto=".2f"
        )

        fig_assets.update_layout(
            template="plotly_dark",
            showlegend=False
        )

        st.plotly_chart(
            fig_assets,
            use_container_width=True
        )

        # ========================================================
        # PORTFOLIO DIVERSIFICATION ANALYSIS
        # ========================================================

        st.subheader("Portfolio Diversification Analysis")

        covariance_matrix = returns.cov() * 252

        portfolio_variance = float(
            weights.dot(
                covariance_matrix.dot(weights)
            )
        )

        weighted_asset_volatility = (
            weights * returns.std() * np.sqrt(252)
        ).sum()

        diversification_benefit = (
            weighted_asset_volatility
            - annual_volatility
        )

        if annual_volatility > 0:

            diversification_ratio = (
                weighted_asset_volatility
                / annual_volatility
            )

        else:

            diversification_ratio = np.nan

        col10, col11, col12 = st.columns(3)

        with col10:

            st.metric(
                "Weighted Average Stock Volatility",
                f"{weighted_asset_volatility * 100:.2f}%"
            )

        with col11:

            st.metric(
                "Portfolio Volatility",
                f"{annual_volatility * 100:.2f}%"
            )

        with col12:

            st.metric(
                "Diversification Benefit",
                f"{diversification_benefit * 100:.2f} pp"
            )

        st.metric(
            "Diversification Ratio",
            f"{diversification_ratio:.3f}"
        )

        st.caption(
            "Portfolio volatility accounts for the covariance "
            "between banking stocks. Diversification benefit "
            "is measured as the difference between weighted "
            "average individual volatility and portfolio volatility."
        )

        # ========================================================
        # CORRELATION MATRIX
        # ========================================================

        if n >= 2:

            st.subheader("Portfolio Correlation Matrix")

            correlation = returns.corr()

            fig_corr = px.imshow(
                correlation,
                text_auto=".2f",
                color_continuous_scale="RdBu",
                zmin=-1,
                zmax=1,
                title="Correlation Between Banking Stock Returns"
            )

            fig_corr.update_layout(
                template="plotly_dark",
                height=500
            )

            st.plotly_chart(
                fig_corr,
                use_container_width=True
            )

        # ========================================================
        # PORTFOLIO DRAWDOWN ANALYSIS
        # ========================================================

        st.subheader("Portfolio Drawdown Analysis")

        fig_drawdown = go.Figure()

        fig_drawdown.add_trace(
            go.Scatter(
                x=drawdown.index,
                y=drawdown * 100,
                name="Portfolio Drawdown",
                fill="tozeroy",
                line=dict(color="red")
            )
        )

        fig_drawdown.update_layout(
            title="Decline from Historical Portfolio Peak",
            xaxis_title="Date",
            yaxis_title="Drawdown (%)",
            template="plotly_dark",
            hovermode="x unified",
            height=400
        )

        st.plotly_chart(
            fig_drawdown,
            use_container_width=True
        )

        # ========================================================
        # CITY UNION BANK COMPARISON
        # ========================================================

        if "City Union Bank" in prices.columns:

            st.subheader(
                "Portfolio vs City Union Bank - Comparison"
            )

            cub_annual_return = (
                returns["City Union Bank"].mean() * 252
            )

            cub_volatility = (
                returns["City Union Bank"].std()
                * np.sqrt(252)
            )

            cub_cumulative_return = (
                prices["City Union Bank"].iloc[-1]
                / prices["City Union Bank"].iloc[0]
            ) - 1

            cub_sharpe = asset_sharpe["City Union Bank"]

            comparison = pd.DataFrame({
                "Metric": [
                    "Cumulative Return (%)",
                    "Annualized Mean Return (%)",
                    "Annualized Volatility (%)",
                    "Sharpe Ratio"
                ],
                "Banking Portfolio": [
                    cumulative_return * 100,
                    annual_return * 100,
                    annual_volatility * 100,
                    sharpe_ratio
                ],
                "City Union Bank": [
                    cub_cumulative_return * 100,
                    cub_annual_return * 100,
                    cub_volatility * 100,
                    cub_sharpe
                ]
            })

            st.dataframe(
                comparison.round(3),
                use_container_width=True,
                hide_index=True
            )

            risk_difference = (
                cub_volatility - annual_volatility
            ) * 100

            return_difference = (
                annual_return - cub_annual_return
            ) * 100

            if risk_difference > 0:

                st.success(
                    f"The banking portfolio recorded "
                    f"{risk_difference:.2f} percentage points "
                    "lower annualized volatility than a "
                    "standalone City Union Bank investment."
                )

            elif risk_difference < 0:

                st.warning(
                    f"The banking portfolio recorded "
                    f"{abs(risk_difference):.2f} percentage "
                    "points higher annualized volatility "
                    "than City Union Bank."
                )

            else:

                st.info(
                    "The portfolio and City Union Bank "
                    "recorded equal annualized volatility."
                )

            st.write(
                f"Difference in annualized mean return "
                f"(Portfolio minus CUB): "
                f"{return_difference:.2f} percentage points."
            )

        # ========================================================
        # DOWNLOAD PORTFOLIO DATA
        # ========================================================

        st.subheader("Download Portfolio Analysis")

        export_data = returns.copy() * 100

        export_data["Portfolio Return (%)"] = (
            portfolio_returns * 100
        )

        export_data["Portfolio Value (INR)"] = (
            portfolio_value.reindex(returns.index)
        )

        export_data["Drawdown (%)"] = (
            drawdown.reindex(returns.index) * 100
        )

        st.download_button(
            label="Download Portfolio Analysis CSV",
            data=export_data.to_csv().encode("utf-8"),
            file_name="Banking_Portfolio_Analysis.csv",
            mime="text/csv"
        )

        st.divider()

        st.caption(
            "Source: Yahoo Finance | NSE Listed Banking Stocks. "
            "Portfolio calculations assume daily rebalancing "
            "to the selected weights and 252 trading days "
            "per year. Transaction costs, taxes and slippage "
            "are excluded. Risk-free rate is a user-defined "
            "assumption. Analysis prepared for academic purposes."
        )

    except Exception as e:

        st.error(f"Unable to analyse portfolio: {e}")
