
import streamlit as st

from modules import moving_averages
from modules import garch
from modules import algorithmic_trading
from modules import portfolio
from modules import analytics


# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Banking Sector Financial Analytics",
    page_icon="🏦",
    layout="wide"
)

st.sidebar.title("Banking Analytics")
st.sidebar.caption("City Union Bank & Peer Analysis")


# ============================================================
# PAGE NAVIGATION
# ============================================================

pages = {
    "Home": None,
    "Portfolio Analysis": portfolio.render,
    "GARCH Modelling": garch.render,
    "Algorithmic Trading": algorithmic_trading.render,
    "Moving Averages": moving_averages.render,
    "Financial Analytics": analytics.render
}

selected_page = st.sidebar.selectbox(
    "Navigate",
    list(pages.keys())
)


# ============================================================
# HOME PAGE
# ============================================================

if selected_page == "Home":

    st.title("Banking Sector - Financial Analytics")

    st.write(
        "A comparative financial analytics project focusing on "
        "City Union Bank, HDFC Bank, Federal Bank and Axis Bank."
    )

    st.markdown("**Primary Bank:** City Union Bank")

    st.markdown(
        "**Peer Banks:** HDFC Bank, Federal Bank and Axis Bank"
    )

    st.markdown(
        "**Data Source:** Yahoo Finance | NSE Listed Stocks"
    )

    st.divider()

    st.subheader("Selected Banks")

    bank1, bank2, bank3, bank4 = st.columns(4)

    with bank1:
        st.markdown("### City Union Bank")
        st.caption("CUB.NS")
        st.write("Primary Bank")

    with bank2:
        st.markdown("### HDFC Bank")
        st.caption("HDFCBANK.NS")
        st.write("Peer Bank")

    with bank3:
        st.markdown("### Federal Bank")
        st.caption("FEDERALBNK.NS")
        st.write("Peer Bank")

    with bank4:
        st.markdown("### Axis Bank")
        st.caption("AXISBANK.NS")
        st.write("Peer Bank")

    st.divider()

    st.subheader("Available Modules")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📈 Portfolio Analysis")
        st.write(
            "Analyse portfolio allocation, historical returns "
            "and risk across the selected banking stocks."
        )

    with col2:
        st.markdown("### 📉 GARCH Modelling")
        st.write(
            "Estimate conditional volatility and examine "
            "volatility persistence in banking stocks."
        )

    with col3:
        st.markdown("### 🤖 Algorithmic Trading")
        st.write(
            "Backtest rule-based trading strategies and "
            "compare them with buy-and-hold returns."
        )

    col4, col5, col6 = st.columns(3)

    with col4:
        st.markdown("### 📊 Moving Averages")
        st.write(
            "Analyse stock price trends using simple "
            "moving averages."
        )

    with col5:
        st.markdown("### 🔍 Financial Analytics")
        st.write(
            "Compare descriptive statistics, daily returns "
            "and correlations between banking stocks."
        )

    with col6:
        st.markdown("### 🏦 Project Objective")
        st.write(
            "Evaluate the market performance and risk profile "
            "of City Union Bank relative to its selected peers."
        )

    st.divider()

    st.info(
        "Select a module from the sidebar to begin your analysis."
    )

    st.caption(
        "Developed using Python and Streamlit for academic purposes."
    )


# ============================================================
# RENDER SELECTED MODULE
# ============================================================

else:

    pages[selected_page]()
