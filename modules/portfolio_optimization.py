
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
        "and its selected peer banks using risk and return analysis."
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
            tickers, period
        ).copy()

        if prices.empty:

            st.warning("No historical market data available.")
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
            [np.inf, -np.inf], np.nan
        ).dropna().sort_index()

        if (prices <= 0).any().any():

            st.warning("Invalid stock price observations.")
            return

        prices.columns = selected_assets

        returns = prices.pct_change(
            fill_method=None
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
        # PORTFOLIO CONSTRAINTS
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

        # ====================================================
        # MINIMUM RISK PORTFOLIO
        # ====================================================

        min_variance = minimize(
            objective_variance,
            initial_weights,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={
                "maxiter": 1000,
                "ftol": 1e-12
            }
        )

        if not min_variance.success:

            st.error(
                "Minimum risk portfolio optimization failed."
            )

            return

        min_risk_weights = min_variance.x

        # ====================================================
        # MAXIMUM SHARPE RATIO PORTFOLIO
        # ====================================================

        max_sharpe = minimize(
            objective_sharpe,
            initial_weights,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
            options={
                "maxiter": 1000,
                "ftol": 1e-12
            }
        )

        if not max_sharpe.success:

            st.error(
                "Maximum Sharpe portfolio optimization failed."
            )

            return

        max_sharpe_weights = max_sharpe.x

        # ====================================================
        # MAXIMUM RETURN PORTFOLIO
        # ====================================================

        max_return_weights = np.zeros(n)

        max_return_weights[
            np.argmax(mean_returns.values)
        ] = 1.0

        # ====================================================
        # EFFICIENT FRONTIER CALCULATION
        # ====================================================

        frontier_returns = []

        frontier_volatility = []

        frontier_weights = []

        minimum_return = portfolio_performance(
            min_risk_weights
        )[0]

        maximum_return = portfolio_performance(
            max_return_weights
        )[0]

        targets = np.linspace(
            minimum_return,
            maximum_return,
            100
        )

        for target in targets:

            target_constraints = (
                {
                    "type": "eq",
                    "fun": lambda w:
                        np.sum(w) - 1
                },
                {
                    "type": "eq",
                    "fun": lambda w, t=target:
                        np.dot(
                            w,
                            mean_returns.values
                        ) - t
                }
            )

            solution = minimize(
                objective_variance,
                min_risk_weights,
                method="SLSQP",
                bounds=bounds,
                constraints=target_constraints,
                options={
                    "maxiter": 1000,
                    "ftol": 1e-12
                }
            )

            if (
                solution.success
                and abs(solution.x.sum() - 1) < 1e-6
                and abs(
                    np.dot(
                        solution.x,
                        mean_returns.values
                    ) - target
                ) < 1e-6
            ):

                ret, vol, sharpe = (
                    portfolio_performance(solution.x)
                )

                frontier_returns.append(ret * 100)

                frontier_volatility.append(vol * 100)

                frontier_weights.append(
                    solution.x.copy()
                )

        if len(frontier_weights) < 2:

            st.error(
                "Unable to construct the efficient frontier."
            )

            return

     
        # ====================================================
        # OPTIMAL PORTFOLIO - TARGET RETURN METHOD
        # ====================================================

        st.subheader("Portfolio Optimization Objective")

        min_target = float(
            portfolio_performance(min_risk_weights)[0] * 100
        )

        max_target = float(
            mean_returns.max() * 100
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

            optimal_constraints = (

                {
                    "type": "eq",
                    "fun": lambda w: np.sum(w) - 1
                },

                {
                    "type": "eq",
                    "fun": lambda w:
                        np.dot(
                            w,
                            mean_returns.values
                        ) - target_return
                }
            )

            optimal_solution = minimize(
                objective_variance,
                initial_weights,
                method="SLSQP",
                bounds=bounds,
                constraints=optimal_constraints,
                options={
                    "maxiter": 1000,
                    "ftol": 1e-12
                }
            )

            if not optimal_solution.success:

                st.error(
                    "Target return optimization failed."
                )

                return

            optimal_weights = optimal_solution.x

        st.caption(
            "The optimal portfolio minimizes risk "
            "for the selected target return."
        )


        # ====================================================
        # FINAL PORTFOLIOS
        # ====================================================

        optimized_portfolios = {

            "Equal Weight": initial_weights,

            "Minimum Risk": min_risk_weights,

            "Maximum Sharpe": max_sharpe_weights,

            "Optimal Portfolio": optimal_weights,

            "Maximum Return": max_return_weights
        }

        # ====================================================
        # PORTFOLIO ALLOCATION TABLE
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
        # OPTIMAL PORTFOLIO SUMMARY
        # ====================================================

        opt_return, opt_risk, opt_sharpe = (
            portfolio_performance(optimal_weights)
        )

        st.subheader("Optimal Portfolio Summary")

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "Annualized Mean Return",
                f"{opt_return * 100:.2f}%"
            )

        with col2:

            st.metric(
                "Annualized Risk",
                f"{opt_risk * 100:.2f}%"
            )

        with col3:

            st.metric(
                "Sharpe Ratio",
                f"{opt_sharpe:.3f}"
            )

        optimal_allocation = pd.DataFrame({

            "Bank": selected_assets,

            "Weight (%)":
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
        # PORTFOLIO PERFORMANCE COMPARISON
        # ====================================================

        results = []

        for name, weights in optimized_portfolios.items():

            annual_return, volatility, sharpe = (
                portfolio_performance(weights)
            )

            results.append({

                "Portfolio": name,

                "Annualized Mean Return (%)":
                    annual_return * 100,

                "Annualized Risk (%)":
                    volatility * 100,

                "Sharpe Ratio":
                    sharpe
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
        # PORTFOLIO SIMULATION AND EFFICIENT FRONTIER
        # ====================================================

        st.subheader("Efficient Frontier")

        # Generate simulated long-only portfolios.

        rng = np.random.default_rng(42)

        random_weights = rng.dirichlet(
            np.ones(n),
            size=5000
        )

        simulated_returns = (
            random_weights @ mean_returns.values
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
            out=np.full(5000, np.nan),
            where=simulated_volatility > 0
        )

        # ====================================================
        # LOWER MINIMUM-VARIANCE BOUNDARY
        # ====================================================

        lower_returns = []

        lower_volatility = []

        lower_targets = np.linspace(
            mean_returns.min(),
            portfolio_performance(min_risk_weights)[0],
            40
        )

        for target in lower_targets:

            lower_constraints = (

                {
                    "type": "eq",
                    "fun": lambda w: np.sum(w) - 1
                },

                {
                    "type": "eq",
                    "fun": lambda w, t=target:
                        np.dot(
                            w,
                            mean_returns.values
                        ) - t
                }
            )

            solution = minimize(
                objective_variance,
                initial_weights,
                method="SLSQP",
                bounds=bounds,
                constraints=lower_constraints,
                options={
                    "maxiter": 1000,
                    "ftol": 1e-12
                }
            )

            if solution.success:

                ret, vol, _ = portfolio_performance(
                    solution.x
                )

                lower_returns.append(ret * 100)

                lower_volatility.append(vol * 100)

        # ====================================================
        # MAIN FIGURE
        # ====================================================

        fig = go.Figure()

        # Simulated portfolio combinations.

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
                        side="right"
                    ),

                    x=1.04,

                    y=0.5,

                    len=0.90,

                    thickness=18,

                    tickformat=".2f"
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

        # Lower, inefficient boundary.

        fig.add_trace(go.Scatter(

            x=lower_volatility,

            y=lower_returns,

            mode="lines",

            showlegend=False,

            name="Inefficient Boundary",

            line=dict(
                color="#999999",
                width=2,
                dash="dash"
            )
        ))

        # Upper efficient frontier.

        fig.add_trace(go.Scatter(

            x=frontier_volatility,

            y=frontier_returns,

            mode="lines",

            name="Efficient Frontier",

            line=dict(
                color="#D32F2F",
                width=3,
                dash="dash"
            )
        ))

        # ====================================================
        # HIGHLIGHT IMPORTANT PORTFOLIOS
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

                    size=15,

                    color=color,

                    symbol=symbol,

                    line=dict(
                        color="white",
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

        # Target return reference line.

        fig.add_hline(

            y=target_return * 100,

            line_dash="dot",

            line_color="#8E24AA",

            line_width=1,

            opacity=0.6
        )

        # ====================================================
        # CHART FORMATTING
        # ====================================================

        fig.update_layout(

            title=dict(
                text="Banking Portfolio Efficient Frontier",
                x=0.5,
                font=dict(size=20)
            ),

            template="plotly_white",

            paper_bgcolor="#F4F4F4",

            plot_bgcolor="#F4F4F4",

            font=dict(
                family="Arial",
                size=13,
                color="#222222"
            ),

            xaxis=dict(

                title="Annualized Volatility (%)",

                tickformat=".1f",

                ticksuffix="%",

                gridcolor="#D5D5D5",

                zeroline=False,

                automargin=True
            ),

            yaxis=dict(

                title="Annualized Return (%)",

                tickformat=".1f",

                ticksuffix="%",

                gridcolor="#D5D5D5",

                zeroline=False,

                automargin=True
            ),

            legend=dict(

                orientation="h",

                x=0.5,

                xanchor="center",

                y=-0.20,

                yanchor="top",

                font=dict(size=12),

                bgcolor="rgba(0,0,0,0)"
            ),

            margin=dict(
                l=75,
                r=110,
                t=80,
                b=130
            ),

            height=650,

            hovermode="closest"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.caption(
            "The red dashed curve represents the efficient "
            "frontier. The grey dashed curve below the minimum "
            "risk point is the inefficient boundary. "
            "The purple marker identifies the minimum-risk "
            "portfolio for the selected target return."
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

            max_drawdown = drawdown.min()

            cumulative_return = (
                cumulative.iloc[-1] - 1
            )

            final_value = (
                cumulative.iloc[-1]
                * initial_investment
            )

            test_results.append({

                "Portfolio": name,

                "Cumulative Return (%)":
                    cumulative_return * 100,

                "Annualized Mean Return (%)":
                    annual_return * 100,

                "Annualized Risk (%)":
                    annual_volatility * 100,

                "Sharpe Ratio":
                    sharpe,

                "Maximum Drawdown (%)":
                    max_drawdown * 100,

                "Final Value (INR)":
                    final_value
            })

        test_df = pd.DataFrame(
            test_results
        ).set_index("Portfolio")

        st.dataframe(
            test_df.round(3),
            use_container_width=True
        )

        # ====================================================
        # PORTFOLIO GROWTH CHART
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

            "Equal Weight": "#94A3B8",

            "Minimum Risk": "#00BFFF",

            "Maximum Sharpe": "#FFD700",

            "Optimal Portfolio": "#C084FC",

            "Maximum Return": "#FF6347"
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

            title=(
                f"Growth of ₹{initial_investment:,} "
                f"During Testing Period"
            ),

            xaxis_title="Date",

            yaxis_title="Investment Value (INR)",

            template="plotly_dark",

            hovermode="x unified",

            height=500,

            legend=dict(
                orientation="h",
                x=0.5,
                xanchor="center",
                y=-0.20,
                yanchor="top"
            ),

            margin=dict(
                l=75,
                r=50,
                t=80,
                b=120
            )
        )

        st.plotly_chart(
            fig_growth,
            use_container_width=True
        )

        # ====================================================
        # OPTIMIZATION METHODOLOGY
        # ====================================================

        with st.expander(
            "Understanding Portfolio Optimization"
        ):

            st.markdown("""
            **Minimum Risk Portfolio**

            Minimizes portfolio variance without imposing
            a target return.

            **Maximum Sharpe Portfolio**

            Maximizes excess return per unit of
            portfolio volatility.

             **Optimal Portfolio**

            Identifies the minimum-risk portfolio
            for a specified target annualized return.

            Portfolio weights are determined using
            constrained mean-variance optimization
            under Markowitz Portfolio Theory.

            **Maximum Return Portfolio**

            Maximizes estimated portfolio return.
            Without a risk constraint, it allocates the
            portfolio to a highest-return asset.

            **Efficient Frontier**

            Represents portfolios offering minimum
            possible risk for their respective
            target returns.

            **Equal Weight Portfolio**

            Allocates an equal proportion of capital
            to every selected bank.
            """)

        # ====================================================
        # DOWNLOAD RESULTS
        # ====================================================

        st.subheader("Download Optimization Results")

        download1, download2 = st.columns(2)

        with download1:

            st.download_button(

                "Download Portfolio Allocations",

                allocation.to_csv().encode("utf-8"),

                file_name="Banking_Portfolio_Weights.csv",

                mime="text/csv"
            )

        with download2:

            st.download_button(

                "Download Performance Comparison",

                test_df.to_csv().encode("utf-8"),

                file_name="Portfolio_Performance.csv",

                mime="text/csv"
            )

        st.divider()

        st.caption(
            "Source: Yahoo Finance | NSE Banking Stocks. "
            "Portfolio optimization assumes long-only "
            "investments, full investment, daily rebalancing "
            "and 252 trading days per year. "
            "The first 70% of historical observations are "
            "used for optimization and the remaining 30% "
            "for performance testing. "
            "Transaction costs and taxes are excluded. "
            "Developed for academic and research purposes."
        )

    except Exception as e:

        st.error(
            f"Unable to optimize portfolio: {e}"
        )
