from src.portfolio.pipeline.portfolio_pipeline import portfolio_pipeline

def main():
    stocks = ['MSFT','NVDA','XOM','NEE','JNJ','LLY','JPM','PG','GLD','LMT']
    market = "SPY"
    start = "2021-01-10"
    end = "2026-11-10"
    risk_free_rate = 4.24/100
    model = "capm"

    tangency_portfolio, gmv_portfolio, gmv, max_sharpe = portfolio_pipeline(stocks, market, start, end, model, risk_free_rate)
    return f"tangency_portfolio: {tangency_portfolio}\n gmv_portfolio: {gmv_portfolio} \n gmv:{gmv}\n max_sharpe: {max_sharpe}"

if __name__ == "__main__":
    print(main())