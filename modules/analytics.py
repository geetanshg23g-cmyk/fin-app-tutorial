
import streamlit as st
import plotly.express as px
from utils.data import get_multiple_stock_data


def render():

        st.title("Banking Sector - Financial Analytics")
    st.write(
        "Comparative analysis of City Union Bank, HDFC Bank, "
        "Federal Bank and Axis Bank."
    )

    # ============================================================
    # ########## MAKE CHANGES HERE: ASSET SELECTION ##########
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

        if prices.empty:
            st.warning("No data available.")
            return

        returns = prices.pct_change().dropna()

        st.subheader("Historical Prices")
        st.dataframe(prices.tail(10), use_container_width=True)

        st.subheader("Descriptive Statistics")

        st.dataframe(
            prices.describe(),
            use_container_width=True
        )

        st.subheader("Daily Returns")

        fig_returns = px.line(
            returns,
            title="Daily Percentage Returns"
        )

        fig_returns.update_layout(template="plotly_dark")

        st.plotly_chart(fig_returns, use_container_width=True)

        st.subheader("Correlation Matrix")

        correlation = returns.corr()

        fig_corr = px.imshow(
            correlation,
            text_auto=".2f",
            color_continuous_scale="RdBu",
            zmin=-1,
            zmax=1,
            title="Asset Return Correlations"
        )

        fig_corr.update_layout(template="plotly_dark")

        st.plotly_chart(fig_corr, use_container_width=True)

    except Exception as e:
        st.error(f"Unable to run analytics: {e}")
