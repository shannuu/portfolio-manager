from dataclasses import dataclass

import numpy as np
import pandas as pd

from src.portfolio.data.data_loader import DataLoader
from src.portfolio.data.data_cleaning import data_cleaning
from src.portfolio.data.returns import stocks_returns, market_returns

from src.portfolio.expected_returns.base_model import BaseModel
from src.portfolio.expected_returns.capm import CAPM

from src.portfolio.risk.covariance import calculate_covariance
from src.portfolio.optimization.mpt import MPTResult, mpt


def capm_model(stocks_returns, market_returns, risk_free_rate):
    model = CAPM(market_returns, stocks_returns, market_returns.mean() * 252, risk_free_rate)
    return model.expected_annual_returns()


def base_model(stocks_returns):
    model = BaseModel(stocks_returns)
    return model.expected_annual_returns()


@dataclass
class PortfolioAnalysis:
    model: str
    risk_free_rate: float
    prices: pd.DataFrame
    stock_returns: pd.DataFrame
    market_returns: pd.Series
    expected_annual_returns: pd.Series
    annual_covariance: pd.DataFrame
    tangency_weights: np.ndarray
    gmv_weights: np.ndarray
    gmv_variance: float
    max_sharpe: float
    portfolio_returns: np.ndarray
    portfolio_risks: np.ndarray

    def as_tuple(self):
        """Return the legacy optimizer values in their original order."""
        return (
            self.tangency_weights,
            self.gmv_weights,
            self.gmv_variance,
            self.max_sharpe,
        )


def portfolio_pipeline(
    stock_tickers,
    market_ticker,
    start,
    end,
    model,
    risk_free_rate,
    include_details=False,
):
    """Run the portfolio workflow.

    By default, return the legacy tuple: tangency weights, GMV weights,
    GMV variance, and maximum Sharpe ratio. Set include_details=True to
    return a PortfolioAnalysis object with the intermediate data and random
    portfolio samples needed by the visualization functions.
    """
    total_tickers = stock_tickers + [market_ticker]

    loader = DataLoader(total_tickers, start, end)
    data = loader.load_prices()
    closing_prices = data_cleaning(data)

    stock_returns_ = stocks_returns(closing_prices, stock_tickers)
    market_returns_ = market_returns(closing_prices, market_ticker)

    if model == "capm":
        expected_annual_returns = capm_model(stock_returns_, market_returns_, risk_free_rate)
    elif model == "base":
        expected_annual_returns = base_model(stock_returns_)
    else:
        raise ValueError("model must be either 'base' or 'capm'")

    expected_annual_returns = pd.Series(
        np.asarray(expected_annual_returns),
        index=stock_tickers,
        name="expected_annual_return",
    )
    annual_covariance = calculate_covariance(stock_returns_)

    optimization = mpt(
        stock_tickers,
        expected_annual_returns,
        annual_covariance,
        risk_free_rate,
        return_details=True,
    )

    result = PortfolioAnalysis(
        model=model,
        risk_free_rate=risk_free_rate,
        prices=closing_prices,
        stock_returns=stock_returns_,
        market_returns=market_returns_,
        expected_annual_returns=expected_annual_returns,
        annual_covariance=annual_covariance,
        tangency_weights=optimization.tangency_weights,
        gmv_weights=optimization.gmv_weights,
        gmv_variance=optimization.gmv_variance,
        max_sharpe=optimization.max_sharpe,
        portfolio_returns=optimization.portfolio_returns,
        portfolio_risks=optimization.portfolio_risks,
    )
    return result if include_details else result.as_tuple()
