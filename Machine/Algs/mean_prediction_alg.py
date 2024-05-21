import datetime

import numpy as np
import pandas as pd
from pandas import Timestamp


class MeanPrediction:

  def mean_get(self, day_frame: pd.DataFrame):
    max_mass = [-10 ** 10]
    min_mass = [10 ** 10]
    frame = day_frame.reset_index(drop=True)
    hi = frame['high']
    lo = frame['low']
    cl = frame['close']
    f_time = frame['time']
    time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=2))
    l = len(frame) - 1
    for i in range(l - 1, -1, -1):
      max_mass.append(max(max_mass[-1], hi.iloc[i]))
      min_mass.append(min(min_mass[-1], lo.iloc[i]))
      if i == l - 1:
        max_mass.pop(0)
        min_mass.pop(0)
    max_mass = np.concatenate([np.array([np.nan]), max_mass[::-1]])
    min_mass = np.concatenate([np.array([np.nan]), min_mass[::-1]])
    trade_time = (f_time <= time_not_buy)
    last_trade_index = trade_time[~trade_time].index[0]
    s = 0
    last_close_price = cl.iloc[last_trade_index]
    cl[~trade_time] = last_close_price

    ma_cl = (max_mass - cl)
    cl_mi = (cl - min_mass)
    rez_frame = pd.DataFrame([], columns=['max', 'min', 'prediction'])
    rez_frame['max'] = ma_cl.copy()
    rez_frame['min'] = -cl_mi.copy()
    rez_frame['prediction'] = frame['prediction'].copy()
    # gb = rez_frame.groupby('prediction')
    return rez_frame