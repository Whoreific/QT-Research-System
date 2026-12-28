import pandas as pd
import requests #used to send requests to websites
from bs4 import BeautifulSoup #helps python examine HTML and extract data from it 
from io import StringIO
import yfinance
import pytz
from datetime import datetime
import threading 
from utils import load_pickle,save_pickle
from utils import Alpha

def get_sp500_tickers():
    res = requests.get(
        "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies",
        headers={"User-Agent": "Mozilla/5.0"} #tells the website what kind of program is making the request 
    )

    soup = BeautifulSoup(res.content, "html.parser") #res.content is HTML content of the page , parser reads the HTML and works out its structure
    table = soup.find_all("table")[0] #select first table among all the tables on the page 
    df = pd.read_html(StringIO(str(table)))
    tickers = list(df[0].Symbol)

    return tickers


def get_history(ticker, period_start, period_end, granularity ="1d", tries = 0): 
    try:
        ticker = ticker.replace(".", "-")
        df = yfinance.Ticker(ticker).history(
            start=period_start,
            end=period_end,
            interval=granularity,
            auto_adjust = True
        ).reset_index()
    except Exception as err:
            if tries < 5:
                return get_history(
                    ticker,
                    period_start, 
                    period_end, 
                    granularity="1", 
                    tries = tries + 1
                )
            return pd.DataFrame()
    
    df = df.rename(columns={
        "Date" : "datetime",
        "Open" : "open",
        "High" : "high",
        "Low" : "low",
        "Close" : "close",
        "Volume" : "volume"
    })

    if df.empty:
        return pd.DataFrame()

    df['datetime'] = df['datetime'].dt.tz_convert(pytz.UTC)
    df = df.drop(columns=['Dividends', 'Stock Splits'])
    df = df.set_index('datetime', drop = True)
    return df

def get_histories(tickers, period_starts, period_ends, granularity="1d"): #get histories of multiple tickers in parallel utilizing threading
    dfs = [None] * len(tickers)
    def _helper(i): #download data for only 1 ticker and place it in its place inside the dfs list
        df = get_history(
            tickers[i], 
            period_starts[i],
            period_ends[i],
            granularity
        )
        dfs[i] = df
    threads = [threading.Thread(target = _helper, args=(i,)) for i in range(len(tickers))]

    [thread.start() for thread in threads]
    [thread.join() for thread in threads]

    tickers = [tickers[i] for i in range(len(tickers)) if not dfs[i].empty]
    dfs = [df for df in dfs if not df.empty]

    return tickers,dfs

def get_ticker_dfs(start,end):
    try:
        tickers, ticker_dfs = load_pickle("dataset.obj")
    except Exception as err :
        tickers = get_sp500_tickers()
        starts = [start]*len(tickers)
        ends = [end]*len(tickers)
        tickers,dfs = get_histories(tickers,starts,ends,granularity="1d")
        ticker_dfs = {ticker:df for ticker, df in zip(tickers, dfs)}
        save_pickle("dataset.obj",(tickers,ticker_dfs))
    return tickers, ticker_dfs


period_start = datetime(2010,1,1, tzinfo=pytz.UTC)
period_end = datetime.now(pytz.UTC)

tickers, ticker_dfs = get_ticker_dfs(start = period_start, end =period_end)

testfor = 20
tickers = tickers[:testfor]

alpha = Alpha(insts = tickers, dfs = ticker_dfs, start = period_start, end = period_end)
alpha.run_simulation()

#for ticker in tickers:
#    print(f"Ticker : {ticker}")
#    print(ticker_dfs[ticker])
