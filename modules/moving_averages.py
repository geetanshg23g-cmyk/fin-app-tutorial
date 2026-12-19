
import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go


def render():

    st.title("Banking Sector - Moving Average Analysis")

    st.write(
        "Analyse historical stock price trends and moving average "
        "indicators for City Union Bank and its peer banks."
    )

    # ============================================================
    # BANK STOCK SELECTION
    # ============================================================

    stock_options = {
        "City Union Bank": "CUB.NS",
        "HDFC Bank": "HDFCBANK.NS",
        "Federal Bank": "FEDERALBNK.NS",
        "Axis Bank": "AXISBANK.NS"
    }

    selected_stock = st.selectbox(
        "Select Bank",
        list(stock_options.keys()),
        index=0
    )

    ticker = stock_options[selected_stock]

    # ============================================================
    # HISTORICAL PERIOD AND DATA INTERVAL
    # ============================================================

    col1, col2 = st.columns(2)

    with col1:
        period = st.selectbox(
            "Historical Period",
            ["6mo", "1y", "2y", "5y"],
            index=2
        )

    with col2:
        interval = st.selectbox(
            "Data Interval",
            ["1d", "1wk", "1mo"],
            index=0
        )

    interval_labels = {
        "1d": "Day",
        "1wk": "Week",
        "1mo": "Month"
    }

    interval_unit = interval_labels[interval]

    # ============================================================
    # FETCH YAHOO FINANCE DATA
    # ============================================================

    @st.cache_data(ttl=900)
    def fetch_data(ticker, period, interval):

        data = yf.Ticker(ticker).history(
            period=period,
            interval=interval,
            auto_adjust=True
        )

        return data

    try:

        with st.spinner("Fetching market data..."):

            df = fetch_data(
                ticker, period, interval
            ).copy()

        if df.empty:
            st.error("No market data found.")
            return

        df = df.dropna(subset=["Close"])

        if len(df) < 2:
            st.warning("Insufficient historical data.")
            return

    except Exception as e:

        st.error(f"Unable to fetch data: {e}")
        return

    st.success(
        f"Loaded data for {selected_stock} ({ticker})"
    )

    st.caption(
        f"Total available observations: {len(df)}"
    )

    # ============================================================
    # MOVING AVERAGE PARAMETERS
    # ============================================================

    st.subheader("Moving Average Parameters")

    available_smas = [7, 14, 20, 50, 100, 200]

    selected_smas = st.multiselect(
        f"Select SMA Periods ({interval_unit}s)",
        options=available_smas,
        default=[20, 50, 200]
    )

    custom_sma = st.number_input(
        "Add Custom SMA Period",
        min_value=2,
        max_value=500,
        value=30,
        step=1
    )

    add_custom = st.checkbox(
        "Include Custom SMA",
        value=False
    )

    if add_custom:

        selected_smas = selected_smas + [
            int(custom_sma)
        ]

    selected_smas = sorted(set(selected_smas))

    # ============================================================
    # VALIDATE SELECTED SMA PERIODS
    # ============================================================

    invalid_smas = [
        sma for sma in selected_smas
        if sma > len(df)
    ]

    if invalid_smas:

        st.warning(
            f"Insufficient observations for SMA periods: "
            f"{invalid_smas}. Select a longer historical "
            "period or a shorter data interval."
        )

    selected_smas = [
        sma for sma in selected_smas
        if sma <= len(df)
    ]

    # ============================================================
    # CALCULATE MOVING AVERAGES
    # ============================================================

    for sma in selected_smas:

        df[f"SMA_{sma}"] = df["Close"].rolling(
            window=sma
        ).mean()

    # ============================================================
    # PRICE AND MOVING AVERAGE CHART
    # ============================================================

    st.subheader("Price and Moving Average Chart")

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=df.index,
            y=df["Close"],
            name="Adjusted Closing Price",
            line=dict(
                width=2,
                color="white"
            )
        )
    )

    sma_colors = {
        7: "cyan",
        14: "pink",
        20: "royalblue",
        50: "orange",
        100: "purple",
        200: "limegreen"
    }

    for sma in selected_smas:

        fig.add_trace(
            go.Scatter(
                x=df.index,
                y=df[f"SMA_{sma}"],
                name=f"{sma}-{interval_unit} SMA",
                line=dict(
                    width=1.5,
                    color=sma_colors.get(sma, "yellow")
                )
            )
        )

    fig.update_layout(
        title=f"{selected_stock} - Moving Average Analysis",
        xaxis_title="Date",
        yaxis_title="Adjusted Price (INR)",
        template="plotly_dark",
        hovermode="x unified",
        height=600,
        legend_title="Indicators"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    # ============================================================
    # LATEST MARKET DATA
    # ============================================================

    st.subheader("Latest Market Data")

    latest_price = df["Close"].iloc[-1]

    previous_price = df["Close"].iloc[-2]

    price_change = (
        (latest_price / previous_price) - 1
    ) * 100

    period_return = (
        (latest_price / df["Close"].iloc[0]) - 1
    ) * 100

    col3, col4, col5 = st.columns(3)

    with col3:

        st.metric(
            "Latest Adjusted Closing Price",
            f"₹{latest_price:,.2f}",
            delta=f"{price_change:.2f}%"
        )

    with col4:

        st.metric(
            "Highest Adjusted Closing Price",
            f"₹{df['Close'].max():,.2f}"
        )

    with col5:

        st.metric(
            "Lowest Adjusted Closing Price",
            f"₹{df['Close'].min():,.2f}"
        )

    st.metric(
        "Return Over Selected Period",
        f"{period_return:.2f}%"
    )

    st.caption(
        "Price change is relative to the previous observation "
        "at the selected data interval."
    )

    # ============================================================
    # LATEST SMA VALUES AND TREND ANALYSIS
    # ============================================================

    if selected_smas:

        st.subheader("Moving Average Trend Analysis")

        sma_results = []

        for sma in selected_smas:

            sma_value = df[f"SMA_{sma}"].iloc[-1]

            if pd.isna(sma_value) or sma_value == 0:
                continue

            deviation = (
                (latest_price / sma_value) - 1
            ) * 100

            if latest_price > sma_value:

                trend = "Above SMA"

            elif latest_price < sma_value:

                trend = "Below SMA"

            else:

                trend = "At SMA"

            sma_results.append({
                "Moving Average":
                    f"{sma}-{interval_unit} SMA",
                "Latest Price (INR)":
                    round(latest_price, 2),
                "SMA Value (INR)":
                    round(sma_value, 2),
                "Deviation (%)":
                    round(deviation, 2),
                "Price Position":
                    trend
            })

        sma_table = pd.DataFrame(sma_results)

        st.dataframe(
            sma_table,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "A positive deviation indicates that the current "
            "adjusted price is above its moving average. "
            "A negative deviation indicates the opposite."
        )

    # ============================================================
    # GOLDEN CROSS AND DEATH CROSS ANALYSIS
    # ============================================================

    if 50 in selected_smas and 200 in selected_smas:

        st.subheader("Golden Cross and Death Cross Analysis")

        sma_50 = df["SMA_50"].iloc[-1]
        sma_200 = df["SMA_200"].iloc[-1]

        col6, col7 = st.columns(2)

        with col6:

            st.metric(
                f"50-{interval_unit} SMA",
                f"₹{sma_50:,.2f}"
            )

        with col7:

            st.metric(
                f"200-{interval_unit} SMA",
                f"₹{sma_200:,.2f}"
            )

        if sma_50 > sma_200:

            st.success(
                f"The 50-period SMA is above the 200-period "
                f"SMA for {selected_stock}, indicating "
                "a bullish moving average configuration."
            )

        elif sma_50 < sma_200:

            st.warning(
                f"The 50-period SMA is below the 200-period "
                f"SMA for {selected_stock}, indicating "
                "a bearish moving average configuration."
            )

        else:

            st.info(
                "Both moving averages are currently equal."
            )

        # Identify actual historical crossover events.

        valid_smas = df[
            ["SMA_50", "SMA_200"]
        ].dropna()

        if len(valid_smas) >= 2:

            sma_difference = (
                valid_smas["SMA_50"]
                - valid_smas["SMA_200"]
            )

            golden_cross = (
                (sma_difference > 0)
                & (sma_difference.shift(1) <= 0)
            )

            death_cross = (
                (sma_difference < 0)
                & (sma_difference.shift(1) >= 0)
            )

            crossover_events = pd.DataFrame({
                "Date": valid_smas.index,
                "Event": [
                    "Golden Cross" if gc
                    else "Death Cross" if dc
                    else ""
                    for gc, dc in zip(
                        golden_cross, death_cross
                    )
                ]
            })

            crossover_events = crossover_events[
                crossover_events["Event"] != ""
            ]

            if not crossover_events.empty:

                st.subheader("Historical Crossover Events")

                st.dataframe(
                    crossover_events.tail(10),
                    use_container_width=True,
                    hide_index=True
                )

            else:

                st.info(
                    "No crossover events were detected "
                    "within the available calculation period."
                )

        else:

            st.info(
                "Additional observations are required "
                "to identify historical crossover events."
            )

    # ============================================================
    # HISTORICAL DATA AND DOWNLOAD
    # ============================================================

    with st.expander("View Historical Data"):

        st.dataframe(
            df.tail(30).round(2),
            use_container_width=True
        )

    csv_data = df.to_csv().encode("utf-8")

    st.download_button(
        label="Download Historical Data and SMA Calculations",
        data=csv_data,
        file_name=f"{ticker}_moving_average_analysis.csv",
        mime="text/csv"
    )

    st.divider()

    st.caption(
        "Source: Yahoo Finance | NSE Listed Banking Stocks. "
        "Prices are adjusted for corporate actions. "
        "Moving averages are lagging indicators and do not "
        "guarantee future price movements. "
        "Analysis prepared for academic purposes."
    )
