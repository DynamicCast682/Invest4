import datetime
from itertools import product

import numpy as np
import pandas as pd
from advanced_ta.LorentzianClassification.Classifier import LorentzianClassification
from pandas import Timestamp

from tinkoff_other_vars import columns, timecast
from tinkoff_stocks_databases import DataBases

some_changes = 1
def prediction_day(frame):
  max_mass = [-10 ** 10]
  min_mass = [10 ** 10]
  hi = frame['high']
  lo = frame['low']
  cl = frame['close']
  f_time = frame['time']
  prediction = frame['prediction']
  time_not_buy = Timestamp(f_time.iloc[-1] - datetime.timedelta(hours=2))
  l = len(frame) - 1
  for i in range(l - 1, -1, -1):
    max_mass.append(max(max_mass[-1], hi.iloc[i]))
    min_mass.append(min(min_mass[-1], lo.iloc[i]))
    if i == l - 1:
      max_mass.pop(0)
      min_mass.pop(0)
  max_mass = np.concatenate([np.array([np.nan]), max_mass[::-1]])
  min_mass = np.concatenate([np.array([np.nan]), min_mass[::-1]])
  first_time_stop_index = (f_time >= time_not_buy)
  s = 0
  # profit_val = 0.01
  ma_cl = (max_mass - cl)
  cl_mi = (cl - min_mass)
  r = np.arange(0, 15, 0.01)
  ma_tr_mass = (-float('inf'), None, None, None)
  for minupval, mindownval in product(range(-10, 11), repeat=2):
    for profit_val in r:
      trade_long_mass = np.where(~first_time_stop_index,
                                 np.where(prediction >= minupval,
                                          np.where(ma_cl >= profit_val, 1, np.where(ma_cl <= -profit_val, -1, 0)),
                                          0),
                                 0
                                 )
      trade_short_mass = np.where(~first_time_stop_index,
                                  np.where(prediction <= mindownval,
                                           np.where(cl_mi >= profit_val, 1, np.where(cl_mi >= -profit_val, -1, 0)), 0),
                                  0
                                  )
      rez = ((trade_long_mass.sum() + trade_short_mass.sum()) * profit_val, minupval, mindownval, profit_val)
      ma_tr_mass = max(ma_tr_mass, rez, key=lambda _: _[0])
    print(ma_tr_mass)
  return ma_tr_mass


db = DataBases("bbg006l8g4h1")
db_f = db.load(params='limit 13000000')
pre_pre_lc = pd.DataFrame(db_f, columns=columns)

db = DataBases("bbg006l8g4h1")
ex_db = DataBases('ex_db')

pre_lc = db.select_unique(pre_pre_lc)

lc = LorentzianClassification(pre_lc).data.sort_values('time')

time_select: pd.DataFrame = lc.loc[:, ['time']]
time_select['days'] = lc['time'].apply(lambda _: _.replace(hour=0, minute=0))
gbd = time_select.groupby('days')['time'].agg(['min', 'max'])


# ex_db.drop_table()
# ex_db.create_ex_db()

klaj = ex_db.load()
if klaj:
  miklaj = min(klaj, key=lambda _: _[4])
else:
  miklaj = timecast('5000-01-01 01:01:01', tzinfo=False)
r_pre_lc = pre_lc.loc[pre_lc['time'] < miklaj]
while not (lc := LorentzianClassification(r_pre_lc).data.sort_values('time')).empty:
  now_day: Timestamp = max(r_pre_lc['time'])
  dt_now_day = now_day.to_pydatetime().replace(minute=0, hour=0, second=0)
  sd = dt_now_day
  ed = dt_now_day + datetime.timedelta(days=1)
  pr = prediction_day(lc[(sd <= lc['time']) & (lc['time'] < ed)])
  print(len(pr))

  # ex_db.dump([*prediction_day(r_pre_lc), dt_now_day])
  klaj = ex_db.load()
  miklaj = min(klaj, key=lambda _: _[4])
  r_pre_lc = pre_lc[pre_lc['time'] < miklaj]
