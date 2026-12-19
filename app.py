
import streamlit as st
from modules import moving_averages
from modules import garch
from modules import algorithmic_trading
from modules import portfolio
from modules import analytics


st.set_page_config(
    page_title="Financial Analytics - 11",
    page_icon="📊",
    layout="wide"
)

# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

st.set_page_config(
    page_title="Financial Analytics - 11",
    page_icon="📊",
    layout="wide"
)

st.sidebar.title("Financial Analytics - 11")

st.sidebar.caption(
    "Banking Sector Research & Quantitative Analytics"
)

st.sidebar.divider()

st.sidebar.markdown("**Institution**")
st.sidebar.write("NMIMS Bengaluru")

st.sidebar.markdown("**Faculty Mentor**")
st.sidebar.write("Dr. Neha Chhabra Roy")

st.sidebar.markdown("**Development Team**")
st.sidebar.write("HRSSGY | Group 11")

st.sidebar.divider()
# ============================================================
# HOME PAGE
# ============================================================

if selected_page == "Home":

    st.title("Financial Analytics - 11")

    st.subheader("Banking Sector Analysis")

    st.caption("Developed by HRSSGY | Group 11")

    st.write(
        "An interactive financial analytics application "
        "focused on analysing the performance, risk and "
        "volatility of City Union Bank and its peer banks."
    )

    st.markdown(
        "**Primary Bank:** City Union Bank"
    )

    st.markdown(
        "**Peer Banks:** HDFC Bank, Federal Bank "
        "and Axis Bank"
    )

    st.markdown(
        "**Data Source:** Yahoo Finance | NSE Listed Stocks"
    )

    st.divider()

    # ========================================================
    # SELECTED BANKS
    # ========================================================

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

    # ========================================================
    # APPLICATION MODULES
    # ========================================================

    st.subheader("Available Modules")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.markdown("### Portfolio Analysis")

        st.write(
            "Analyse portfolio allocation, returns, "
            "volatility, Sharpe ratio, maximum drawdown "
            "and diversification benefits."
        )

    with col2:

        st.markdown("### GARCH Modelling")

        st.write(
            "Estimate conditional volatility, analyse "
            "volatility persistence and forecast "
            "future market volatility."
        )

    with col3:

        st.markdown("### Algorithmic Trading")

        st.write(
            "Backtest moving average crossover strategies "
            "and compare their performance against "
            "a buy-and-hold approach."
        )

    col4, col5, col6 = st.columns(3)

    with col4:

        st.markdown("### Moving Averages")

        st.write(
            "Explore historical price trends, moving "
            "averages, Golden Cross and Death Cross signals."
        )

    with col5:

        st.markdown("### Financial Analytics")

        st.write(
            "Compare historical returns, descriptive "
            "statistics, annualized volatility and "
            "correlations across banking stocks."
        )

    with col6:

        st.markdown("### Project Objective")

        st.write(
            "Apply quantitative finance and statistical "
            "modelling techniques to understand banking "
            "stock performance and market risk."
        )

    st.divider()

    st.info(
        "Select a module from the sidebar "
        "to begin your analysis."
    )

    st.caption(
        "Financial Analytics - 11 | HRSSGY | Group 11 | "
        "Academic Financial Analytics Project"
    )

else:

    pages[selected_page]()
