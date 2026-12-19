
import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go

from scipy.optimize import minimize
from utils.data import get_multiple_stock_data


def render():

    st.title("Banking Portfolio Optimization")

    st.write(
        "Optimize portfolio allocation across City Union Bank "
        "and its selected peer banks using Markowitz "
        "Mean-Variance Portfolio Theory."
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

    col1, col2 = st.columns(2)

    with col1:

        risk_free_rate = st.number_input(
            "Assumed Annual Risk-Free Rate (%)",
            min_value=0.0,
            max_value=20.0,
            value=6.5,
            step=0.25
        ) / 100

    with col2:

        initial_investment = st.number_input(
            "Initial Investment (INR)",
            min_value=1000,
            value=100000,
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
        # HISTORICAL DATA COLLECTION
        # ====================================================

        prices = get_multiple_stock_data(
            tickers,
            period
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

        prices = prices[tickers].copy()

        prices = prices.replace(
            [np.inf, -np.inf],
            np.nan
        ).dropna().sort_index()

        if (prices <= 0).any().any():

            st.warning("Invalid historical price data.")
            return

        prices.columns = selected_assets

        returns = prices.pct_change(
            fill_method=None
        ).replace(
            [np.inf, -np.inf],
            np.nan
        ).dropna()

        if len(returns) < 100:

            st.warning(
                "At least 100 daily return observations "
                "are required."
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
            f"Training Period: "
            f"{train_returns.index[0]:%d %b %Y} to "
            f"{train_returns.index[-1]:%d %b %Y}"
        )

        st.caption(
            f"Testing Period: "
            f"{test_returns.index[0]:%d %b %Y} to "
            f"{test_returns.index[-1]:%d %b %Y}"
        )

        # ====================================================
        # PORTFOLIO PERFORMANCE FUNCTIONS
        # ====================================================

        def portfolio_performance(weights):

            weights = np.asarray(weights)

            portfolio_return = np.dot(
                weights,
                mean_returns.values
            )

            portfolio_variance = (
                weights.T
                @ covariance.values
                @ weights
            )

            portfolio_volatility = np.sqrt(
                max(portfolio_variance, 0)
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

        def objective_variance(weights):

            return float(
                weights.T
                @ covariance.values
                @ weights
            )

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
            "fun": lambda weights:
                np.sum(weights) - 1
        },)

        bounds = tuple(
            (0, 1) for _ in range(n)
        )

        initial_weights = np.ones(n) / n

        optimizer_options = {
            "maxiter": 1000,
            "ftol": 1e-12
        }

        # ====================================================
        # MINIMUM RISK PORTFOLIO
        # ====================================================

        min_variance = minimize(
            objective_variance,
            initial_weights,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options=optimizer_options
        )

        if not min_variance.success:

            st.error(
                "Minimum Risk Portfolio optimization failed."
            )

            return

        min_risk_weights = min_variance.x

        # ====================================================
        # MAXIMUM RETURN PORTFOLIO
        # ====================================================

        max_return_weights = np.zeros(n)

        max_return_weights[
            np.argmax(mean_returns.values)
        ] = 1.0

        # ====================================================
        # MAXIMUM SHARPE RATIO PORTFOLIO
        # ====================================================

        sharpe_candidates = []

        starting_points = [
            initial_weights,
            min_risk_weights,
            max_return_weights
        ]

        for starting_weights in starting_points:

            solution = minimize(
                objective_sharpe,
                starting_weights,
                method="SLSQP",
                bounds=bounds,
                constraints=constraints,
                options=optimizer_options
            )

            if (
                solution.success
                and abs(solution.x.sum() - 1) < 1e-6
                and np.isfinite(
                    portfolio_performance(solution.x)[2]
                )
            ):

                sharpe_candidates.append(solution)

        if not sharpe_candidates:

            st.error(
                "Maximum Sharpe Portfolio optimization failed."
            )

            return

        max_sharpe = min(
            sharpe_candidates,
            key=lambda result: result.fun
        )

        max_sharpe_weights = max_sharpe.x

        # ====================================================
        # TARGET RETURN OPTIMIZATION FUNCTION
        # ====================================================

        def optimize_target_return(target, start_weights):

            target_constraints = (

                {
                    "type": "eq",
                    "fun": lambda w:
                        np.sum(w) - 1
                },

                {
                    "type": "eq",
                    "fun": lambda w:
                        np.dot(
                            w,
                            mean_returns.values
                        ) - target
                }
            )

            solution = minimize(
                objective_variance,
                start_weights,
                method="SLSQP",
                bounds=bounds,
                constraints=target_constraints,
                options=optimizer_options
            )

            if not solution.success:

                return None

            actual_return = np.dot(
                solution.x,
                mean_returns.values
            )

            if (
                abs(solution.x.sum() - 1) > 1e-6
                or abs(actual_return - target) > 1e-6
            ):

                return None

            return solution.x

        # ====================================================
        # EFFICIENT FRONTIER CALCULATION
        # ====================================================

        frontier_returns = []

        frontier_volatility = []

        minimum_risk_return = portfolio_performance(
            min_risk_weights
        )[0]

        maximum_return = portfolio_performance(
            max_return_weights
        )[0]

        targets = np.linspace(
            minimum_risk_return,
            maximum_return,
            100
        )

        start_weights = min_risk_weights.copy()

        for target in targets:

            weights = optimize_target_return(
                target,
                start_weights
            )

            if weights is not None:

                ret, vol, sharpe = (
                    portfolio_performance(weights)
                )

                frontier_returns.append(ret * 100)

                frontier_volatility.append(vol * 100)

                start_weights = weights.copy()

        if len(frontier_returns) < 2:

            st.error(
                "Unable to construct the efficient frontier."
            )

            return

        # ====================================================
        # OPTIMAL PORTFOLIO - TARGET RETURN METHOD
        # ====================================================

        st.divider()

        st.subheader("Optimal Portfolio Objective")

        min_target = float(
            minimum_risk_return * 100
        )

        max_target = float(
            maximum_return * 100
        )

        if max_target - min_target < 1e-6:

            target_return = min_target / 100

            optimal_weights = min_risk_weights.copy()

            st.info(
                "The feasible return range is effectively constant."
            )

        else:

            target_return = st.number_input(

                "Target Annualized Return (%)",

                min_value=min_target,

                max_value=max_target,

                value=(min_target + max_target) / 2,

                step=0.1,

                format="%.3f"
            ) / 100

            st.caption(
                f"Feasible efficient return range: "
                f"{min_target:.2f}% to {max_target:.2f}%"
            )

            optimal_weights = optimize_target_return(
                target_return,
                min_risk_weights
            )

            if optimal_weights is None:

                st.error(
                    "Unable to optimize the portfolio "
                    "for the selected target return."
                )

                return

        st.caption(
            "The Optimal Portfolio minimizes portfolio risk "
            "while meeting the selected target return."
        )

        # ====================================================
        # FINAL PORTFOLIO ALLOCATIONS
        # ====================================================

        optimized_portfolios = {

            "Equal Weight":
                initial_weights,

            "Minimum Risk":
                min_risk_weights,

            "Maximum Sharpe":
                max_sharpe_weights,

            "Optimal Portfolio":
                optimal_weights,

            "Maximum Return":
                max_return_weights
        }

        # ====================================================
        # PORTFOLIO WEIGHT COMPARISON
        # ====================================================

        st.subheader("Portfolio Weight Allocation (%)")

        allocation = pd.DataFrame(
            optimized_portfolios,
            index=selected_assets
        ) * 100

        st.dataframe(
            allocation.round(2),
            use_container_width=True
        )

        # ====================================================
        # OPTIMAL PORTFOLIO METRICS
        # ====================================================

        opt_return, opt_risk, opt_sharpe = (
            portfolio_performance(optimal_weights)
        )

        st.subheader("Optimal Portfolio Summary")

        col3, col4, col5 = st.columns(3)

        with col3:

            st.metric(
                "Annualized Mean Return",
                f"{opt_return * 100:.2f}%"
            )

        with col4:

            st.metric(
                "Annualized Risk",
                f"{opt_risk * 100:.2f}%"
            )

        with col5:

            st.metric(
                "Sharpe Ratio",
                f"{opt_sharpe:.3f}"
            )

        optimal_allocation = pd.DataFrame({

            "Bank": selected_assets,

            "Optimal Weight (%)":
                optimal_weights * 100,

            "Investment (INR)":
                optimal_weights * initial_investment
        })

        st.dataframe(
            optimal_allocation.round(2),
            use_container_width=True,
            hide_index=True
        )

        # ====================================================
        # TRAINING PERIOD PERFORMANCE
        # ====================================================

        results = []

        for name, weights in optimized_portfolios.items():

            ret, vol, sharpe = (
                portfolio_performance(weights)
            )

            results.append({

                "Portfolio": name,

                "Annualized Mean Return (%)":
                    ret * 100,

                "Annualized Risk (%)":
                    vol * 100,

                "Sharpe Ratio":
                    sharpe
            })

        results_df = pd.DataFrame(
            results
        ).set_index("Portfolio")

        st.subheader("Portfolio Risk-Return Comparison")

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
            size=5000
        )

        simulated_returns = (
            random_weights
            @ mean_returns.values
        )

        simulated_variance = np.einsum(
            "ij,jk,ik->i",
            random_weights,
            covariance.values,
            random_weights
        )

        simulated_volatility = np.sqrt(
            np.maximum(simulated_variance, 0)
        )

        simulated_sharpe = np.divide(

            simulated_returns - risk_free_rate,

            simulated_volatility,

            out=np.full(
                len(simulated_returns),
                np.nan
            ),

            where=simulated_volatility > 0
        )

        # ====================================================
        # LOWER MINIMUM-VARIANCE BOUNDARY
        # ====================================================

        lower_returns = []

        lower_volatility = []

        lower_targets = np.linspace(

            minimum_risk_return,

            mean_returns.min(),

            40
        )

        start_weights = min_risk_weights.copy()

        for target in lower_targets:

            weights = optimize_target_return(
                target,
                start_weights
            )

            if weights is not None:

                ret, vol, _ = (
                    portfolio_performance(weights)
                )

                lower_returns.append(ret * 100)

                lower_volatility.append(vol * 100)

                start_weights = weights.copy()

        # ====================================================
        # EFFICIENT FRONTIER CHART
        # ====================================================

        st.divider()

        st.subheader("Efficient Frontier")

        fig = go.Figure()

        # Simulated portfolios

        fig.add_trace(go.Scatter(

            x=simulated_volatility * 100,

            y=simulated_returns * 100,

            mode="markers",

            name="Simulated Portfolios",

            showlegend=False,

            marker=dict(

                size=5,

                color=simulated_sharpe,

                colorscale="Viridis",

                opacity=0.65,

                showscale=True,

                colorbar=dict(

                    title=dict(
                        text="Sharpe Ratio",
                        side="right",
                        font=dict(
                            size=15,
                            color="#111827"
                        )
                    ),

                    tickfont=dict(
                        size=12,
                        color="#111827"
                    ),

                    tickformat=".2f",

                    x=1.03,

                    y=0.5,

                    len=0.85,

                    thickness=18
                )
            ),

            customdata=simulated_sharpe,

            hovertemplate=(
                "Risk: %{x:.2f}%<br>"
                "Return: %{y:.2f}%<br>"
                "Sharpe: %{customdata:.3f}"
                "<extra></extra>"
            )
        ))

        # Inefficient lower boundary

        fig.add_trace(go.Scatter(

            x=lower_volatility,

            y=lower_returns,

            mode="lines",

            name="Inefficient Boundary",

            showlegend=False,

            line=dict(
                color="#9CA3AF",
                width=2,
                dash="dash"
            )
        ))

        # Upper efficient frontier

        fig.add_trace(go.Scatter(

            x=frontier_volatility,

            y=frontier_returns,

            mode="lines",

            name="Efficient Frontier",

            line=dict(
                color="#DC2626",
                width=3,
                dash="dash"
            )
        ))

        # ====================================================
        # IMPORTANT PORTFOLIO MARKERS
        # ====================================================

        chart_portfolios = {

            "Minimum Risk": (
                min_risk_weights,
                "#1565C0",
                "circle"
            ),

            "Maximum Sharpe": (
                max_sharpe_weights,
                "#EF6C00",
                "star"
            ),

            "Optimal Portfolio": (
                optimal_weights,
                "#8E24AA",
                "diamond"
            ),

            "Maximum Return": (
                max_return_weights,
                "#D32F2F",
                "triangle-up"
            )
        }

        for name, (weights, color, symbol) in (
            chart_portfolios.items()
        ):

            ret, vol, sharpe = (
                portfolio_performance(weights)
            )

            fig.add_trace(go.Scatter(

                x=[vol * 100],

                y=[ret * 100],

                mode="markers",

                name=name,

                marker=dict(

                    size=16,

                    color=color,

                    symbol=symbol,

                    line=dict(
                        color="#FFFFFF",
                        width=1.5
                    )
                ),

                hovertemplate=(
                    f"<b>{name}</b><br>"
                    f"Return: {ret * 100:.2f}%<br>"
                    f"Risk: {vol * 100:.2f}%<br>"
                    f"Sharpe Ratio: {sharpe:.3f}"
                    "<extra></extra>"
                )
            ))

        # Target return reference line

        fig.add_hline(

            y=target_return * 100,

            line_dash="dot",

            line_color="#8E24AA",

            line_width=1,

            opacity=0.6
        )

        # ====================================================
        # HIGH-CONTRAST CHART FORMATTING
        # ====================================================

        fig.update_layout(

            template="plotly_white",

            title=dict(

                text="Banking Portfolio Efficient Frontier",

                x=0.5,

                font=dict(
                    family="Arial",
                    size=23,
                    color="#111827"
                )
            ),

            paper_bgcolor="#FFFFFF",

            plot_bgcolor="#F4F4F4",

            font=dict(
                family="Arial",
                size=14,
                color="#111827"
            ),

            xaxis=dict(

                title=dict(
                    text="Annualized Volatility (%)",
                    font=dict(
                        size=16,
                        color="#111827"
                    )
                ),

                tickfont=dict(
                    size=13,
                    color="#111827"
                ),

                tickformat=".1f",

                ticksuffix="%",

                gridcolor="#D1D5DB",

                showgrid=True,

                linecolor="#374151",

                showline=True,

                zeroline=False,

                autorange=True,

                automargin=True
            ),

            yaxis=dict(

                title=dict(
                    text="Annualized Return (%)",
                    font=dict(
                        size=16,
                        color="#111827"
                    )
                ),

                tickfont=dict(
                    size=13,
                    color="#111827"
                ),

                tickformat=".1f",

                ticksuffix="%",

                gridcolor="#D1D5DB",

                showgrid=True,

                linecolor="#374151",

                showline=True,

                zeroline=False,

                autorange=True,

                automargin=True
            ),

            legend=dict(

                orientation="h",

                x=0.5,

                xanchor="center",

                y=-0.18,

                yanchor="top",

                font=dict(
                    family="Arial",
                    size=13,
                    color="#111827"
                ),

                bgcolor="#FFFFFF"
            ),

            hoverlabel=dict(

                bgcolor="#FFFFFF",

                bordercolor="#374151",

                font=dict(
                    color="#111827",
                    size=13
                )
            ),

            margin=dict(
                l=85,
                r=120,
                t=85,
                b=130
            ),

            height=650,

            hovermode="closest"
        )

        # Disable Streamlit's default chart theme.
        # This prevents light text on the white background.

        st.plotly_chart(
            fig,
            use_container_width=True,
            theme=None
        )

        st.caption(
            "The red dashed curve represents the Efficient "
            "Frontier. The grey dashed curve represents "
            "the inefficient boundary. The purple diamond "
            "represents the minimum-risk portfolio for "
            "the selected target return."
        )

        # ====================================================
        # OUT-OF-SAMPLE PERFORMANCE ANALYSIS
        # ====================================================

        st.divider()

        st.subheader("Out-of-Sample Portfolio Performance")

        test_results = []

        growth = pd.DataFrame(
            index=test_returns.index
        )

        for name, weights in optimized_portfolios.items():

            portfolio_daily = test_returns.dot(
                weights
            )

            cumulative = (
                1 + portfolio_daily
            ).cumprod()

            growth[name] = (
                cumulative * initial_investment
            )

            annual_return = (
                portfolio_daily.mean() * 252
            )

            annual_risk = (
                portfolio_daily.std()
                * np.sqrt(252)
            )

            sharpe = (
                (annual_return - risk_free_rate)
                / annual_risk
                if annual_risk > 0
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

                "Annualized Risk (%)":
                    annual_risk * 100,

                "Sharpe Ratio":
                    sharpe,

                "Maximum Drawdown (%)":
                    drawdown.min() * 100,

                "Final Value (INR)":
                    cumulative.iloc[-1]
                    * initial_investment
            })

        test_df = pd.DataFrame(
            test_results
        ).set_index("Portfolio")

        st.dataframe(
            test_df.round(3),
            use_container_width=True
        )

        # ====================================================
        # INVESTMENT PERFORMANCE CHART
        # ====================================================

        growth = pd.concat([

            pd.DataFrame(

                {
                    name: [initial_investment]
                    for name in growth.columns
                },

                index=[train_returns.index[-1]]
            ),

            growth
        ])

        st.subheader("Investment Growth Comparison")

        fig_growth = go.Figure()

        line_colors = {

            "Equal Weight":
                "#64748B",

            "Minimum Risk":
                "#1565C0",

            "Maximum Sharpe":
                "#EF6C00",

            "Optimal Portfolio":
                "#8E24AA",

            "Maximum Return":
                "#D32F2F"
        }

        for name in growth.columns:

            fig_growth.add_trace(go.Scatter(

                x=growth.index,

                y=growth[name],

                mode="lines",

                name=name,

                line=dict(
                    color=line_colors[name],
                    width=3
                    if name == "Optimal Portfolio"
                    else 2
                )
            ))

        fig_growth.update_layout(

            template="plotly_white",

            title=dict(
                text=(
                    f"Growth of ₹{initial_investment:,}"
                ),
                x=0.5,
                font=dict(
                    color="#111827",
                    size=21
                )
            ),

            paper_bgcolor="#FFFFFF",

            plot_bgcolor="#F4F4F4",

            font=dict(
                family="Arial",
                size=13,
                color="#111827"
            ),

            xaxis=dict(
                title=dict(
                    text="Date",
                    font=dict(color="#111827")
                ),
                tickfont=dict(color="#111827"),
                gridcolor="#D1D5DB",
                automargin=True
            ),

            yaxis=dict(
                title=dict(
                    text="Investment Value (INR)",
                    font=dict(color="#111827")
                ),
                tickfont=dict(color="#111827"),
                gridcolor="#D1D5DB",
                automargin=True
            ),

            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.20,
                yanchor="top",
                font=dict(color="#111827")
            ),

            hoverlabel=dict(
                bgcolor="#FFFFFF",
                font=dict(color="#111827")
            ),

            margin=dict(
                l=85,
                r=50,
                t=80,
                b=120
            ),

            hovermode="x unified",

            height=550
        )

        st.plotly_chart(
            fig_growth,
            use_container_width=True,
            theme=None
        )

        # ====================================================
        # METHODOLOGY AND INTERPRETATION
        # ====================================================

        with st.expander("Portfolio Optimization Methodology"):

            st.markdown("""
            **Minimum Risk Portfolio**

            Minimizes portfolio variance without imposing
            a specific target return.

            **Maximum Sharpe Portfolio**

            Maximizes excess return per unit
            of portfolio volatility.

            **Optimal Portfolio**

            Minimizes portfolio variance while achieving
            the annualized return selected by the user.

            **Maximum Return Portfolio**

            Maximizes expected portfolio return.
            Without a risk constraint, it allocates
            capital to a stock with the highest
            estimated annualized mean return.

            **Efficient Frontier**

            Represents the minimum achievable risk
            for each efficient target return.

            **Monte Carlo Simulation**

            Displays 5,000 randomly generated long-only
            portfolio allocations, coloured according
            to their Sharpe ratios.

            **Equal Weight Portfolio**

            Allocates an equal proportion of capital
            to each selected banking stock.

            **Out-of-Sample Analysis**

            Portfolio weights are estimated using the
            first 70% of historical observations.

            Performance is then evaluated using the
            remaining 30% without re-optimizing weights.
            """)

        # ====================================================
        # DOWNLOAD RESULTS
        # ====================================================

        st.subheader("Download Portfolio Analysis")

        download1, download2 = st.columns(2)

        with download1:

            st.download_button(

                label="Download Portfolio Weights",

                data=allocation.to_csv().encode("utf-8"),

                file_name="Banking_Portfolio_Weights.csv",

                mime="text/csv"
            )

        with download2:

            st.download_button(

                label="Download Portfolio Performance",

                data=test_df.to_csv().encode("utf-8"),

                file_name="Banking_Portfolio_Performance.csv",

                mime="text/csv"
            )

        # ====================================================
        # DATA SOURCE AND ASSUMPTIONS
        # ====================================================

        st.divider()

        st.caption(
            "Source: Yahoo Finance | NSE Banking Stocks. "
            "Portfolio optimization is based on Markowitz "
            "Mean-Variance Portfolio Theory. "
            "Calculations assume long-only investments, "
            "full investment, daily rebalancing and "
            "252 trading days per year. "
            "Transaction costs and taxes are excluded. "
            "Historical performance does not guarantee "
            "future returns. "
            "Developed for educational and research purposes."
        )

    except Exception as e:

        st.error(
            f"Unable to optimize portfolio: {e}"
        )
