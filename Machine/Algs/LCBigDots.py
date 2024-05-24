import datetime
import pickle

import numpy as np
import pandas as pd
from advanced_ta.LorentzianClassification.Classifier import LorentzianClassification
from pandas import Timestamp

from DataBasesStruct.databases import DataBases
from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.first_prediction_alg import PredictionAlgInstruments
from Machine.Algs.lc_df import LCDFDB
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


class LCBigDotsDB(DataBases):
  columns = ['figi', 'gvap', 'time']
  types = {}

  def __init__(self, figi: str, database_info=None):
    self.figi = figi
    database_info = DataBaseInfo(*['127.0.0.1', 3306, 'root', 'mysql_pass', 'algs_db'],
                                 self.columns,
                                 self.types)
    self.table_name = f'lcbigdots_{figi}'
    super().__init__(table_name=self.table_name, database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
figi varchar(100) not null,
gvap double not null,
time datetime not null
)
''')


class LCBigDotsDBSP(DataBases):
  columns = ['figi', 'prediction', 'profit_val', 'long_gvap', 'short_gvap', 'time']
  types = {}

  def __init__(self, figi: str, database_info=None):
    self.figi = figi
    database_info = DataBaseInfo(*['127.0.0.1', 3306, 'root', 'mysql_pass', 'algs_db'],
                                 self.columns,
                                 self.types)
    super().__init__(table_name='lc_bd_db_sp', database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
figi varchar(100) not null,
prediction int not null,
profit_val float not null,
long_gvap double not null,
short_gvap double not null,
time datetime not null
)
''')


