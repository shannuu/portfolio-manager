import argparse

import numpy as np

from src.portfolio.pipeline.portfolio_pipeline import portfolio_pipeline


def main(show_plots=False, include_details=False):
    stocks = ["NEM", "CME", "COP"]
    market = "SPY"
    start = "2020-01-01"
    end = "2023-01-01"
    risk_free_rate = 4.87 / 100
    model = "capm"

    analysis = portfolio_pipeline(
        stocks,
        market,
        start,
        end,
        model,
        risk_free_rate,
        include_details=True,
    )

    if show_plots:
        from src.portfolio.visualization import show_scrollable_dashboard

        show_scrollable_dashboard(analysis)

    if include_details:
        return analysis
    return analysis.as_tuple()


def print_summary(analysis):
    """Print a compact, named summary of the portfolio analysis."""
    tickers = list(analysis.stock_returns.columns)

    def portfolio_return(weights):
        if len(weights) != len(tickers):
            return None
        return float(np.dot(weights, analysis.expected_annual_returns.to_numpy()))

    def portfolio_risk(weights):
        if len(weights) != len(tickers):
            return None
        covariance = analysis.annual_covariance.to_numpy()
        return float(np.sqrt(weights.T @ covariance @ weights))

    def print_weights(label, weights):
        print(f"  {label} weights:")
        if len(weights) != len(tickers):
            print("    No eligible portfolio was selected.")
            return
        for ticker, weight in zip(tickers, weights):
            print(f"    {ticker:<8} {weight:>8.2%}")

    print("Portfolio analysis")
    print("=" * 36)
    print(f"Model:          {analysis.model.upper()}")
    print(f"Period:         {analysis.prices.index.min():%Y-%m-%d} to {analysis.prices.index.max():%Y-%m-%d}")
    print(f"Risk-free rate: {analysis.risk_free_rate:.2%}")
    print("\nExpected annual returns:")
    for ticker, value in analysis.expected_annual_returns.items():
        print(f"  {ticker:<8} {value:>8.2%}")

    tangency_return = portfolio_return(analysis.tangency_weights)
    tangency_risk = portfolio_risk(analysis.tangency_weights)
    print("\nTangency portfolio (highest sampled Sharpe ratio)")
    if tangency_return is None:
        print("  No eligible portfolio was selected.")
    else:
        print(f"  Expected return: {tangency_return:.2%}")
        print(f"  Annualized risk: {tangency_risk:.2%}")
        print(f"  Sharpe ratio:    {analysis.max_sharpe:.3f}")
        print_weights("Tangency", analysis.tangency_weights)

    gmv_return = portfolio_return(analysis.gmv_weights)
    gmv_risk = portfolio_risk(analysis.gmv_weights)
    print("\nGlobal minimum-variance portfolio")
    if gmv_return is None:
        print("  No eligible portfolio was selected.")
    else:
        print(f"  Expected return: {gmv_return:.2%}")
        print(f"  Annualized risk: {gmv_risk:.2%}")
        print_weights("GMV", analysis.gmv_weights)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run the portfolio manager example.")
    parser.add_argument("--plots", action="store_true", help="open the scrollable portfolio dashboard")
    args = parser.parse_args()
    result = main(show_plots=args.plots, include_details=True)
    print_summary(result)
