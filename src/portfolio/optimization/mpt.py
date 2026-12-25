from dataclasses import dataclass

import numpy as np


@dataclass
class MPTResult:
    tangency_weights: np.ndarray
    gmv_weights: np.ndarray
    gmv_variance: float
    max_sharpe: float
    portfolio_returns: np.ndarray
    portfolio_risks: np.ndarray


def mpt(stocks, expected_annual_returns, annual_covariance, risk_free_rate, return_details=False):
    epochs = 10000
    port_returns = []
    port_risk = []

    tangency_portfolio = []
    max_sharpe = 0
    gmv = 1
    gmv_portfolio = []

    for i in range(epochs):
        weights = np.random.dirichlet(np.ones(len(stocks)))
        port_return = np.dot(weights, expected_annual_returns)
        port_returns.append(port_return)
        port_var = weights.T @ annual_covariance @ weights
        port_risk.append(port_var**0.5)
        sharpe = (port_return - risk_free_rate) / (port_var**0.5)
        if sharpe > max_sharpe:
            max_sharpe = sharpe
            tangency_portfolio = weights
        if port_var < gmv:
            gmv = port_var
            gmv_portfolio = weights

    if return_details:
        return MPTResult(
            tangency_weights=np.asarray(tangency_portfolio),
            gmv_weights=np.asarray(gmv_portfolio),
            gmv_variance=float(gmv),
            max_sharpe=float(max_sharpe),
            portfolio_returns=np.asarray(port_returns),
            portfolio_risks=np.asarray(port_risk),
        )

    return tangency_portfolio, gmv_portfolio, gmv, max_sharpe
