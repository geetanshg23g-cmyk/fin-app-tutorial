
import streamlit as st
import plotly.express as px
import pandas as pd
from utils.data import get_multiple_stock_data


def render():

    st.title("Portfolio Analysis")
    st.write("Explore portfolio performance using selected market assets.")

   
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


    # ============================================================
    # ########## END CUSTOMIZATION ZONE ##########
    # ============================================================

    if not selected_assets:
        st.info("Select at least one asset.")
        return

    tickers = [
        stock_options[asset] for asset in selected_assets
    ]

    try:
        prices = get_multiple_stock_data(tickers, period)

        if prices.empty or len(prices.columns) == 0:
            st.warning("Unable to retrieve portfolio data.")
            return

        prices = prices.dropna()

        # ============================================================
        # ########## MAKE CHANGES HERE: PORTFOLIO WEIGHTS ##########
        # ============================================================

      
        # ========================================================
        # PORTFOLIO WEIGHT ALLOCATION
        # ========================================================

        allocation_method = st.selectbox(
            "Portfolio Allocation Method",
            ["Equal Weight", "City Union Bank Focused"]
        )

        n = len(prices.columns)

        if (
            allocation_method == "City Union Bank Focused"
            and "CUB.NS" in prices.columns
            and n > 1
        ):
            weights = [
                0.40 if ticker == "CUB.NS"
                else 0.60 / (n - 1)
                for ticker in prices.columns
            ]

        else:
            weights = [1 / n] * n


        # ============================================================
        # ########## END CUSTOMIZATION ZONE ##########
        # ============================================================

        portfolio_returns = returns.dot(weights)
        
        
        # Annualized portfolio risk and return

        annual_return = portfolio_returns.mean() * 252

        annual_volatility = (
            portfolio_returns.std() * (252 ** 0.5)
        )

        st.subheader("Portfolio Risk and Return")

        col1, col2 = st.columns(2)

        with col1:
            st.metric(
                "Annualized Mean Return",
                f"{annual_return * 100:.2f}%"
            )

        with col2:
            st.metric(
                "Annualized Volatility",
                f"{annual_volatility * 100:.2f}%"
            )
#OLD CODE
        
        returns = prices.pct_change().dropna()

        portfolio_returns = returns.dot(weights)

        cumulative_returns = (
            1 + portfolio_returns
        ).cumprod()

        st.subheader("Portfolio Performance")

        st.metric(
            "Cumulative Portfolio Return",
            f"{(cumulative_returns.iloc[-1] - 1) * 100:.2f}%"
        )

        fig = px.line(
            cumulative_returns,
            title="Portfolio Growth of 1 Unit of Capital",
            labels={"value": "Portfolio Value", "index": "Date"}
        )

        fig.update_layout(template="plotly_dark")

        st.plotly_chart(fig, use_container_width=True)

        st.subheader("Asset Allocation")

        allocation = pd.DataFrame({
            "Asset": prices.columns,
            "Weight": weights
        })

        fig_allocation = px.pie(
            allocation,
            names="Asset",
            values="Weight",
            title="Portfolio Weights"
        )

        st.plotly_chart(fig_allocation, use_container_width=True)

        st.subheader("Individual Asset Returns")

        asset_returns = (
            prices.iloc[-1] / prices.iloc[0] - 1
        ) * 100

        st.dataframe(
            asset_returns.rename("Return (%)").to_frame(),
            use_container_width=True
        )

    except Exception as e:
        st.error(f"Unable to analyse portfolio: {e}")
