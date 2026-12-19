
import streamlit as st

from modules import moving_averages
from modules import garch
from modules import algorithmic_trading
from modules import portfolio
from modules import analytics


st.set_page_config(
    page_title="Banking Sector Financial Analytics",
    page_icon="🏦",
    layout="wide"
)

st.sidebar.title("Banking Analytics")
st.sidebar.caption("City Union Bank & Peer Analysis")

# ============================================================
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================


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

# ============================================================
# ########## MAKE CHANGES HERE: PAGE NAVIGATION ##########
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
# ########## END CUSTOMIZATION ZONE ##########
# ============================================================


if selected_page == "Home":

    st.title("FINA | Financial Analytics")

    st.write(
        "A simple, interactive financial analytics application "
        "built using Python and Streamlit."
    )

    st.divider()

    st.subheader("Available Modules")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📈 Portfolio")
        st.write("Explore portfolio allocation and returns.")

    with col2:
        st.markdown("### 📉 GARCH")
        st.write("Estimate and visualize financial volatility.")

    with col3:
        st.markdown("### 🤖 Algorithmic Trading")
        st.write("Experiment with rule-based trading strategies.")

    col4, col5, col6 = st.columns(3)

    with col4:
        st.markdown("### 📊 Moving Averages")
        st.write("Explore SMA indicators and price trends.")

    with col5:
        st.markdown("### 🔍 Analytics")
        st.write("Explore descriptive statistics and correlations.")

    with col6:
        st.markdown("### 🛠️ Open Source")
        st.write("Fork the project and customize your own modules.")

    st.divider()

    st.info(
        "Select a module from the sidebar to get started."
    )

else:

    pages[selected_page]()
