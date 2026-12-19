
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
from utils.data import get_stock_data


def render():

    st.title("Banking Stocks - Algorithmic Trading")

    st.write(
        "Evaluate moving average crossover strategies "
        "for selected banking stocks."
    )

    # ============================================================
    # BANK STOCK SELECTION AND STRATEGY SETTINGS
    # ============================================================

    stock_options = {
        "City Union Bank": "CUB.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "Federal Bank": "FEDERALBNK.NS",
        "Axis Bank": "AXISBANK.NS"
    }

    selected_bank = st.selectbox(
        "Select Bank",
        options=list(stock_options.keys()),
        index=0
    )

    ticker = stock_options[selected_bank]

    period = st.selectbox(
        "Backtesting Period",
        ["6mo", "1y", "2y", "5y"],
        index=2
    )

    short_window = st.slider(
        "Short SMA",
        5, 50, 20
    )

    long_window = st.slider(
        "Long SMA",
        20, 200, 50
    )

    # ============================================================
    # VALIDATION AND DATA COLLECTION
    # ============================================================

    if short_window >= long_window:
        st.warning("Short SMA must be smaller than Long SMA.")
        return

    try:

        df = get_stock_data(ticker, period, "1d").copy()

        if df.empty:
            st.warning("No market data available.")
            return

        if len(df) <= long_window:
            st.warning(
                "Insufficient historical data for the selected "
                "moving average periods. Select a longer period."
            )
            return

        # ========================================================
        # STRATEGY LOGIC
        # ========================================================

        df["Short_SMA"] = (
            df["Close"].rolling(short_window).mean()
        )

        df["Long_SMA"] = (
            df["Close"].rolling(long_window).mean()
        )

        df["Signal"] = (
            df["Short_SMA"] > df["Long_SMA"]
        ).astype(int)

        df["Position"] = df["Signal"].diff()

        df["Market_Return"] = df["Close"].pct_change()

        # Use previous day's signal to avoid look-ahead bias.

        df["Strategy_Return"] = (
            df["Signal"].shift(1) * df["Market_Return"]
        )

        df["Buy_Hold"] = (
            1 + df["Market_Return"].fillna(0)
        ).cumprod()

        df["Strategy"] = (
            1 + df["Strategy_Return"].fillna(0)
        ).cumprod()

        # ========================================================
        # PRICE AND TRADING SIGNALS
        # ========================================================

        st.subheader(f"{selected_bank} - Price and Trading Signals")

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df.index,
            y=df["Close"],
            name="Closing Price"
        ))

        fig.add_trace(go.Scatter(
            x=df.index,
            y=df["Short_SMA"],
            name=f"SMA {short_window}"
        ))

        fig.add_trace(go.Scatter(
            x=df.index,
            y=df["Long_SMA"],
            name=f"SMA {long_window}"
        ))

        buy_signals = df[df["Position"] == 1]
        sell_signals = df[df["Position"] == -1]

        fig.add_trace(go.Scatter(
            x=buy_signals.index,
            y=buy_signals["Close"],
            mode="markers",
            name="Buy",
            marker=dict(
                symbol="triangle-up",
                size=10,
                color="green"
            )
        ))

        fig.add_trace(go.Scatter(
            x=sell_signals.index,
            y=sell_signals["Close"],
            mode="markers",
            name="Sell",
            marker=dict(
                symbol="triangle-down",
                size=10,
                color="red"
            )
        ))

        fig.update_layout(
            title=f"{selected_bank} - SMA Crossover Strategy",
            xaxis_title="Date",
            yaxis_title="Stock Price (INR)",
            template="plotly_dark",
            hovermode="x unified",
            height=550
        )

        st.plotly_chart(fig, use_container_width=True)

        # ========================================================
        # STRATEGY PERFORMANCE
        # ========================================================

        st.subheader("Strategy Performance")

        performance = go.Figure()

        performance.add_trace(go.Scatter(
            x=df.index,
            y=df["Buy_Hold"],
            name="Buy and Hold"
        ))

        performance.add_trace(go.Scatter(
            x=df.index,
            y=df["Strategy"],
            name="SMA Strategy"
        ))

        performance.update_layout(
            title=f"{selected_bank} - Growth of ₹1 Invested",
            xaxis_title="Date",
            yaxis_title="Portfolio Value (INR)",
            template="plotly_dark",
            hovermode="x unified"
        )

        st.plotly_chart(
            performance,
            use_container_width=True
        )

        # ========================================================
        # PERFORMANCE METRICS
        # ========================================================

        strategy_return = (
            df["Strategy"].iloc[-1] - 1
        ) * 100

        buy_hold_return = (
            df["Buy_Hold"].iloc[-1] - 1
        ) * 100

        excess_return = strategy_return - buy_hold_return

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Strategy Return",
                f"{strategy_return:.2f}%"
            )

        with col2:
            st.metric(
                "Buy and Hold Return",
                f"{buy_hold_return:.2f}%"
            )

        with col3:
            st.metric(
                "Excess Return",
                f"{excess_return:.2f} pp"
            )

        st.divider()

        # ========================================================
        # STRATEGY INTERPRETATION
        # ========================================================

        st.subheader("Strategy Interpretation")

        if strategy_return > buy_hold_return:

            st.success(
                f"The SMA crossover strategy outperformed the "
                f"buy-and-hold strategy for {selected_bank} "
                f"by {excess_return:.2f} percentage points."
            )

        elif strategy_return < buy_hold_return:

            st.warning(
                f"The SMA crossover strategy underperformed the "
                f"buy-and-hold strategy for {selected_bank} "
                f"by {abs(excess_return):.2f} percentage points."
            )

        else:

            st.info(
                "Both strategies generated equal cumulative returns."
            )

        st.caption(
            "Illustrative backtest for academic purposes. "
            "Transaction costs, slippage and taxes are not included. "
            "Uninvested cash is assumed to earn zero return."
        )

    except Exception as e:

        st.error(f"Unable to run strategy: {e}")
