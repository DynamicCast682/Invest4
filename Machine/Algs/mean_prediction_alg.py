import datetime

import pandas as pd
from advanced_ta.LorentzianClassification.Classifier import LorentzianClassification, np
from pandas import Timestamp

from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.PVDP import PVDPCPU
from Machine.Algs.first_prediction_alg import PredictionAlgInstruments, AllAlg
from other_vars import selected_one, dayselect, PrintTest, DataBaseInfo

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(message_available=MESSMODE)
le = PrintTest(log_available=LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class MeanPrediction(PredictionAlgInstruments):

  def mean_get(self, day_frame: pd.DataFrame):
    max_mass = [-10 ** 10]
    min_mass = [10 ** 10]
    frame = day_frame.reset_index(drop=True)
    hi = frame['high']
    lo = frame['low']
    cl = frame['close']
    f_time = frame['time']
    time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=2))

    trade_time: pd.Series = (f_time <= time_not_buy)
    not_trade_time: pd.Series = ~trade_time
    last_trade_index = trade_time[not_trade_time].index[0]
    last_close_price = cl.iloc[last_trade_index]

    l = len(frame) - 1
    for i in range(l, -1, -1):
      if not_trade_time.iloc[i]:
        max_mass.append(last_close_price)
        min_mass.append(last_close_price)
      else:
        max_mass.append(max(max_mass[-1], hi.iloc[i]))
        min_mass.append(min(min_mass[-1], lo.iloc[i]))
      if i == l:
        max_mass.pop(0)
        min_mass.pop(0)
    print(len(max_mass), len(cl))

    max_mass = np.concatenate([np.array(max_mass[::-1][1:]), np.array([np.nan])])
    min_mass = np.concatenate([np.array(min_mass[::-1][1:]), np.array([np.nan])])

    cl.iloc[not_trade_time] = np.nan

    ma_cl = (max_mass - cl)
    cl_mi = (cl - min_mass)

    mask = ~np.isnan(ma_cl)
    ma_cl = ma_cl[mask]
    cl_mi = cl_mi[mask]
    prediction = frame['prediction'].copy()[mask]
    # rez_frame = pd.DataFrame([], columns=['max', 'min', 'prediction'])
    # rez_frame['max'] = ma_cl.copy()
    # rez_frame['min'] = -cl_mi.copy()
    # rez_frame['prediction'] = frame['prediction'].copy()
    # gb = rez_frame.groupby('prediction')
    return ma_cl, -cl_mi, prediction

  def __init__(self,
               figi: str,
               figi_frame: pd.DataFrame):
    self.figi = figi
    self.frame = figi_frame
    self.pvdpcpu = PVDPCPU()
    self.ready_to_explore = False

  def check_ready_explore(self, *, explore_size=100, is_last_day_check=True) -> bool:
    self.now_day = dayselect(datetime.datetime.now())
    self.days: pd.Series = self.frame['time'][frame['time'] < self.now_day].apply(lambda x: dayselect(x)).drop_duplicates()
    self.explore_days = self.days.sort_values(ascending=False).iloc[:explore_size]
    self.ready_to_explore = len(self.explore_days) == explore_size
    if is_last_day_check:
      self.ready_to_explore = dayselect(datetime.datetime.now()) == self.explore_days.iloc[0]
    return self.ready_to_explore

  def explore(self, *, days_size=20, explore_size=100):
    if not self.ready_to_explore:
      return
    explored_days = set(selected_one(self.pvdpcpu.load_unique(['last_datetime'])))
    need_days = sorted(set(self.explore_days) - set(explored_days), reverse=True)

    for day in need_days:
      print(f'{day=}')
      moved_frame = self.move_lc_df(self.frame, below_time=day + datetime.timedelta(days=1))
      lc_frame = LorentzianClassification(moved_frame).data
      del moved_frame
      lc_day_frame = self.select_day(lc_frame, day, start_bias=datetime.timedelta(hours=1))
      del lc_frame
      max_series, min_series, prediction_series = self.mean_get(lc_day_frame)
      # if MESSMODE: print(self.figi, day, max_series, min_series, prediction_series)
      if MESSMODE: print('start dump')
      # if MESSMODE: print(f'{max_series[np.isnan(max_series)].index}')
      # if MESSMODE: print(f'{min_series[np.isnan(min_series)].index}')
      # if MESSMODE: print(f'{prediction_series[np.isnan(prediction_series)].index}')
      self.pvdpcpu.dump_mmp(self.figi, day, min_series, max_series, prediction_series)
      if MESSMODE: print('end dump')
      input()

    print('explore end')

  def current(self, *, days_size=20):
    days: pd.Series = self.frame['time'].apply(lambda x: dayselect(x)).drop_duplicates()
    days = days.sort_values(ascending=False).iloc[:days_size]

    l_mn = set(selected_one(self.pvdpcpu.load_unique(['last_datetime'])))
    r_mn = set(days)
    need_days = list(r_mn - l_mn)
    delete_days = list(l_mn - r_mn)

    self.pvdpcpu.delete_days(delete_days)
    for day in need_days:
      day_frame = self.select_day(self.frame, day)
      max_series, min_series, prediction_series = self.mean_get(day_frame)
      self.pvdpcpu.dump_mmp(self.figi, day, max_series, min_series, prediction_series)


if __name__ == '__main__':
  figi = 'bbg006l8g4h1'
  stocks_db_info = DataBaseInfo(*['127.0.0.1', 3306, 'root', 'mysql_pass', 'stocks_candles'], StockDataBase.columns,
                                StockDataBase.types)
  figi_db = StockDataBase(figi, database_info=stocks_db_info)
  frame = pd.DataFrame(figi_db.load(), columns=StockDataBase.columns)
  mp = MeanPrediction(figi, frame)

  print(mp.check_ready_explore(is_last_day_check=False))
  mp.explore()
