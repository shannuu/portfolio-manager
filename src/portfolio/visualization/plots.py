import matplotlib.pyplot as plt
import numpy as np


def plot_prices(analysis, ax=None):
    """Plot adjusted closing prices from a PortfolioAnalysis result."""
    if ax is None:
        _, ax = plt.subplots(figsize=(11, 5))
    analysis.prices.plot(ax=ax)
    ax.set(title="Adjusted closing prices", xlabel="Date", ylabel="Price")
    ax.grid(True, alpha=0.25)
    return ax.figure, ax


def plot_returns(analysis, ax=None):
    """Plot cumulative growth of one unit invested using daily returns."""
    if ax is None:
        _, ax = plt.subplots(figsize=(11, 5))
    growth = (1 + analysis.stock_returns).cumprod()
    market_growth = (1 + analysis.market_returns).cumprod()
    growth.plot(ax=ax)
    market_growth.plot(ax=ax, label="Market")
    ax.set(title="Cumulative growth of 1.0", xlabel="Date", ylabel="Growth")
    ax.grid(True, alpha=0.25)
    ax.legend()
    return ax.figure, ax


def plot_correlation(analysis, ax=None):
    """Plot a labeled stock-return correlation matrix."""
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 6))
    correlations = analysis.stock_returns.corr()
    image = ax.imshow(correlations, cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xticks(range(len(correlations.columns)), labels=correlations.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(correlations.index)), labels=correlations.index)
    ax.set_title("Stock return correlation")
    for row in range(len(correlations.index)):
        for col in range(len(correlations.columns)):
            ax.text(col, row, f"{correlations.iloc[row, col]:.2f}", ha="center", va="center")
    ax.figure.colorbar(image, ax=ax, label="Correlation", fraction=0.046, pad=0.04)
    return ax.figure, ax


def plot_expected_returns(analysis, ax=None):
    """Plot the selected model's annual expected return by stock."""
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 5))
    analysis.expected_annual_returns.plot.bar(ax=ax)
    ax.set(title=f"Annual expected returns ({analysis.model})", xlabel="Stock", ylabel="Expected return")
    ax.axhline(analysis.risk_free_rate, color="gray", linestyle="--", label="Risk-free rate")
    ax.legend()
    ax.grid(True, axis="y", alpha=0.25)
    return ax.figure, ax


def plot_portfolios(analysis, ax=None):
    """Plot sampled portfolios and mark the GMV and tangency portfolios."""
    if ax is None:
        _, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(analysis.portfolio_risks, analysis.portfolio_returns, s=10, alpha=0.3, label="Random portfolios")
    tangency_return = np.dot(analysis.tangency_weights, analysis.expected_annual_returns)
    gmv_return = np.dot(analysis.gmv_weights, analysis.expected_annual_returns)
    ax.scatter(
        np.sqrt(analysis.gmv_variance), gmv_return,
        marker="*", s=180, label="GMV",
    )
    tangency_risk = np.sqrt(
        analysis.tangency_weights.T
        @ analysis.annual_covariance.to_numpy()
        @ analysis.tangency_weights
    )
    ax.scatter(tangency_risk, tangency_return, marker="*", s=180, label="Tangency")
    ax.set(title="Sampled portfolios", xlabel="Annualized risk (volatility)", ylabel="Annual expected return")
    ax.grid(True, alpha=0.25)
    ax.legend()
    return ax.figure, ax


def plot_weights(analysis, ax=None):
    """Compare stock weights in the GMV and tangency portfolios."""
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 5))
    positions = np.arange(len(analysis.stock_returns.columns))
    width = 0.38
    ax.bar(positions - width / 2, analysis.gmv_weights, width, label="GMV")
    ax.bar(positions + width / 2, analysis.tangency_weights, width, label="Tangency")
    ax.set_xticks(positions, labels=analysis.stock_returns.columns)
    ax.set(title="Portfolio weights", xlabel="Stock", ylabel="Weight")
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:.0%}"))
    ax.grid(True, axis="y", alpha=0.25)
    ax.legend()
    return ax.figure, ax


def plot_dashboard(analysis, figsize=(12, 13.5)):
    """Create one manager-free overview figure containing five charts."""
    from matplotlib.figure import Figure

    fig = Figure(figsize=figsize)
    grid = fig.add_gridspec(3, 2)
    axes = {
        "returns": fig.add_subplot(grid[0, :]),
        "correlation": fig.add_subplot(grid[1, 0]),
        "expected_returns": fig.add_subplot(grid[1, 1]),
        "portfolios": fig.add_subplot(grid[2, 0]),
        "weights": fig.add_subplot(grid[2, 1]),
    }
    plot_returns(analysis, ax=axes["returns"])
    plot_correlation(analysis, ax=axes["correlation"])
    plot_expected_returns(analysis, ax=axes["expected_returns"])
    plot_portfolios(analysis, ax=axes["portfolios"])
    plot_weights(analysis, ax=axes["weights"])
    fig.suptitle(
        f"Portfolio overview | {analysis.model.upper()} model | "
        f"{analysis.prices.index.min():%Y-%m-%d} to {analysis.prices.index.max():%Y-%m-%d}",
        fontsize=15,
    )
    fig.tight_layout(rect=(0, 0, 1, 0.97))
    return fig, axes
