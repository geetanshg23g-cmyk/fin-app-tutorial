import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from utils.data import get_multiple_stock_data


def render():

    st.title("HRSSGY Equity Portfolio")

    st.write(
        "Cross-sector equity portfolio analysis based on "
        "the initials of HRSSGY Group 11."
    )

    # ========================================================
    # STOCK SELECTION
    # ========================================================

    stock_options = {

        "HCL Technologies": "HCLTECH.NS",

        "Reliance Industries": "RELIANCE.NS",

        "Sun Pharma": "SUNPHARMA.NS",

        "Shree Cement": "SHREECEM.NS",

        "Godrej Consumer Products": "GODREJCP.NS",

        "YES Bank": "YESBANK.NS"

    }

    sectors = {

        "HCL Technologies": "Information Technology",

        "Reliance Industries": "Diversified Conglomerate",

        "Sun Pharma": "Pharmaceuticals",

        "Shree Cement": "Cement",

        "Godrej Consumer Products": "FMCG",

        "YES Bank": "Banking"

    }

    selected_assets = st.multiselect(

        "Select Portfolio Stocks",

        options=list(stock_options.keys()),

        default=list(stock_options.keys())

    )

    col1, col2 = st.columns(2)

    with col1:

        period = st.selectbox(

            "Historical Period",

            ["6mo", "1y", "2y", "5y"],

            index=3

        )

    with col2:

        risk_free_rate = st.number_input(

            "Assumed Annual Risk-Free Rate (%)",

            min_value=0.0,

            max_value=20.0,

            value=6.0,

            step=0.25

        ) / 100


    investment = st.number_input(

        "Initial Investment (₹)",

        min_value=1000,

        value=100000,

        step=10000

    )


    if not selected_assets:

        st.warning("Select at least one stock.")

        return


    tickers = [
        stock_options[asset]
        for asset in selected_assets
    ]


    try:

        # ====================================================
        # FETCH HISTORICAL DATA
        # ====================================================

        with st.spinner("Fetching historical stock data..."):

            prices = get_multiple_stock_data(
                tickers,
                period
            )

        if prices.empty:

            st.warning("No historical data available.")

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


        prices = prices[tickers].copy()

        prices.columns = selected_assets

        prices = prices.dropna()


        if len(prices) < 30:

            st.warning(
                "Insufficient common historical observations."
            )

            return


        returns = prices.pct_change(
            fill_method=None
        ).dropna()


        st.caption(

            f"Data Source: Yahoo Finance | "

            f"Observations: {len(prices)} | "

            f"{prices.index[0]:%d %b %Y} to "

            f"{prices.index[-1]:%d %b %Y}"

        )


        # ====================================================
        # PORTFOLIO ALLOCATION
        # ====================================================

        st.subheader("Portfolio Allocation")

        allocation_method = st.selectbox(

            "Allocation Method",

            [

                "Equal Weight",

                "Custom Weight"

            ]

        )

        n = len(selected_assets)


        if allocation_method == "Equal Weight":

            weights = np.full(n, 1 / n)


        else:

            st.write("Enter allocation for each selected stock.")

            custom_weights = []

            for asset in selected_assets:

                weight = st.number_input(

                    f"{asset} Weight",

                    min_value=0.0,

                    max_value=100.0,

                    value=round(100 / n, 2),

                    step=0.1

                )

                custom_weights.append(weight)


            total_weight = sum(custom_weights)

            if total_weight == 0:

                st.warning(
                    "Portfolio allocation cannot be zero."
                )

                return


            weights = np.array(
                custom_weights
            ) / total_weight


            if abs(total_weight - 100) > 0.01:

                st.info(
                    "Entered weights have been normalized "
                    "to a total allocation of 100%."
                )


        allocation = pd.DataFrame({

            "Stock": selected_assets,

            "Sector": [
                sectors[asset]
                for asset in selected_assets
            ],

            "Weight (%)": weights * 100,

            "Investment (₹)": weights * investment

        })


        st.dataframe(

            allocation.round(2),

            hide_index=True,

            use_container_width=True

        )


        # ====================================================
        # PORTFOLIO CALCULATIONS
        # ====================================================

        portfolio_returns = returns.dot(weights)

        annual_return = (
            portfolio_returns.mean() * 252
        )

        annual_volatility = (
            portfolio_returns.std() * np.sqrt(252)
        )

        sharpe_ratio = (

            (annual_return - risk_free_rate)

            / annual_volatility

            if annual_volatility > 0

            else np.nan

        )


        cumulative_growth = (

            1 + portfolio_returns

        ).cumprod()


        cumulative_return = (

            cumulative_growth.iloc[-1] - 1

        )


        portfolio_value = (

            investment * cumulative_growth

        )


        rolling_peak = (

            cumulative_growth.cummax().clip(lower=1)

        )


        drawdown = (

            cumulative_growth / rolling_peak - 1

        )


        maximum_drawdown = drawdown.min()


        # ====================================================
        # KEY PERFORMANCE INDICATORS
        # ====================================================

        st.subheader("Portfolio Performance")

        m1, m2, m3 = st.columns(3)


        with m1:

            st.metric(

                "Annualized Mean Return",

                f"{annual_return * 100:.2f}%"

            )


        with m2:

            st.metric(

                "Annualized Volatility",

                f"{annual_volatility * 100:.2f}%"

            )


        with m3:

            st.metric(

                "Sharpe Ratio",

                f"{sharpe_ratio:.3f}"

            )


        m4, m5, m6 = st.columns(3)


        with m4:

            st.metric(

                "Cumulative Return",

                f"{cumulative_return * 100:.2f}%"

            )


        with m5:

            st.metric(

                "Maximum Drawdown",

                f"{maximum_drawdown * 100:.2f}%"

            )


        with m6:

            st.metric(

                "Final Portfolio Value",

                f"₹{portfolio_value.iloc[-1]:,.2f}"

            )


        # ====================================================
        # PORTFOLIO ALLOCATION CHART
        # ====================================================

        st.subheader("Stock Allocation")

        fig_allocation = px.pie(

            allocation,

            names="Stock",

            values="Weight (%)",

            hole=0.55,

            color_discrete_sequence=[

                "#0d9488",

                "#2563eb",

                "#9333ea",

                "#f59e0b",

                "#16a34a",

                "#db2777"

            ]

        )

        fig_allocation.update_layout(

            template="plotly_white",

            font=dict(
                color="#172033",
                size=13
            ),

            height=450,

            legend=dict(

                orientation="h",

                y=-0.15,

                x=0

            )

        )


        st.plotly_chart(

            fig_allocation,

            theme=None,

            use_container_width=True,

            config={

                "staticPlot": True,

                "displayModeBar": False

            }

        )


        # ====================================================
        # NORMALIZED STOCK PERFORMANCE
        # ====================================================

        st.subheader("Individual Stock Performance")

        normalized_prices = (

            prices / prices.iloc[0]

        ) * 100


        fig_stocks = px.line(

            normalized_prices,

            title="Growth of ₹100 Across Selected Stocks",

            labels={

                "index": "Date",

                "value": "Investment Value (₹)",

                "variable": "Stock"

            }

        )


        fig_stocks.update_layout(

            template="plotly_white",

            font=dict(
                color="#172033",
                size=13
            ),

            height=500,

            legend=dict(

                orientation="h",

                y=-0.2

            )

        )


        st.plotly_chart(

            fig_stocks,

            theme=None,

            use_container_width=True,

            config={

                "staticPlot": True,

                "displayModeBar": False

            }

        )


        # ====================================================
        # PORTFOLIO GROWTH
        # ====================================================

        st.subheader("Portfolio Wealth Creation")


        fig_growth = go.Figure()


        fig_growth.add_trace(

            go.Scatter(

                x=portfolio_value.index,

                y=portfolio_value,

                mode="lines",

                name="Portfolio Value",

                line=dict(

                    color="#0d9488",

                    width=3

                ),

                fill="tozeroy",

                fillcolor="rgba(13,148,136,0.09)"

            )

        )


        fig_growth.add_hline(

            y=investment,

            line_dash="dash",

            line_color="#64748b",

            annotation_text="Initial Investment"

        )


        fig_growth.update_layout(

            title="Historical Portfolio Growth",

            template="plotly_white",

            font=dict(color="#172033"),

            xaxis_title="Date",

            yaxis_title="Portfolio Value (₹)",

            height=450,

            showlegend=False

        )


        st.plotly_chart(

            fig_growth,

            theme=None,

            use_container_width=True,

            config={

                "staticPlot": True,

                "displayModeBar": False

            }

        )


        # ====================================================
        # INDIVIDUAL STOCK STATISTICS
        # ====================================================

        st.subheader("Individual Stock Risk and Return")


        stock_annual_returns = (

            returns.mean() * 252

        )


        stock_annual_volatility = (

            returns.std() * np.sqrt(252)

        )


        stock_sharpe = (

            stock_annual_returns - risk_free_rate

        ) / stock_annual_volatility.replace(0, np.nan)


        individual_stats = pd.DataFrame({

            "Annualized Mean Return (%)":

                stock_annual_returns * 100,

            "Annualized Volatility (%)":

                stock_annual_volatility * 100,

            "Sharpe Ratio":

                stock_sharpe,

            "Cumulative Return (%)":

                (prices.iloc[-1] / prices.iloc[0] - 1) * 100

        })


        st.dataframe(

            individual_stats.round(3),

            use_container_width=True

        )


        # ====================================================
        # RISK RETURN SCATTER PLOT
        # ====================================================

        st.subheader("Stock Risk-Return Comparison")


        risk_return = pd.DataFrame({

            "Stock": stock_annual_returns.index,

            "Return": stock_annual_returns.values * 100,

            "Risk": stock_annual_volatility.values * 100

        })


        fig_risk = px.scatter(

            risk_return,

            x="Risk",

            y="Return",

            color="Stock",

            text="Stock",

            labels={

                "Risk": "Annualized Volatility (%)",

                "Return": "Annualized Mean Return (%)"

            }

        )


        fig_risk.update_traces(

            marker=dict(size=14),

            textposition="top center"

        )


        fig_risk.update_layout(

            template="plotly_white",

            font=dict(color="#172033"),

            height=500,

            showlegend=False

        )


        st.plotly_chart(

            fig_risk,

            theme=None,

            use_container_width=True,

            config={

                "staticPlot": True,

                "displayModeBar": False

            }

        )


        # ====================================================
        # CORRELATION MATRIX
        # ====================================================

        st.subheader("Stock Return Correlation Matrix")


        correlation = returns.corr()


        fig_corr = px.imshow(

            correlation,

            text_auto=".2f",

            color_continuous_scale="RdBu_r",

            zmin=-1,

            zmax=1,

            aspect="auto"

        )


        fig_corr.update_layout(

            template="plotly_white",

            font=dict(color="#172033", size=12),

            height=500,

            xaxis_title="Stocks",

            yaxis_title="Stocks"

        )


        st.plotly_chart(

            fig_corr,

            theme=None,

            use_container_width=True,

            config={

                "staticPlot": True,

                "displayModeBar": False

            }

        )


        # ====================================================
        # PORTFOLIO DRAWDOWN
        # ====================================================

        st.subheader("Portfolio Drawdown")


        fig_drawdown = go.Figure()


        fig_drawdown.add_trace(

            go.Scatter(

                x=drawdown.index,

                y=drawdown * 100,

                fill="tozeroy",

                mode="lines",

                line=dict(color="#dc2626"),

                fillcolor="rgba(220,38,38,0.13)"

            )

        )


        fig_drawdown.update_layout(

            template="plotly_white",

            font=dict(color="#172033"),

            xaxis_title="Date",

            yaxis_title="Drawdown (%)",

            height=400

        )


        st.plotly_chart(

            fig_drawdown,

            theme=None,

            use_container_width=True,

            config={

                "staticPlot": True,

                "displayModeBar": False

            }

        )


        # ====================================================
        # DOWNLOAD RESULTS
        # ====================================================

        st.subheader("Download Portfolio Results")


        st.download_button(

            label="Download Individual Stock Statistics",

            data=individual_stats.to_csv(),

            file_name="HRSSGY_Stock_Statistics.csv",

            mime="text/csv"

        )


        st.download_button(

            label="Download Historical Stock Prices",

            data=prices.to_csv(),

            file_name="HRSSGY_Historical_Prices.csv",

            mime="text/csv"

        )


        st.download_button(

            label="Download Portfolio Allocation",

            data=allocation.to_csv(index=False),

            file_name="HRSSGY_Portfolio_Allocation.csv",

            mime="text/csv"

        )


        st.caption(

            "Methodology: Annualization based on 252 trading "

            "days. Portfolio returns assume constant weights "

            "through daily rebalancing. Transaction costs, "

            "taxes and slippage are excluded."

        )


        st.caption(

            "HRSSGY QuantLab | Group 11 | NMIMS Bengaluru. "

            "For academic research purposes only."

        )


    except Exception as e:

        st.error(
            f"Unable to run equity portfolio analysis: {e}"
        )