class LCBigDots(PredictionAlgInstruments):
  def __init__(self,
               figi: str,
               figi_frame: pd.DataFrame):
    self.figi = figi
    self.frame = figi_frame
    self.db = LCBigDotsDB(self.figi)

  def check_ready_explore(self, *, explore_size=100, is_last_day_check=True) -> bool:
    self.now_day = dayselect(datetime.datetime.now())
    self.days: pd.Series = self.frame['time'][self.frame['time'] < self.now_day].apply(
      lambda x: dayselect(x)).drop_duplicates()
    self.explore_days = self.days.sort_values(ascending=False).iloc[:explore_size]
    self.ready_to_explore = len(self.explore_days) == explore_size
    if is_last_day_check:
      self.ready_to_explore = dayselect(datetime.datetime.now()) == dayselect(self.frame['time'].max())
    return self.ready_to_explore

  def explore(self, *, days_size=20, explore_size=100):
    if not self.ready_to_explore:
      return

    for day in self.explore_days:
      print(f'{day=}')
      moved_frame = self.move_lc_df(self.frame, below_time=day + datetime.timedelta(days=1))
      lc_frame = LorentzianClassification(moved_frame).data
      del moved_frame
      lc_day_frame = self.select_day(lc_frame, day, start_bias=datetime.timedelta(hours=1))
      del lc_frame
      gvap = self.lc_big_dots(lc_day_frame)
      gvap_low_cpu = self.lc_big_dots_low_cpu(lc_day_frame)
      print(f'GGVVAAPP {gvap} {gvap_low_cpu} {id(gvap)} {id(gvap_low_cpu)}')
      if MESSMODE: print('end day')
      # self.db.dump([[self.figi, gvap, day]])

  def lc_big_dots(self, day_frame):
    # print(day_frame)
    f_time = day_frame['time']

    time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=1))
    trade_time: pd.Series = (f_time <= time_not_buy)
    not_trade_time: pd.Series = ~trade_time
    last_trade_index = trade_time[not_trade_time].index[0]

    AppendRow = pd.DataFrame([day_frame.iloc[last_trade_index]], columns=day_frame.columns)

    day_frame = day_frame[trade_time]
    f_time = f_time[trade_time]

    LastBuyIndex = day_frame['isNewBuySignal'][day_frame['isNewBuySignal']].index[-1]
    LastSellIndex = day_frame['isNewSellSignal'][day_frame['isNewSellSignal']].index[-1]
    LastAction = LastBuyIndex < LastSellIndex

    # True - Buy | False - Sell
    day_frame = pd.concat([day_frame, AppendRow]).reset_index(drop=True)
    # day_frame['isNewBuySignal'] = pd.concat([day_frame['isNewBuySignal'], pd.Series([LastAction])])
    # day_frame['isNewSellSignal'] = pd.concat([day_frame['isNewSellSignal'], pd.Series([not LastAction])])

    day_frame['isNewBuySignal'].iat[-1] = LastAction
    day_frame['isNewSellSignal'].iat[-1] = not LastAction

    isNewBuySignalInt = pd.Series(day_frame['isNewBuySignal'], dtype=np.int32)
    isNewSellSignalInt = pd.Series(day_frame['isNewSellSignal'], dtype=np.int32)

    isNewBuySignal = isNewBuySignalInt * day_frame['close']
    isNewSellSignal = isNewSellSignalInt * day_frame['close']

    # print(isNewSellSignal.to_numpy().tolist())
    # print(isNewBuySignal.to_numpy().tolist())

    Signal = isNewBuySignal + isNewSellSignal
    Mask: pd.Series = Signal != 0

    BuyMask = isNewBuySignalInt[Mask]
    ResetBuyIndex = BuyMask.reset_index(drop=True)

    BuySplit = pd.Series(np.split(ResetBuyIndex.to_numpy(), ResetBuyIndex[ResetBuyIndex == 0].index.to_numpy() + 1))
    BuyRanges = BuySplit.map(lambda x: x * (np.arange(len(x)) + 1))
    BuySignalBoolMask = np.concatenate(BuyRanges)

    SellMask = isNewSellSignalInt[Mask]
    ResetSellIndex = SellMask.reset_index(drop=True)

    SellSplit = pd.Series(np.split(ResetSellIndex.to_numpy(), ResetSellIndex[ResetSellIndex == 0].index.to_numpy() + 1))
    SellRanges = SellSplit.map(lambda x: x * (np.arange(len(x)) + 1))
    SellSignalBoolMask = np.concatenate(SellRanges)
    SellSignalBoolMask = -SellSignalBoolMask

    BuyPrice = isNewBuySignal[Mask].reset_index(drop=True)
    SellPrice = isNewSellSignal[Mask].reset_index(drop=True)

    UnionPrice = BuyPrice + SellPrice
    DiffUnionPrice = UnionPrice.diff()
    ResultDiff = DiffUnionPrice.iloc[1:] * (SellSignalBoolMask + BuySignalBoolMask)[:-1]
    return ResultDiff.sum()

  def lc_big_dots_low_cpu(self, day_frame):
    f_time = day_frame['time']
    cl = day_frame['close']
    time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=1))
    trade_time: pd.Series = (f_time <= time_not_buy)
    not_trade_time: pd.Series = ~trade_time
    last_trade_index = trade_time[not_trade_time].index[0]
    last_close_price = cl.iat[last_trade_index]

    isNewBuySignalInt = pd.Series(day_frame['isNewBuySignal'], dtype=np.int32)
    isNewSellSignalInt = pd.Series(day_frame['isNewSellSignal'], dtype=np.int32)

    isNewBuySignal = isNewBuySignalInt.replace(0, np.nan) * day_frame['close']
    isNewSellSignal = isNewSellSignalInt.replace(0, np.nan) * day_frame['close']

    now_index = 0
    mass = []
    pos = None
    s = 0
    while now_index < last_trade_index:
      buy = isNewBuySignal.iat[now_index]
      sell = isNewSellSignal.iat[now_index]
      now_cl = cl.iat[now_index]
      if not np.isnan(buy):
        if pos is None:
          pos = 'buy'
          mass.append(buy)
        elif pos == 'buy':
          mass.append(buy)
        elif pos == 'sell':
          pos = 'buy'
          s += (np.array(mass) - buy).sum()
          mass.clear()
          mass.append(buy)
      elif not np.isnan(sell):
        if pos is None:
          pos = 'sell'
          mass.append(sell)
        elif pos == 'buy':
          pos = 'sell'
          s += (sell - np.array(mass)).sum()
          mass.clear()
          mass.append(sell)
        elif pos == 'sell':
          mass.append(sell)
      now_index += 1
      print(mass)

    if pos == 'sell':
      s += (np.array(mass) - last_close_price).sum()
    elif pos == 'buy':
      s += (last_close_price - np.array(mass)).sum()
    return s


