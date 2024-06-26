import numpy as np
import pandas as pd
import ta as python_ta

from DataBasesStruct.stocks_database import StockDataBase
from other_vars import DataBaseInfo, selected_one

import plotly

import plotly.graph_objs as go

import plotly.express as px

from plotly.subplots import make_subplots



class ta:
  @classmethod
  def ema(cls, *args, **kwargs):
    return python_ta.wrapper.EMAIndicator(*args, **kwargs).ema_indicator()

  @classmethod
  def sma(cls, *args, **kwargs):
    return python_ta.wrapper.SMAIndicator(*args, **kwargs).sma_indicator()

  @classmethod
  def macd(cls, close):
    src = close
    sma_source = "EMA"
    sma_signal = "EMA"
    show_Hist = True
    fast_length = 12
    slow_length = 26
    signal_length = 9

    if sma_source == "SMA":
      fast_ma = ta.sma(src, fast_length)
      slow_ma = ta.sma(src, slow_length)
    else:
      fast_ma = ta.ema(src, fast_length)
      slow_ma = ta.ema(src, slow_length)

    macd = fast_ma - slow_ma
    if sma_signal == "SMA":
      signal = ta.sma(macd, signal_length)

    else:
      signal = ta.ema(macd, signal_length)


    hist = macd - signal
    rez = show_Hist * hist
    return rez

if __name__ == '__main__':
  figi = 'bbg006l8g4h1'
  stocks_db_info = DataBaseInfo(*['127.0.0.1', 3306, 'root', 'mysql_pass', 'stocks_candles'], StockDataBase.columns,
                                StockDataBase.types)
  db = StockDataBase(figi, database_info=stocks_db_info)

  g = ta.macd(pd.Series(selected_one(db.load(select='close', params='limit 720'))))
  fig = go.Figure([
    go.Bar(
      x=np.arange(len(g)),
      y=g
    )
  ])
  fig.show()