# Portfolio Manager

A small Python project for exploring mean-variance portfolio optimization. It downloads adjusted market prices, calculates daily returns, estimates annual expected returns and covariance, then searches for long-only portfolio weights with low variance and high Sharpe ratio.

This repository is an educational starting point. Its optimizer uses randomized sampling, and its outputs depend on the chosen assets, period, data, assumptions, and random samples. They are estimates for exploration, not guarantees of future performance.

## What it does today

The current pipeline supports two expected-return models:

- **Historical mean (`base`)**: average daily return for each stock, multiplied by 252.
- **CAPM (`capm`)**: estimates each stock's beta from covariance with a market return series, then applies the CAPM equation using the annualized market mean and a risk-free rate.

Risk is estimated with the sample covariance of daily stock returns, multiplied by 252. The optimizer draws 10,000 candidate weight vectors from a Dirichlet distribution. Those weights are nonnegative and sum to one, so the current search represents fully invested, long-only portfolios.

It identifies two candidates:

- **Global minimum-variance (GMV)**: the sampled portfolio with the lowest variance.
- **Tangency portfolio**: the sampled portfolio with the highest Sharpe ratio, calculated from the supplied annual risk-free rate.

The reusable optimizer returns `(tangency_weights, gmv_weights, gmv_variance, max_sharpe)`. It does not currently return a plotting object or a full portfolio frontier. The exploratory notebook contains a separate plotting implementation.

## Project layout

```text
portfolio-manager/
├── main.py
├── README.md
├── source.ipynb
├── test.ipynb
└── src/
    └── portfolio/
        ├── data/
        │   ├── data_cleaning.py
        │   ├── data_loader.py
        │   └── returns.py
        ├── expected_returns/
        │   ├── base_model.py
        │   └── capm.py
        ├── optimization/
        │   └── mpt.py
        ├── pipeline/
        │   └── portfolio_pipeline.py
        ├── risk/
        │   └── covariance.py
        └── test/
            ├── test_base.py
            ├── test_data.py
            └── test_mpt.py
```

- `data_loader.py` downloads price data through yfinance.
- `data_cleaning.py` selects the `Close` field from the downloaded data; it does not yet do general cleaning.
- `returns.py` calculates daily percentage returns for stocks and the market.
- `base_model.py` and `capm.py` implement the expected-return models.
- `covariance.py` calculates annualized sample covariance.
- `optimization/mpt.py` samples candidate portfolios and returns GMV and tangency results.
- `portfolio_pipeline.py` connects those steps.
- `main.py` contains a small runnable example.
- `source.ipynb` walks through the project and explains its modules. `test.ipynb` contains the exploratory three-stock analysis. `test1.ipynb` is a local notebook excluded from Git by `.gitignore`.
- `src/portfolio/test/` contains example scripts for individual pieces of the project.

## Requirements

Use Python 3.12 or a compatible Python version. The project currently uses:

- `yfinance` for price downloads
- `pandas` for time-series and tabular data
- `numpy` for portfolio calculations
- `matplotlib` and `seaborn` for exploratory plots in the notebook

Install the dependencies in the active Python environment:

```bash
python -m pip install yfinance pandas numpy matplotlib seaborn
```

There is no dependency lockfile or packaging configuration in the repository at this time.

## Run the example

From the repository root, run:

```bash
python main.py
```

The example in `main.py` uses GOOGL and JPM as stocks, SPY as the market ticker, dates from 2025-11-10 through 2026-11-10, a 4.87% annual risk-free rate, and the historical-mean model. It downloads data at runtime, so an internet connection and access to Yahoo Finance through yfinance are required. The specified end date follows the data provider's date-range convention and is generally treated as exclusive.

`main()` returns the optimizer tuple described above. The command-line entry point prints that tuple. Portfolio weights are returned in the same order as the stock tickers supplied to the pipeline.

To use the pipeline from Python:

```python
from src.portfolio.pipeline.portfolio_pipeline import portfolio_pipeline

stocks = ["GOOGL", "JPM"]
market = "SPY"
start = "2025-11-10"
end = "2026-11-10"
risk_free_rate = 0.0487  # annual rate as a decimal
model = "base"           # or "capm"

result = portfolio_pipeline(
    stock_tickers=stocks,
    market_ticker=market,
    start=start,
    end=end,
    model=model,
    risk_free_rate=risk_free_rate,
)

tangency_weights, gmv_weights, gmv_variance, max_sharpe = result
```

Use the risk-free rate as a decimal annual rate: for example, `0.0487` means 4.87%. The model argument must be `"base"` or `"capm"` in the current implementation.

## Explore the notebooks

Open `source.ipynb` for a guided walkthrough of the project modules and the end-to-end workflow. Open `test.ipynb` for the exploratory example using NEM, CME, and COP with SPY as the market proxy. That notebook examines return correlations and compares portfolio results based on historical-mean and CAPM expected returns. Notebook execution downloads current data for its configured historical date range and reruns the randomized portfolio search, so results can differ from saved outputs.

## Important assumptions and limitations

- Prices are requested with `auto_adjust=True`; the workflow then selects the downloaded `Close` values.
- Daily returns are simple percentage changes. The first missing return is dropped.
- Annualization uses 252 trading days for means and covariance.
- The covariance matrix is a sample covariance estimate; no shrinkage or other adjustment is currently applied.
- Optimization uses a finite random sample of 10,000 portfolios. It is an approximate search and can return different weights on different runs.
- The current weight search is long-only and fully invested. It does not model leverage, short selling, position limits, or transaction costs.
- There is no backtesting engine, out-of-sample validation, or performance guarantee in the current code.
- Historical data and model estimates can be incomplete or change. Check downloaded data and assumptions before relying on results.

## Existing example scripts

The scripts under `src/portfolio/test/` demonstrate the data helpers, historical-mean estimator, and optimizer with GOOGL and JPM. They are small executable examples; the repository does not currently include a configured automated test suite or test-runner setup.

## Roadmap

The original README listed the following ideas. They remain future work and are not implemented by the current pipeline.

### Additional expected-return models

- Historical models such as geometric mean and exponentially weighted moving average (EWMA).
- Asset-pricing models such as Fama-French three-factor and five-factor models, and Carhart.
- Equilibrium models such as Black-Litterman.
- Other forecasts such as factor forecasts and analyst estimates.

### Additional covariance estimators

In addition to the current sample covariance matrix:

- Exponentially weighted covariance.
- Ledoit-Wolf shrinkage covariance.

### Backtesting

Start with a basic backtesting engine that covers:

1. Historical simulation.
2. Separate training and testing periods.
3. Rolling-window backtesting.
4. Look-ahead bias.

Later topics to address:

- Survivorship bias.
- Transaction costs and slippage.
- Overfitting.
- Out-of-sample validation.
- Walk-forward optimization.