# ---------------------------------------------------------------------------------------------------------

class LCBigDotsStaticProfitVal(PredictionAlgInstruments):
  def check_ready_explore(self,
                          *,
                          explore_size=100,
                          is_last_day_check=True,
                          exclude_now_day_or_last_frame_day=False) -> bool:
    if exclude_now_day_or_last_frame_day:
      self.now_day = dayselect(datetime.datetime.now())
      self.exclude_time = self.now_day
    else:
      self.exclude_time = dayselect(self.frame['time'].max())
    self.days: pd.Series = self.frame['time'][self.frame['time'] < self.exclude_time].apply(
      lambda x: dayselect(x)).drop_duplicates()
    self.explore_days = self.days.sort_values(ascending=False).iloc[:explore_size]
    self.ready_to_explore = len(self.explore_days) == explore_size
    if is_last_day_check:
      self.ready_to_explore = dayselect(datetime.datetime.now()) == dayselect(self.frame['time'].max())
    return self.ready_to_explore

  def explore(self, *, days_size=20, explore_size=100):
    if not self.ready_to_explore:
      return

    for day in self.explore_days:
      print(f'{day=}')
      moved_frame = self.move_lc_df(self.frame, below_time=day + datetime.timedelta(days=1))
      lc_frame = LorentzianClassification(moved_frame).data
      del moved_frame
      lc_day_frame = self.select_day(lc_frame, day, start_bias=datetime.timedelta(hours=1))
      del lc_frame
      # gvap = self.bd_spv(lc_day_frame)
      self.bd_spc_good_cpu(lc_day_frame)
      # gvap_low_cpu = self.lc_big_dots_low_cpu(lc_day_frame)
      # print(f'GGVVAAPP {gvap} {gvap_low_cpu} {id(gvap)} {id(gvap_low_cpu)}')
      if MESSMODE: print('end day')
      # self.db.dump([[self.figi, gvap, day]])

  def __init__(self,
               figi: str,
               figi_frame: pd.DataFrame):
    self.figi = figi
    # self.frame = figi_frame
    # self.sp = LCBigDotsDBSP(self.figi)
    self.lc_df_db = LCDFDB(self.figi)

  def bd_spv(self, day_frame):
    input('STOP')
    day = dayselect(day_frame['time'].iat[0])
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
    cl_lcp_diff = last_close_price - cl

    mask = ~np.isnan(ma_cl)
    ma_cl = ma_cl[mask]
    cl_mi = cl_mi[mask]
    cl_lcp_diff = cl_lcp_diff[mask]
    prediction = frame['prediction'].copy()[mask]
    trade_time = trade_time[mask]

    print((max_mass[0] - min_mass[0]))
    r = np.arange(0, max_mass[0] - min_mass[0], 0.01)
    mass = []
    # print(cl_lcp_diff)
    # input()

    for val in range(-10, 11):
      for profit_val in r:
        trade_long_mass = np.where(prediction == val, np.where(ma_cl >= profit_val, profit_val, cl_lcp_diff), 0)
        trade_short_mass = np.where(prediction == val, np.where(cl_mi >= profit_val, profit_val, cl_lcp_diff), 0)
        long_gvap = trade_long_mass.sum()
        short_gvap = trade_short_mass.sum()
        # mass.append([self.figi, val, profit_val, long_gvap, short_gvap, day])
        print(profit_val, long_gvap, short_gvap)
        self.sp.dump([[self.figi, val, profit_val, long_gvap, short_gvap, day]])
        print('yes dump')

  @classmethod
  def bd_spc_good_cpu(cls, day_frame):
    # pickle.dump(day_frame, file=open('day_frame.dat', 'wb'))
    # cls.display(day_frame)
    # day_frame = cls.day_frame_creator()
    # cls.display(day_frame)
    day = dayselect(day_frame['time'].iat[0])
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

    cl[not_trade_time] = np.nan

    ma_cl = (max_mass - cl)
    cl_mi = (cl - min_mass)
    cl_lcp_diff = last_close_price - cl

    mask = ~np.isnan(ma_cl)
    day_frame = day_frame[mask]
    cl = cl[mask]
    hi = hi[mask]
    lo = lo[mask]
    ma_cl = ma_cl[mask]
    cl_mi = cl_mi[mask]
    cl_lcp_diff = cl_lcp_diff[mask]
    prediction = frame['prediction'].copy()[mask]
    trade_time = trade_time[mask]

    r = np.arange(0, max_mass[0] - min_mass[0], 0.01)
    m = len(r)
    n = len(ma_cl)
    profit_val_mat = np.repeat(np.array([r]), repeats=n, axis=0).T
    ma_cl_mat = np.repeat(np.array([ma_cl]), repeats=m, axis=0)
    last_close_mat = np.repeat(np.array([cl_lcp_diff]), repeats=m, axis=0)

    # print(ma_cl_mat)
    # input()
    ma_cl_profit_yes = ma_cl_mat >= profit_val_mat
    ma_cl_profit_no = ~ma_cl_profit_yes
    available_prediction = np.arange(-8, 9, 1)
    for pred in available_prediction:
      print(pred)
      is_now_pred = prediction == pred # m
      inp_mat = np.repeat(np.array([is_now_pred]), repeats=m, axis=0)
      mat_with_pred_profit_yes = ma_cl_profit_yes * inp_mat
      mat_with_pred_profit_no = ma_cl_profit_no * inp_mat
      price_profit_yes = mat_with_pred_profit_yes * profit_val_mat
      price_profit_no = mat_with_pred_profit_no * last_close_mat
      result_mat = price_profit_yes + price_profit_no
      # print(result_mat)
      result_sum_array = np.sum(result_mat, axis=1)
      result_max_sum = result_sum_array.max()
      print(result_max_sum)
      # res_arr_series = pd.Series(result_sum_array)
      # best_profit_val = r[res_arr_series == result_max_sum][0]
      # winner_point = result_mat[res_arr_series == result_max_sum][0]
      # cls.display(day_frame, join_points=np.where(~np.isnan(winner_point), cl, np.nan), max_mass=max_mass)
      input()
    #
    # for val in range(-10, 11):
    #   for profit_val in r:
    #     trade_long_mass = np.where(prediction == val, np.where(ma_cl >= profit_val, profit_val, cl_lcp_diff))
    #     trade_short_mass = np.where(prediction == val, np.where(cl_mi >= profit_val, profit_val, cl_lcp_diff))
    #     long_gvap = trade_long_mass.sum()
    #     short_gvap = trade_short_mass.sum()
    #     # mass.append([self.figi, val, profit_val, long_gvap, short_gvap, day])
    #     print(profit_val, long_gvap, short_gvap)
    #     self.sp.dump([[self.figi, val, profit_val, long_gvap, short_gvap, day]])
    #     print('yes dump')


if __name__ == '__main__':
  # LCBigDotsStaticProfitVal.bd_spc_good_cpu(pickle.load(open('day_frame.dat', 'rb')))
  # exit()

  # mp = LCBigDots(figi, frame)
  mp = LCBigDotsStaticProfitVal(figi, frame)
  print(mp.check_ready_explore(is_last_day_check=False))
  mp.explore()
