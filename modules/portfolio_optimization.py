
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from scipy.optimize import minimize
from utils.data import get_multiple_stock_data


def render():

    st.title("Banking Portfolio Optimization")

    st.write(
        "Identify optimal portfolio allocations across "
        "City Union Bank and its selected peer banks."
    )

    # ========================================================
    # BANK SELECTION
    # ========================================================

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
        "Historical Period",
        ["1y", "2y", "5y"],
        index=2
    )

    risk_free_rate = st.number_input(
        "Assumed Annual Risk-Free Rate (%)",
        min_value=0.0,
        max_value=20.0,
        value=6.5,
        step=0.25
    ) / 100

    simulations = st.slider(
        "Number of Portfolio Simulations",
        min_value=1000,
        max_value=10000,
        value=5000,
        step=1000
    )

    if len(selected_assets) < 2:

        st.warning("Select at least two banks.")
        return

    tickers = [
        stock_options[bank]
        for bank in selected_assets
    ]

    try:

        # ====================================================
        # HISTORICAL DATA
        # ====================================================

        prices = get_multiple_stock_data(
            tickers, period
        ).copy()

        if prices.empty:

            st.warning("No historical data available.")
            return

        missing = [
            ticker for ticker in tickers
            if ticker not in prices.columns
        ]

        if missing:

            st.warning(
                f"Missing market data: {', '.join(missing)}"
            )

            return

        prices = prices[tickers].dropna().sort_index()

        prices.columns = selected_assets

        returns = prices.pct_change(
            fill_method=None
        ).dropna()

        if len(returns) < 100:

            st.warning(
                "At least 100 daily observations are required."
            )

            return

        # ====================================================
        # TRAINING AND TESTING PERIODS
        # ====================================================

        split = int(len(returns) * 0.70)

        train_returns = returns.iloc[:split]

        test_returns = returns.iloc[split:]

        mean_returns = train_returns.mean() * 252

        covariance = train_returns.cov() * 252

        n = len(selected_assets)

        st.caption(
            f"Training period: "
            f"{train_returns.index[0]:%d %b %Y} to "
            f"{train_returns.index[-1]:%d %b %Y}"
        )

        st.caption(
            f"Testing period: "
            f"{test_returns.index[0]:%d %b %Y} to "
            f"{test_returns.index[-1]:%d %b %Y}"
        )

        # ====================================================
        # PORTFOLIO CALCULATIONS
        # ====================================================

        def portfolio_performance(weights):

            portfolio_return = np.dot(
                weights, mean_returns
            )

            portfolio_volatility = np.sqrt(
                max(
                    weights.T @ covariance.values @ weights,
                    0
                )
            )

            sharpe_ratio = (
                (portfolio_return - risk_free_rate)
                / portfolio_volatility
                if portfolio_volatility > 0
                else np.nan
            )

            return (
                portfolio_return,
                portfolio_volatility,
                sharpe_ratio
            )

        def objective_volatility(weights):

            return portfolio_performance(weights)[1]

        def objective_sharpe(weights):

            sharpe = portfolio_performance(weights)[2]

            return (
                -sharpe
                if np.isfinite(sharpe)
                else 1e10
            )

        # ====================================================
        # OPTIMIZATION CONSTRAINTS
        # ====================================================

        constraints = ({
            "type": "eq",
            "fun": lambda weights: np.sum(weights) - 1
        },)

        bounds = tuple(
            (0, 1) for _ in range(n)
        )

        initial_weights = np.ones(n) / n

        # ====================================================
        # MINIMUM VARIANCE PORTFOLIO
        # ====================================================

        min_variance = minimize(
            objective_volatility,
            initial_weights,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints
        )

        # ====================================================
        # MAXIMUM SHARPE RATIO PORTFOLIO
        # ====================================================

        max_sharpe = minimize(
            objective_sharpe,
            initial_weights,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints
        )

        if not min_variance.success:

            st.error("Minimum variance optimization failed.")
            return

        if not max_sharpe.success:

            st.error("Maximum Sharpe optimization failed.")
            return

        # ====================================================
        # MAXIMUM RETURN PORTFOLIO
        # ====================================================

        max_return_weights = np.zeros(n)

        max_return_weights[
            np.argmax(mean_returns.values)
        ] = 1

        optimized_portfolios = {
            "Equal Weight": initial_weights,
            "Minimum Variance": min_variance.x,
            "Maximum Sharpe": max_sharpe.x,
            "Maximum Return": max_return_weights
        }

        # ====================================================
        # PORTFOLIO ALLOCATION
        # ====================================================

        st.subheader("Optimal Portfolio Allocation (%)")

        allocation = pd.DataFrame(
            optimized_portfolios,
            index=selected_assets
        ) * 100

        st.dataframe(
            allocation.round(2),
            use_container_width=True
        )

        # ====================================================
        # PORTFOLIO PERFORMANCE COMPARISON
        # ====================================================

        results = []

        for name, weights in optimized_portfolios.items():

            annual_return, volatility, sharpe = (
                portfolio_performance(weights)
            )

            results.append({
                "Portfolio": name,
                "Annual Mean Return (%)":
                    annual_return * 100,
                "Annual Volatility (%)":
                    volatility * 100,
                "Sharpe Ratio": sharpe
            })

        results_df = pd.DataFrame(
            results
        ).set_index("Portfolio")

        st.subheader("Training Period Performance")

        st.dataframe(
            results_df.round(3),
            use_container_width=True
        )

        # ====================================================
        # MONTE CARLO PORTFOLIO SIMULATION
        # ====================================================

        rng = np.random.default_rng(42)

        random_weights = rng.dirichlet(
            np.ones(n),
            size=simulations
        )

        simulated_returns = (
            random_weights @ mean_returns.values
        )

        simulated_volatility = np.sqrt(
            np.maximum(
                np.einsum(
                    "ij,jk,ik->i",
                    random_weights,
                    covariance.values,
                    random_weights
                ),
                0
            )
        )

        simulated_sharpe = np.divide(
            simulated_returns - risk_free_rate,
            simulated_volatility,
            out=np.full(
                simulations,
                np.nan
            ),
            where=simulated_volatility > 0
        )

        # ====================================================
        # EFFICIENT FRONTIER
        # ====================================================

        frontier_returns = []
        frontier_volatility = []

        minimum_return = portfolio_performance(
            min_variance.x
        )[0]

        targets = np.linspace(
            minimum_return,
            mean_returns.max(),
            50
        )

        for target in targets:

            target_constraints = (
                {
                    "type": "eq",
                    "fun": lambda w: np.sum(w) - 1
                },
                {
                    "type": "eq",
                    "fun": lambda w, t=target:
                        np.dot(w, mean_returns.values) - t
                }
            )

            solution = minimize(
                objective_volatility,
                initial_weights,
                method="SLSQP",
                bounds=bounds,
                constraints=target_constraints
            )

            if solution.success:

                frontier_returns.append(target * 100)

                frontier_volatility.append(
                    objective_volatility(solution.x) * 100
                )

        
        # ====================================================
        # EFFICIENT FRONTIER CHART
        # ====================================================

        st.subheader("Efficient Frontier")

        fig = go.Figure()

        # Efficient Frontier

        fig.add_trace(go.Scatter(
            x=frontier_volatility,
            y=frontier_returns,
            mode="lines",
            name="Efficient Frontier",
            line=dict(
                color="white",
                width=3
            )
        ))

        # Selected optimal portfolios

        chart_portfolios = {
            "Minimum Risk": (
                min_variance.x, "#00BFFF"
            ),

            "Maximum Sharpe / Optimal Portfolio": (
                max_sharpe.x, "#FFD700"
            ),

            "Maximum Return": (
                max_return_weights, "#FF6347"
            )
        }

        for name, (weights, color) in chart_portfolios.items():

            ret, vol, sharpe = portfolio_performance(
                weights
            )

            fig.add_trace(go.Scatter(
                x=[vol * 100],
                y=[ret * 100],
                mode="markers",
                name=name,
                marker=dict(
                    size=15,
                    color=color,
                    symbol="diamond",
                    line=dict(
                        color="white",
                        width=1
                    )
                ),
                hovertemplate=(
                    f"<b>{name}</b><br>"
                    f"Annual Return: {ret * 100:.2f}%<br>"
                    f"Annual Risk: {vol * 100:.2f}%<br>"
                    f"Sharpe Ratio: {sharpe:.3f}"
                    "<extra></extra>"
                )
            ))

        fig.update_layout(
            title="Banking Portfolio - Efficient Frontier",
            xaxis_title="Annualized Risk (%)",
            yaxis_title="Annualized Return (%)",
            template="plotly_dark",
            height=550,

            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.20,
                yanchor="top"
            ),

            margin=dict(
                l=70,
                r=50,
                t=70,
                b=120
            ),

            font=dict(size=13),

            hovermode="closest"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )


        # ====================================================
        # OUT-OF-SAMPLE PERFORMANCE
        # ====================================================

        st.subheader("Out-of-Sample Portfolio Performance")

        test_results = []

        growth = pd.DataFrame(
            index=test_returns.index
        )

        for name, weights in optimized_portfolios.items():

            portfolio_daily = test_returns.dot(weights)

            cumulative = (
                1 + portfolio_daily
            ).cumprod()

            growth[name] = cumulative * 100

            annual_return = (
                portfolio_daily.mean() * 252
            )

            annual_volatility = (
                portfolio_daily.std() * np.sqrt(252)
            )

            sharpe = (
                (annual_return - risk_free_rate)
                / annual_volatility
                if annual_volatility > 0
                else np.nan
            )

            drawdown = (
                cumulative /
                cumulative.cummax().clip(lower=1)
            ) - 1

            test_results.append({
                "Portfolio": name,
                "Cumulative Return (%)":
                    (cumulative.iloc[-1] - 1) * 100,
                "Annualized Mean Return (%)":
                    annual_return * 100,
                "Annualized Volatility (%)":
                    annual_volatility * 100,
                "Sharpe Ratio": sharpe,
                "Maximum Drawdown (%)":
                    drawdown.min() * 100
            })

        test_df = pd.DataFrame(
            test_results
        ).set_index("Portfolio")

        st.dataframe(
            test_df.round(3),
            use_container_width=True
        )

        # ====================================================
        # INVESTMENT GROWTH CHART
        # ====================================================

        growth = pd.concat([
            pd.DataFrame(
                {name: [100.0] for name in growth.columns},
                index=[train_returns.index[-1]]
            ),
            growth
        ])

        fig_growth = go.Figure()

        for name in growth.columns:

            fig_growth.add_trace(go.Scatter(
                x=growth.index,
                y=growth[name],
                mode="lines",
                name=name
            ))

        fig_growth.update_layout(
            title="Out-of-Sample Growth of ₹100",
            xaxis_title="Date",
            yaxis_title="Investment Value (INR)",
            template="plotly_dark",
            hovermode="x unified"
        )

        st.plotly_chart(
            fig_growth,
            use_container_width=True
        )

        # ====================================================
        # DOWNLOAD RESULTS
        # ====================================================

        st.download_button(
            "Download Optimal Portfolio Weights",
            allocation.to_csv().encode("utf-8"),
            file_name="Optimal_Banking_Portfolio.csv",
            mime="text/csv"
        )

        st.divider()

        st.caption(
            "Source: Yahoo Finance. "
            "Optimization assumes long-only portfolios, "
            "full investment, daily rebalancing and "
            "252 trading days per year. "
            "Transaction costs and taxes are excluded. "
            "The first 70% of observations are used for "
            "optimization and the remaining 30% for testing. "
            "Historical estimates do not guarantee future results."
        )

    except Exception as e:

        st.error(
            f"Unable to optimize portfolio: {e}"
        )
