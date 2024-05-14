import numpy as np
import pandas as pd
from advanced_ta import LorentzianClassification
from ta.volatility import AverageTrueRange

import tinkoff_stocks_databases as db
from tinkoff_other_vars import columns
import plotly.graph_objects as go

stocks_info = db.load('stocks_info')
stocks_info_dict = {}
for _ in stocks_info:
  stocks_info_dict[_[0]] = (_[1], _[2])
print(stocks_info_dict)


def analyze(figi):
  lc = LorentzianClassification(pd.DataFrame(db.load(figi, params='limit 13000000'), columns=columns)).data
  kernelEstimate = lc['kernelEstimate'].replace(0.0, np.nan)
  b = lc['plotColor'] == 'red'
  kernelEstimate_red = kernelEstimate.copy()
  kernelEstimate_red[~b] = np.nan
  kernelEstimate_green = kernelEstimate.copy()
  kernelEstimate_green[b] = np.nan
  isNewSellSignal: pd.Series = pd.Series(lc['isNewSellSignal'], dtype=np.int8).replace(0, np.nan) * lc['close']
  isNewBuySignal: pd.Series = pd.Series(lc['isNewBuySignal'], dtype=np.int8).replace(0, np.nan) * lc['close']
  # print(lc)

  # fig = go.Figure(data=[go.Candlestick(x=lc['time'],
  #                                      open=lc['open'],
  #                                      high=lc['high'],
  #                                      low=lc['low'],
  #                                      close=lc['close']
  #                                      ),
  #                       go.Scatter(x=lc['time'],
  #                                  y=kernelEstimate_red,
  #                                  fillcolor='red'),
  #                       go.Scatter(x=lc['time'],
  #                                  y=kernelEstimate_green,
  #                                  fillcolor='green')
  #                       ])

  # # # sell = lc['isNewSellSignal']
  # fig.add_scatter(x=lc['time'],
  #                 y=isNewSellSignal,
  #                 mode='markers',
  #                 marker=dict(color="red", size=12)
  #                 )

  # fig.add_scatter(x=lc['time'],
  #                 y=isNewBuySignal,
  #                 mode='markers',
  #                 marker=dict(color="green", size=12)
  #                 )
  # fig.show()
  # minus = isNewBuySignal.sum()
  # plus = isNewSellSignal.sum()
  # cp = len(isNewBuySignal) - isNewBuySignal.isna().sum()
  # cm = len(isNewSellSignal) - isNewSellSignal.isna().sum()
  # print(plus - minus, cp - cm)
  s = 0
  stocks = 0
  next_sell = 0
  next_buy = 0
  for i in range(len(lc)):
    # new_higher = []
    # for j in higher:
    #   if lc['close'] > higher:
    #     ...
    #   else:
    #     new_higher.append(j)
    # higher = new_higher.copy()
    s += lc['close'].iloc[i] * next_sell
    next_sell = 0
    s -= lc['close'].iloc[i] * next_buy
    next_buy = 0

    if not pd.isna(isNewBuySignal.iloc[i]):
      next_sell += 1
      s -= isNewBuySignal.iloc[i]
    elif not pd.isna(isNewSellSignal.iloc[i]):
      next_buy += 1
      s += isNewSellSignal.iloc[i]


    print(s)

  # for i in range(len(lc)):
  #   if not pd.isna(isNewBuySignal.iloc[i]):
  #     if stocks < 0:
  #       s -= isNewBuySignal.iloc[i] * abs(stocks)
  #       stocks = 0
  #     stocks += 1
  #     s -= isNewBuySignal.iloc[i]
  #   elif not pd.isna(isNewSellSignal.iloc[i]):
  #     if stocks >= 0:
  #       s += isNewSellSignal.iloc[i] * stocks
  #       stocks = 0
  #     stocks -= 1
  #     s += isNewSellSignal.iloc[i]
  #   print(s)
  # if stocks < 0:
  #   s -= lc['close'].iloc[-1] * abs(stocks)
  #   stocks = 0
  # if stocks >= 0:
  #   s += lc['close'].iloc[-1] * stocks
  #   stocks = 0
  #
  # print(f'{s=}')


if __name__ == "__main__":
  analyze("bbg006l8g4h1")