
import streamlit as st
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from arch import arch_model
from utils.data import get_stock_data


def render():

    st.title("Banking Sector - GARCH Volatility Analysis")

    st.write(
        "Estimate time-varying volatility, volatility persistence "
        "and market risk for selected banking stocks."
    )

    # ============================================================
    # BANK SELECTION AND MODEL SETTINGS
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
        "Historical Period",
        ["1y", "2y", "5y"],
        index=2
    )

    distribution = st.selectbox(
        "Error Distribution",
        ["normal", "t", "skewt"],
        index=1
    )

    forecast_horizon = st.slider(
        "Volatility Forecast Horizon (Trading Days)",
        min_value=1,
        max_value=30,
        value=10
    )

    # ============================================================
    # DATA COLLECTION AND VALIDATION
    # ============================================================

    try:

        df = get_stock_data(ticker, period, "1d").copy()

        if df.empty:
            st.warning("No market data available.")
            return

        returns = (
            df["Close"].pct_change().dropna() * 100
        )

        returns = returns.replace(
            [np.inf, -np.inf], np.nan
        ).dropna()

        if len(returns) < 50:
            st.warning(
                "At least 50 daily return observations are required."
            )
            return

        if len(returns) < 250:
            st.info(
                "A longer historical period is recommended "
                "for more reliable GARCH estimation."
            )

        if returns.std() == 0:
            st.warning("Returns have insufficient variation.")
            return

        # ========================================================
        # GARCH(1,1) MODEL ESTIMATION
        # ========================================================

        model = arch_model(
            returns,
            mean="Constant",
            vol="GARCH",
            p=1,
            q=1,
            dist=distribution
        )

        with st.spinner("Estimating GARCH model..."):

            result = model.fit(disp="off")

        if result.convergence_flag != 0:
            st.warning(
                "The GARCH model did not converge successfully. "
                "Try a different historical period or distribution."
            )
            return

        # ========================================================
        # MODEL RESULTS
        # ========================================================

        st.subheader(f"{selected_bank} - GARCH Model Results")

        st.text(str(result.summary()))

        omega = result.params["omega"]
        alpha = result.params["alpha[1]"]
        beta = result.params["beta[1]"]

        persistence = alpha + beta

        # ========================================================
        # MODEL PARAMETERS
        # ========================================================

        st.subheader("GARCH Model Parameters")

        parameter_table = pd.DataFrame({
            "Parameter": [
                "Omega",
                "Alpha",
                "Beta",
                "Alpha + Beta"
            ],
            "Estimated Value": [
                omega,
                alpha,
                beta,
                persistence
            ],
            "Interpretation": [
                "Constant component of conditional variance",
                "Impact of recent market shocks",
                "Persistence of previous volatility",
                "Overall volatility persistence"
            ]
        })

        st.dataframe(
            parameter_table.round(6),
            use_container_width=True,
            hide_index=True
        )

        # ========================================================
        # HISTORICAL CONDITIONAL VOLATILITY
        # ========================================================

        st.subheader("Historical Conditional Volatility")

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=result.conditional_volatility.index,
            y=result.conditional_volatility,
            name="GARCH Conditional Volatility",
            line=dict(color="orange")
        ))

        rolling_volatility = returns.rolling(30).std()

        fig.add_trace(go.Scatter(
            x=rolling_volatility.index,
            y=rolling_volatility,
            name="30-Day Rolling Volatility",
            line=dict(color="royalblue")
        ))

        fig.update_layout(
            title=f"{selected_bank} - GARCH(1,1) Volatility",
            xaxis_title="Date",
            yaxis_title="Daily Volatility (%)",
            template="plotly_dark",
            hovermode="x unified",
            height=500
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        # ========================================================
        # VOLATILITY AND RISK METRICS
        # ========================================================

        latest_volatility = (
            result.conditional_volatility.iloc[-1]
        )

        annualized_volatility = (
            latest_volatility * np.sqrt(252)
        )

        historical_volatility = (
            returns.std() * np.sqrt(252)
        )

        st.subheader("Volatility and Risk Metrics")

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric(
                "Latest Daily Volatility",
                f"{latest_volatility:.3f}%"
            )

        with col2:
            st.metric(
                "Annualized GARCH Volatility",
                f"{annualized_volatility:.2f}%"
            )

        with col3:
            st.metric(
                "Historical Annualized Volatility",
                f"{historical_volatility:.2f}%"
            )

        col4, col5, col6 = st.columns(3)

        with col4:
            st.metric(
                "Volatility Persistence",
                f"{persistence:.4f}"
            )

        with col5:
            st.metric(
                "AIC",
                f"{result.aic:.2f}"
            )

        with col6:
            st.metric(
                "BIC",
                f"{result.bic:.2f}"
            )

        # ========================================================
        # LONG-RUN VOLATILITY
        # ========================================================

        st.subheader("Long-Run Volatility")

        if persistence < 1:

            long_run_variance = (
                omega / (1 - persistence)
            )

            long_run_volatility = np.sqrt(
                long_run_variance
            )

            annualized_long_run_volatility = (
                long_run_volatility * np.sqrt(252)
            )

            col7, col8 = st.columns(2)

            with col7:
                st.metric(
                    "Long-Run Daily Volatility",
                    f"{long_run_volatility:.3f}%"
                )

            with col8:
                st.metric(
                    "Long-Run Annualized Volatility",
                    f"{annualized_long_run_volatility:.2f}%"
                )

            if 0 < persistence < 1:

                half_life = (
                    np.log(0.5) / np.log(persistence)
                )

                st.metric(
                    "Volatility Shock Half-Life",
                    f"{half_life:.2f} trading days"
                )

        else:

            st.warning(
                "Alpha + Beta is greater than or equal to 1. "
                "A finite unconditional variance cannot be "
                "calculated under the standard GARCH formula."
            )

        # ========================================================
        # VOLATILITY FORECAST
        # ========================================================

        st.subheader("Future Volatility Forecast")

        forecast = result.forecast(
            horizon=forecast_horizon,
            reindex=False
        )

        forecast_variance = (
            forecast.variance.iloc[-1].values
        )

        forecast_volatility = np.sqrt(
            forecast_variance
        )

        forecast_table = pd.DataFrame({
            "Trading Day": range(
                1, forecast_horizon + 1
            ),
            "Forecast Daily Volatility (%)":
                forecast_volatility,
            "Annualized Volatility (%)":
                forecast_volatility * np.sqrt(252)
        })

        st.dataframe(
            forecast_table.round(4),
            use_container_width=True,
            hide_index=True
        )

        forecast_fig = go.Figure()

        forecast_fig.add_trace(go.Scatter(
            x=forecast_table["Trading Day"],
            y=forecast_table[
                "Forecast Daily Volatility (%)"
            ],
            mode="lines+markers",
            name="Forecast Volatility",
            line=dict(color="orange")
        ))

        forecast_fig.update_layout(
            title=(
                f"{selected_bank} - "
                f"{forecast_horizon}-Day Volatility Forecast"
            ),
            xaxis_title="Future Trading Day",
            yaxis_title="Forecast Daily Volatility (%)",
            template="plotly_dark",
            hovermode="x unified"
        )

        st.plotly_chart(
            forecast_fig,
            use_container_width=True
        )

        # ========================================================
        # MODEL INTERPRETATION
        # ========================================================

        st.subheader("Model Interpretation")

        if persistence >= 1:

            st.warning(
                "The estimated volatility process is not "
                "covariance stationary. Market shocks may "
                "have highly persistent effects."
            )

        elif persistence >= 0.95:

            st.info(
                f"{selected_bank} exhibits high volatility "
                "persistence. The impact of market shocks "
                "is expected to decay slowly."
            )

        elif persistence >= 0.80:

            st.info(
                f"{selected_bank} exhibits moderate to high "
                "volatility persistence."
            )

        else:

            st.info(
                f"{selected_bank} exhibits relatively lower "
                "volatility persistence. Market shocks are "
                "expected to decay more quickly."
            )

        if distribution == "t":

            st.write(
                "The Student's t-distribution allows the model "
                "to capture fat-tailed financial returns."
            )

        elif distribution == "skewt":

            st.write(
                "The skewed Student's t-distribution allows "
                "for asymmetry and fat tails in stock returns."
            )

        else:

            st.write(
                "The normal distribution assumes symmetric "
                "and normally distributed standardized errors."
            )

        st.divider()

        st.caption(
            "Source: Yahoo Finance | GARCH(1,1) Model. "
            "Annualized volatility assumes 252 trading days "
            "and uses square-root-of-time scaling. "
            "Forecasts are model-based estimates prepared "
            "for academic purposes."
        )

    except Exception as e:

        st.error(f"Unable to run GARCH model: {e}")
