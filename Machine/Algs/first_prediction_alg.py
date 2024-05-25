import abc
import datetime
import pickle
from itertools import product

import numpy as np
import pandas as pd
import plotly.graph_objs as go
from Machine.advanced_ta.LorentzianClassification.Classifier import LorentzianClassification
from pandas import Timestamp

from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.lc_df import LCDFDB
from Machine.RemoteComputer.rc_databases import TwiceDb
from other_vars import PrintTest, test_settings, isTestmode, DataBaseInfo
from other_vars import timeisoformat, dayselect, save_timecast

pd.set_option('display.max_columns', None)

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class PredictionAlgInstruments:
  @classmethod
  def get_days(cls, figi_frame) -> pd.Series:
    days: pd.Series = figi_frame['time'].apply(lambda _: _.replace(hour=0, minute=0)).drop_duplicates()
    return days.sort_values(ascending=False)

  @classmethod
  def lc_day_frame_dump(cls, figi, frame):
    day_frame_db = LCDFDB(figi)
    # day_frame_db.clear()
    explored_days = day_frame_db.load().keys()
    all_days = cls.get_days(frame).iloc[1:]
    explore_days = sorted(set(all_days) - set(explored_days), reverse=True)
    for day in explore_days:
      print(f'{day=}')
      moved_frame = cls.move_lc_df(frame, below_time=day + datetime.timedelta(days=1))
      lc_frame = LorentzianClassification(moved_frame).data
      del moved_frame
      lc_day_frame = cls.select_day(lc_frame, day, start_bias=datetime.timedelta(hours=1))
      del lc_frame
      print(f'{(lc_day_frame["prediction"] != 0).sum()}')
      day_frame_db.dump(day, lc_day_frame)


  @classmethod
  def display(cls,
              target,
              join_points=None,
              end_points=None,
              max_mass=None,
              min_mass=None):
    data = [go.Candlestick(x=target['time'],
                           open=target['open'],
                           high=target['high'],
                           low=target['low'],
                           close=target['close']
                           ),

            ]

    # if join_points is not None:
    #   data.append(go.Figure(data=[go.Scatter(
    #     x=target['time'], y=join_points
    #   )]))
    fig = go.Figure(data=data)
    if join_points is not None:
      # p = np.where(target['prediction'] == -8, target['close'], np.nan)
      # this_points = np.where(p != np.nan, join_points, np.nan)
      fig.add_scatter(x=target['time'],
                      y=join_points,
                      mode='markers',
                      marker=dict(color="green", size=8),
                      text=target['prediction'].map(lambda x: str(x))
                      )
      # fig.add_bar(x=target['time'], y=target['prediction'])
      # fig.add_scatter(x=target['time'],
      #                 y=p,
      #                 mode='markers',
      #                 marker=dict(color="red", size=5),
      #
      #                 )
    if end_points is not None:
      fig.add_scatter(x=target['time'],
                      y=end_points,
                      mode='markers',
                      marker=dict(color="red", size=8),
                      text=target['prediction'].map(lambda x: str(x))
                      )
    if max_mass is not None:
      fig.add_trace(go.Scatter(
        x=target['time'],
        y=max_mass,
        mode='lines'
      ))
    fig.show()

  @classmethod
  def day_frame_creator(cls):

    day_frame = pickle.load(open('day_frame.dat', 'rb'))
    candles_cnt = len(day_frame)
    day_frame['close'] = range(candles_cnt)
    day_frame['open'] = day_frame['close'] - 1
    day_frame['high'] = day_frame['close'] + 1
    day_frame['low'] = day_frame['close']
    day_frame['prediction'] = 2
    return day_frame

  @classmethod
  @test_settings(test_mode=True and TESTMODE)
  def move_lc_df(cls,
                 this_df: pd.DataFrame,
                 below_time: datetime.datetime = None,
                 **kwargs) -> pd.DataFrame:
    if below_time is None:
      below_time = this_df['time'].max().to_pydatetime().replace(hour=0, minute=0, second=0)
    if isTestmode(kwargs):
      if below_time.second != 0 or below_time.minute != 0 or below_time.hour != 0:
        raise AssertionError(f'{below_time=}')
      if np.any(this_df['time'] != this_df.sort_values('time')['time']):
        raise AssertionError
    new_df = this_df[this_df['time'] < below_time]
    if isTestmode(kwargs):
      if np.any(new_df['time'].sort_values() != new_df['time']):
        raise Exception("new_df not sort")
      days = new_df['time'].apply(lambda _: _.to_pydatetime().replace(hour=0, minute=0, second=0))
      ass = days == below_time
      if np.any(ass):
        raise Exception(f"Now day in {ass.sum()}")
    return new_df

  @classmethod
  def __one_day_select(cls, this_time: datetime.datetime) -> tuple:
    start_time = this_time.replace(hour=0, minute=0, second=0)
    end_time = start_time + datetime.timedelta(days=1)
    return start_time, end_time

  @classmethod
  @test_settings(**DEFTRUEKWARGS, test_mode=True and TESTMODE)
  def select_day(cls,
                 this_df: pd.DataFrame,
                 select_time: datetime.datetime = None,
                 start_bias: datetime.timedelta = None,
                 **kwargs) -> pd.DataFrame:
    if select_time is None:
      select_time = this_df['time'].max().to_pydatetime()

    start_time, end_time = cls.__one_day_select(select_time)
    if start_bias is not None:
      start_time = start_time + start_bias
    time_series = this_df['time']
    new_df = this_df[(start_time <= time_series) & (time_series < end_time)]
    if isTestmode(kwargs):
      max_time = dayselect(new_df['time'].max())
      min_time = dayselect(new_df['time'].min())
      assert max_time == min_time
    return new_df.reset_index(drop=True)

  @test_settings(test_mode=True and TESTMODE)
  def load_min(self,
               ex_db,
               figi_frame,
               **kwargs):
    time_position = ex_db.columns.find('time')
    if isTestmode(kwargs):
      assert time_position != -1
    select_min = ex_db.load(params='order by time asc limit 1')
    if not select_min:
      return figi_frame['time'].max().to_pydatetime().replace(second=0, minute=0, hour=0) + datetime.timedelta(days=1)
    select_min = select_min[0]
    if isTestmode(kwargs):
      select_all = pd.DataFrame(ex_db.load(), columns=ex_db.columns)
      assert save_timecast(select_all['time'].min()) == save_timecast(
        select_min[time_position]), f"{select_all['time'].min()} == {select_min[5]}"
    return select_min[time_position]

  @classmethod
  @test_settings(message_available=True and MESSMODE, test_mode=True and TESTMODE)
  def prediction_day(cls, frame: pd.DataFrame, **kwargs) -> dict:
    input("OLD PREDICTION DAY")
    max_mass = [-10 ** 10]
    min_mass = [10 ** 10]
    frame = frame.reset_index(drop=True)
    hi = frame['high']
    lo = frame['low']
    cl = frame['close']
    f_time = frame['time']
    prediction: pd.Series = frame['prediction']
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
    if isTestmode(kwargs):
      # assert type(last_trade_index) is int or type(last_trade_index) is np.int64, f'{type(last_trade_index)=}'
      assert last_trade_index < len(frame), f'{last_trade_index=} {len(frame)=}'
      assert last_trade_index == np.where(~trade_time)[0][0]
      cls.prediction_day_p @ f'{last_trade_index=} {len(frame)=}' @ e
    s = 0
    last_close_price = cl.iloc[last_trade_index]
    ma_cl = (max_mass - cl)
    cl_mi = (cl - min_mass)
    cl_lcp_diff = cl - last_close_price
    r = np.arange(0, 40, 0.01)
    ma_tr_mass = {
      'gvap': -float('inf')
    }
    if isTestmode(kwargs):
      ...
      # cls.prediction_day_p @ trade_time @ e
    for minupval, mindownval in product(list(range(-10, 11))[::-1], repeat=2):
      for profit_val in r:
        rez = {
          'gvap': cls.gvap(trade_time, prediction, ma_cl, cl_mi, cl_lcp_diff,
                           minupval, mindownval, profit_val),
          'minupval': minupval,
          'mindownval': mindownval,
          'profit_val': profit_val,
          'deal_count': cls.deal_count(prediction, minupval, mindownval)
        }
        ma_tr_mass = max([ma_tr_mass, rez], key=lambda _: _['gvap'])
      cls.prediction_day_p @ ma_tr_mass @ e
    return ma_tr_mass

  @classmethod
  def deal_count(cls, prediction, minupval, mindownval) -> int:
    muvc = (prediction >= minupval).sum()
    mdvc = (prediction <= mindownval).sum()
    return muvc + mdvc

  @classmethod
  def gvap(cls,
           trade_time, prediction, ma_cl, cl_mi, cl_lcp_diff,
           minupval, mindownval, profit_val):
    trade_long_mass = np.where(trade_time,
                               np.where(prediction >= minupval,
                                        np.where(ma_cl >= profit_val, profit_val, cl_lcp_diff),
                                        0),
                               0
                               )
    trade_short_mass = np.where(trade_time,
                                np.where(prediction <= mindownval,
                                         np.where(cl_mi >= profit_val, profit_val, cl_lcp_diff),
                                         0),
                                0
                                )
    return trade_long_mass.sum() + trade_short_mass.sum()

  # def __init__(self, figi_frame: pd.DataFrame, ex_db: FirstPredictionAlgDB):
  #   self.ex_db = ex_db
  #   self.figi_frame = figi_frame

  @test_settings(test_mode=True and TESTMODE)
  def day_see(self, select_time=None, **kwargs) -> list:
    this_lc = self.move_lc_df(below_time=None if select_time is None else select_time + datetime.timedelta(days=1))
    selected_day = self.select_day(this_lc, select_time=select_time)
    prediction_count = (selected_day['prediction'] != 0).sum()
    if isTestmode(kwargs):
      assert prediction_count != 0, f'{prediction_count=} != 0 \n{this_lc=}'
    sl = self.prediction_day(selected_day)
    rez = [
      sl['gvap'],
      sl['minupval'],
      sl['mindownval'],
      sl['profit_val'],
      prediction_count,
      timeisoformat(dayselect(selected_day['time'].iloc[0])),
      sl['deal_count'],
    ]
    return rez

  def main_motion(self):

    p = PrintTest()
    start_time = pai.load_min()
    main_df = pai.move_lc_df(self.pre_lc.sort_values('time'), below_time=start_time)
    this_lc = LorentzianClassification(main_df).data
    while True:
      selected_day = PredictionAlgInstruments.select_day(this_lc)
      p @ f'{len(this_lc)=}' @ e
      prediction_count = (selected_day['prediction'] != 0).sum()
      assert prediction_count != 0, f'{prediction_count=} != 0 \n{this_lc=}'
      result = pai.prediction_day(selected_day)
      p @ f'{result=}' @ e
      ex_db.dump([[*result, prediction_count, ]])
      tmp_load = ex_db.load()
      p @ f'{tmp_load=}' @ e
      assert len(set(tmp_load))
      main_df = pai.move_lc_df(main_df)
      this_lc = LorentzianClassification(main_df).data


