# Portfolio Manager

A small Python project for exploring mean-variance portfolio optimization. It downloads adjusted market prices, calculates returns, estimates expected returns and covariance, and samples long-only portfolio weights. The pipeline can return the optimizer results for scripts or detailed intermediate data for visualizations.

This is an educational project. Estimates depend on the assets, sample period, data, assumptions, and random portfolio samples; they do not guarantee future results.

## Current workflow

The reusable workflow is implemented in `src/portfolio/pipeline/portfolio_pipeline.py`:

```text
stock tickers + market ticker + dates
                 |
             DataLoader
                 |
        select adjusted Close prices
                 |
   stock returns + market returns
                 |
   expected-return model (base or capm)
                 |
       annual covariance estimate
                 |
      10,000 sampled portfolios
                 |
  GMV and maximum-Sharpe portfolios
```

In order, the pipeline downloads prices, selects the `Close` price table, calculates daily stock and market returns, estimates annual stock returns, calculates annual covariance, then calls the optimizer. The supported model names are `"base"` and `"capm"`.

### Expected-return models

- **Historical mean (`base`)**: each stock's average daily return multiplied by 252.
- **CAPM (`capm`)**: estimates beta as stock-market covariance divided by market variance, then calculates the CAPM return using the annualized market mean and supplied risk-free rate.

### Risk and optimization

The project estimates annual risk with the sample covariance of daily stock returns multiplied by 252. The optimizer draws 10,000 weight vectors from a Dirichlet distribution. The weights are nonnegative and sum to one, so portfolios are fully invested and long-only.

It keeps two sampled candidates:

- **GMV**: the candidate with the lowest variance.
- **Tangency**: the candidate with the highest Sharpe ratio relative to the supplied annual risk-free rate.

The random search is approximate. Results can change between runs because there is no fixed random seed.

## Project layout

```text
portfolio-manager/
|-- main.py
|-- README.md
|-- source.ipynb
|-- test.ipynb
`-- src/
    `-- portfolio/
        |-- data/
        |   |-- data_cleaning.py
        |   |-- data_loader.py
        |   `-- returns.py
        |-- expected_returns/
        |   |-- base_model.py
        |   `-- capm.py
        |-- optimization/
        |   `-- mpt.py
        |-- pipeline/
        |   `-- portfolio_pipeline.py
        |-- risk/
        |   `-- covariance.py
        |-- test/
        |   |-- test_base.py
        |   |-- test_data.py
        |   `-- test_mpt.py
        `-- visualization/
            |-- __init__.py
            |-- plots.py
            `-- window.py
```

- `data/data_loader.py` downloads prices with yfinance.
- `data/data_cleaning.py` selects the `Close` field; it does not perform broader cleaning.
- `data/returns.py` calculates simple daily percentage returns.
- `expected_returns/` contains the historical-mean and CAPM models.
- `risk/covariance.py` calculates annualized sample covariance.
- `optimization/mpt.py` samples candidate portfolios and returns GMV and tangency results.
- `pipeline/portfolio_pipeline.py` connects the data, expected-return, risk, and optimization steps.
- `visualization/plots.py` contains the individual chart functions and the dashboard figure.
- `visualization/window.py` embeds the dashboard in a scrollable desktop window.
- `main.py` contains the example configuration and a formatted terminal summary.
- `source.ipynb` is the guided project walkthrough. `test.ipynb` is the exploratory three-stock analysis.
- `src/portfolio/test/` contains executable examples; these are not automated tests.

## Requirements and setup

Use Python 3.12 or a compatible version. Install the dependencies in the active environment:

```bash
python -m pip install yfinance pandas numpy matplotlib seaborn
```

`tkinter` is also needed for the scrollable desktop dashboard. It is included with many standard Python installations; if it is missing, the command-line analysis still works, but the dashboard cannot open. This repository does not currently include a dependency lockfile or packaging configuration.

## Run the example

From the repository root:

```bash
python main.py
```

The example uses NEM, CME, and COP as stocks, SPY as the market proxy, dates from 2020-01-01 through 2023-01-01, a 4.87% annual risk-free rate, and the CAPM model. Prices are downloaded at runtime, so an internet connection and access to Yahoo Finance through yfinance are required. The end date follows yfinance's date-range convention and is generally exclusive.

