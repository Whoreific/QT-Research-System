import pandas as pd
import requests #used to send requests to websites
from bs4 import BeautifulSoup #helps python examine HTML and extract data from it 
from io import StringIO

def get_sp500_tickers():
    res = requests.get(
        "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies",
        headers={"User-Agent": "Mozilla/5.0"} #tells the website what kind of program is making the request 
    )

    soup = BeautifulSoup(res.content, "html.parser") #res.content is HTML content of the page , parser reads the HTML and works out its structure
    table = soup.find_all("table")[0] #select first table among all the tables on the page 
    df = pd.read_html(StringIO(str(table))) #tells pandas to read the HTML table and convert it into a DataFrame 
    tickers = list(df[0].Symbol)

    return tickers


tickers = get_sp500_tickers()

def get_history(ticker, period_start, period_end, granularity ="1d"):
    import yfinance
    df = yfinance.Ticker(ticker).history(
        start=period_start,
        end=period_end,
        interval=granularity, auto_adjust = True
    ).reset_index()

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

import pytz
from datetime import datetime

period_start = datetime(2020,1,1, tzinfo=pytz.UTC)
period_end = datetime(2020,1,10, tzinfo=pytz.UTC)


for ticker in tickers:
   df = get_history(ticker, period_start, period_end)
   print(ticker, df)