# class FirstPredictionAlg:
#   @test_settings(test_mode=True and TESTMODE)
#   def __init__(self, pre_pre_lc, **kwargs):
#     pre_lc = StockDataBase.select_unique(pre_pre_lc)
#     if isTestmode(kwargs):
#       StockDataBase.check_unique()
#     lc = LorentzianClassification(pre_lc).data.sort_values('time')

if __name__ == '__main__':
  figi = 'bbg006l8g4h1'
  stocks_db_info = DataBaseInfo(*['127.0.0.1', 3306, 'root', 'mysql_pass', 'stocks_candles'], StockDataBase.columns,
                                StockDataBase.types)
  figi_db = StockDataBase(figi, database_info=stocks_db_info)
  frame = pd.DataFrame(figi_db.load(), columns=StockDataBase.columns)
  PredictionAlgInstruments.lc_day_frame_dump(figi, frame)

class AllAlg(abc.ABC):
  @abc.abstractmethod
  def ready_to_compute(self):
    ...


class TwiceDangerAlg(PredictionAlgInstruments, AllAlg):
  @classmethod
  @test_settings(message_available=True and MESSMODE, test_mode=True and TESTMODE)
  def twice_prediction_day(cls, frame: pd.DataFrame, **kwargs) -> list[list]:
    max_mass = [-10 ** 10]
    min_mass = [10 ** 10]
    frame = frame.reset_index(drop=True)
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
    if isTestmode(kwargs):
      # assert type(last_trade_index) is int or type(last_trade_index) is np.int64, f'{type(last_trade_index)=}'
      assert last_trade_index < len(frame), f'{last_trade_index=} {len(frame)=}'
      assert last_trade_index == np.where(~trade_time)[0][0]
      cls.prediction_day_p @ f'{last_trade_index=} {len(frame)=}' @ e
    s = 0
    last_close_price = cl.iloc[last_trade_index]
    ma_cl = (max_mass - cl)
    cl_mi = (cl - min_mass)
    cl_lcp_diff = cl - last_close_price
    r = np.arange(0, max(ma_cl.max(), cl_mi.max()), 0.01)
    mass = []
    for profit_val in r:
      trade_long_mass = np.where(trade_time,
                                 np.where(ma_cl >= profit_val, profit_val, cl_lcp_diff),
                                 0
                                 )
      trade_short_mass = np.where(trade_time,
                                  np.where(cl_mi >= profit_val, profit_val, cl_lcp_diff),
                                  0
                                  )
      gvap = trade_long_mass.sum() + trade_short_mass.sum()
      mass.append([gvap, profit_val, trade_time.sum()])
    return mass

  def __init__(self, figi: str, figi_frame: pd.DataFrame):
    self.figi = figi
    self.twice_db = TwiceDb(figi)
    self.figi_frame = figi_frame

  def twice_danger_alg(self, *, days_size=20):
    days: pd.Series = self.figi_frame['time'].apply(lambda _: _.replace(hour=0, minute=0)).drop_duplicates()
    days = days.sort_values(ascending=False).iloc[:days_size]

    days: list = list(set(days) - set(selected_one(self.twice_db.load(select='time'))))
    for day in days:
      day_frame = self.select_day(self.figi_frame, day)
      mass = self.twice_prediction_day(day_frame)
      self.twice_db.dump(mass)

  def ready_to_compute(self, *, day_size=20) -> bool:
    days: pd.Series = self.figi_frame['time'].apply(lambda _: _.replace(hour=0, minute=0)).drop_duplicates()
    return len(days) >= day_size