The terminal prints the model, actual data date range, expected annual returns, then each selected portfolio's expected return, annualized risk, Sharpe ratio where applicable, and weights labeled by ticker.

## Pipeline return values

The pipeline preserves its original tuple return by default:

```python
from src.portfolio.pipeline.portfolio_pipeline import portfolio_pipeline

result = portfolio_pipeline(
    stock_tickers=["NEM", "CME", "COP"],
    market_ticker="SPY",
    start="2020-01-01",
    end="2023-01-01",
    model="capm",
    risk_free_rate=0.0487,
)

tangency_weights, gmv_weights, gmv_variance, max_sharpe = result
```

Set `include_details=True` when the intermediate data or portfolio samples are needed:

```python
analysis = portfolio_pipeline(
    stock_tickers=["NEM", "CME", "COP"],
    market_ticker="SPY",
    start="2020-01-01",
    end="2023-01-01",
    model="capm",
    risk_free_rate=0.0487,
    include_details=True,
)

print(analysis.expected_annual_returns)
print(analysis.annual_covariance)
print(analysis.tangency_weights)
```

The returned `PortfolioAnalysis` object contains `model`, `risk_free_rate`, `prices`, `stock_returns`, `market_returns`, `expected_annual_returns`, `annual_covariance`, `tangency_weights`, `gmv_weights`, `gmv_variance`, `max_sharpe`, `portfolio_returns`, and `portfolio_risks`. The two sample arrays contain the returns and risks for the 10,000 portfolios generated in that run. `analysis.as_tuple()` gives the original four optimizer values.

The risk-free rate is an annual decimal: `0.0487` means 4.87%. Weights are ordered to match the `stock_tickers` argument.

## Visualizations

Run the example with a scrollable dashboard:

```bash
python main.py --plots
```

The dashboard has five charts: cumulative growth across the full top row, followed by correlation, expected returns, sampled portfolio risk versus return, and GMV/tangency weights. It opens in one resizable window with a vertical scrollbar and mouse-wheel support. Close the window or press Escape to return to the terminal. The terminal summary prints after the dashboard closes.

For notebook or custom use, the plotting functions accept a `PortfolioAnalysis` object. `plot_dashboard(analysis)` returns a Matplotlib figure and axes mapping. `show_scrollable_dashboard(analysis)` opens the desktop window. Individual functions are also available: `plot_returns`, `plot_correlation`, `plot_expected_returns`, `plot_portfolios`, and `plot_weights`. `plot_prices` remains available for a separate adjusted-price chart but is not included in the dashboard.

## Notebooks

Open `source.ipynb` for an explained walk-through of the project modules and portfolio workflow. Open `test.ipynb` for the exploratory example using NEM, CME, and COP with SPY. Both notebooks download data and rerun random portfolio sampling when executed, so new results may differ from saved outputs.

## Assumptions and limitations

- Prices are downloaded with `auto_adjust=True`; the workflow selects the resulting `Close` field.
- Returns are simple daily percentage changes. The initial missing return is dropped.
- Annualization uses 252 trading days for means and covariance.
- Covariance uses the sample estimator; there is no shrinkage or other adjustment.
- Portfolio selection uses 10,000 random samples and can vary between runs.
- The search is long-only and fully invested. It does not model leverage, short selling, position limits, or transaction costs.
- There is no backtesting engine or out-of-sample validation in the current implementation.
- Data downloads and model estimates can be incomplete or change. Review inputs and assumptions before relying on results.

## Example scripts

Files under `src/portfolio/test/` run small module examples using live yfinance data. They do not currently contain assertions or a configured automated test runner, so they should not be treated as a test suite.

## Roadmap

The following items were in the original README and remain future work; they are not implemented in the current pipeline.

### Additional expected-return models

- Historical models such as geometric mean and exponentially weighted moving average (EWMA).
- Asset-pricing models such as Fama-French three-factor and five-factor models, and Carhart.
- Equilibrium models such as Black-Litterman.
- Other forecasts such as factor forecasts and analyst estimates.

### Additional covariance estimators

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
