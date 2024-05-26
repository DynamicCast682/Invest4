import datetime
import pickle

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from Machine.advanced_ta.LorentzianClassification.Classifier import LorentzianClassification

from pandas import Timestamp

from DataBasesStruct.databases import DataBases
from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.first_prediction_alg import PredictionAlgInstruments
from Machine.Algs.lc_df import LCDFDB
from other_vars import selected_one, dayselect, PrintTest, DataBaseInfo

import seaborn as sns



class PredictionStaticProfitVal(PredictionAlgInstruments):
  def check_ready_explore(self,
                          *,
                          explore_size=100,
                          is_last_day_check=True,
                          exclude_now_day_or_last_frame_day=False) -> bool:
    # self.rea
    return True

  def one_day_limited_orders(self):
    ...
    # day = dayselect(day_frame['time'].iat[0])
    # # print(f'{day=}')
    # max_mass = [-10 ** 10]
    # min_mass = [10 ** 10]
    # frame = day_frame.reset_index(drop=True)
    # hi = frame['high']
    # lo = frame['low']
    # cl = frame['close'].copy()
    # f_time = frame['time']
    # time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=2))
    #
    # trade_time: pd.Series = (f_time <= time_not_buy)
    # not_trade_time: pd.Series = ~trade_time
    # last_trade_index = trade_time[not_trade_time].index[0]
    # last_close_price = cl.iloc[last_trade_index]
    #
    # l = len(frame) - 1
    # for i in range(l, -1, -1):
    #   if not_trade_time.iloc[i]:
    #     max_mass.append(last_close_price)
    #     min_mass.append(last_close_price)
    #   else:
    #     max_mass.append(max(max_mass[-1], hi.iloc[i]))
    #     min_mass.append(min(min_mass[-1], lo.iloc[i]))
    #   if i == l:
    #     max_mass.pop(0)
    #     min_mass.pop(0)
    # max_mass = np.concatenate([np.array(max_mass[::-1][1:]), np.array([np.nan])])
    # min_mass = np.concatenate([np.array(min_mass[::-1][1:]), np.array([np.nan])])
    #
    # cl[not_trade_time] = np.nan
    #
    # ma_cl = (max_mass - cl)
    # cl_mi = (cl - min_mass)
    # cl_lcp_diff = last_close_price - cl
    #
    # mask = ~np.isnan(ma_cl)
    # cl = cl[mask]
    # hi = hi[mask]
    # lo = lo[mask]
    # frame = frame[mask]
    # ma_cl = ma_cl[mask]
    # cl_mi = cl_mi[mask]
    # cl_lcp_diff = cl_lcp_diff[mask]
    # prediction: pd.Series = frame['prediction'].copy()[mask]
    # trade_time = trade_time[mask]
  def explore(self, *, days_size=20, explore_size=100):
    day_frame_dict = self.lc_df_db.load()
    columns = ['pred', 'long_sum', 'profit_val']
    mat_mass = []
    # print(list(day_frame_dict.keys())[:1])
    for_val = 30
    for day in list(day_frame_dict.keys())[:for_val]:
      day_frame = day_frame_dict[day]
      mat = self.bd_spc_good_cpu(day_frame)
      # ind = -1
      # pred = mat[ind][0]
      # rez_sum = mat[ind][1]
      # profit_val = mat[ind][2]
      # ss = self.pp_run(day_frame, pred, profit_val)
      # print(pred, profit_val, rez_sum, ss)
      # input()
      mat_mass.append(mat)

      # pred, long_result_sum_array, profit_val_array
    ready_frame = pd.DataFrame(np.concatenate(mat_mass), columns=columns)
    # print(ready_frame)
    print('----------')
    # ready_frame = ready_frame[ready_frame['long_result_sum_array'] < 0]
    # print(ready_frame[(ready_frame['pred'] == 8) & (ready_frame['long_sum'] > 0)])
    piv = ready_frame.pivot_table(
      index="profit_val",
      columns="pred",
      values="long_sum",
      aggfunc='mean'
    )
    # print(piv.head())
    # sns.heatmap(piv)
    # plt.show()
    print(np.any(np.isnan(ready_frame['long_sum'])))
    gb = ready_frame.groupby(['pred', 'profit_val']).sum()
    gba = gb[gb > 0].sort_values(by='long_sum', ascending=False).reset_index()
    # print(gba.reset_index())
    print(gba)
    gbfi = gba.iloc[0]
    best_pred = gbfi['pred']
    best_profit_val = gbfi['profit_val']
    best_long_sum = gbfi['long_sum']
    pplsm = []
    # ppssm = []
    for day in list(day_frame_dict.keys())[:for_val]:
      day_frame = day_frame_dict[day]
      # ppls, ppss = self.pp_run(day_frame, best_pred, best_profit_val)
      long_open_positions = self.at_the_same_time_long_trade(day_frame, best_pred, best_profit_val)
      print(long_open_positions)
      pplsm.append(long_open_positions)
      # ppssm.append(ppss)
    pplsm = np.array(pplsm)
    # ppssm = np.array(ppssm)

    # pplsd = np.abs(pplsm - best_long_sum)
    # lsi =

    # берем самый высокий prediciton берем его сумму
    # и перебераем кол во одновременных акций на рынке пока не найдем самое бизкое к этой сумме

  def at_the_same_time_long_trade(self,
                                  day_frame,
                                  best_pred,
                                  best_profit_val) -> np.ndarray:
    day = dayselect(day_frame['time'].iat[0])
    # print(f'{day=}')
    max_mass = [-10 ** 10]
    min_mass = [10 ** 10]
    frame = day_frame.reset_index(drop=True)
    hi = frame['high']
    lo = frame['low']
    cl = frame['close'].copy()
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
    max_mass = np.concatenate([np.array(max_mass[::-1][1:]), np.array([np.nan])])
    min_mass = np.concatenate([np.array(min_mass[::-1][1:]), np.array([np.nan])])

    cl[not_trade_time] = np.nan

    ma_cl = (max_mass - cl)
    cl_mi = (cl - min_mass)
    cl_lcp_diff = last_close_price - cl

    mask = ~np.isnan(ma_cl)
    cl = cl[mask]
    hi = hi[mask]
    lo = lo[mask]
    frame = frame[mask]
    ma_cl = ma_cl[mask]
    cl_mi = cl_mi[mask]
    cl_lcp_diff = cl_lcp_diff[mask]
    prediction: pd.Series = frame['prediction'].copy()[mask]
    trade_time = trade_time[mask]
    index_range = pd.Series(range(len(frame)))

    long_start: pd.Series = (prediction == best_pred)
    # print(np.where(np.arange(len(frame)) < 121, hi.max(), np.nan))

    delete_in = {}
    listen_cnt = []
    cnt = 0


    lf = len(frame)
    clb_mat = np.repeat([np.where((ma_cl >= best_profit_val) & long_start, cl + best_profit_val, np.nan)], repeats=lf, axis=0).T
    hi_mat = np.repeat([hi], repeats=lf, axis=0)
    index_mat = np.triu(np.ones((lf, lf), dtype=np.bool_), k=1)
    index_bool_mat = (hi_mat >= clb_mat) & index_mat
    # print(clb_mat)
    # print(hi_mat)
    # print(index_bool_mat)
    # index_bool_mat = np.concatenate([index_bool_mat, np.array([np.full(lf, True)]).T], axis=1)

    ranges_mat = np.repeat([np.arange(lf)], repeats=lf, axis=0)
    range_index_mat = ranges_mat * index_bool_mat

    # print(range_index_mat)
    # input()


    ones_indexes = np.where(index_bool_mat == True)
    x_axis = ones_indexes[0]
    xr_axis = np.concatenate([np.array([np.nan]), x_axis[:-1]])
    dont_repeat = ~(x_axis == xr_axis)
    y_axis = ones_indexes[1]
    first_one_index_set: np.ndarray = y_axis[dont_repeat]
    # print(first_one_index_set)
    close_indexes = np.zeros(lf)
    sorted_index = pd.Series(first_one_index_set).value_counts()
    indexes = sorted_index.index
    values = sorted_index.values
    # print(indexes)
    # print(values)

    close_indexes[indexes] = values

    open_indexes: np.ndarray = long_start.to_numpy()

    # print(open_indexes)
    # print(close_indexes)

    oc_mask = ~((open_indexes == 0) & (close_indexes == 0))

    # self.display(day_frame,
    #              join_points=np.where(long_start, cl, np.nan),
    #              end_points=np.where(close_indexes != 0, cl, np.nan),
    #              max_mass=np.where(np.arange(len(frame)) < 121, hi.max(), np.nan))

    vals = open_indexes[oc_mask] - close_indexes[oc_mask]
    cnt = 0
    for this_val in vals:
      cnt += this_val
      listen_cnt.append(cnt)

    # for i in range(len(frame)):
    #   cnt -= delete_in.get(i, 0)
    #   if long_start.iat[i]:
    #     # pred = best_pred
    #     if ma_cl.iat[i] >= best_profit_val:
    #       long_end_price = cl.iat[i] + best_profit_val
    #     m = ((hi >= long_end_price) & (index_range > i))
    #
    #     if np.all(hi < long_end_price) or np.all(m == False):
    #       ...
    #     else:
    #       close_order_candle_index = m[m].index[0]
    #       delete_in[close_order_candle_index] = delete_in.get(close_order_candle_index, 0) + 1
    #     cnt += 1
    #     listen_cnt.append(cnt)
    return np.array(listen_cnt)

  def __init__(self,
               figi: str
               ):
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
    cl = frame['close'].copy()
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
        trade_short_mass = np.where(prediction == val, np.where(cl_mi >= profit_val, profit_val, -cl_lcp_diff), 0)
        long_gvap = trade_long_mass.sum()
        short_gvap = trade_short_mass.sum()
        # mass.append([self.figi, val, profit_val, long_gvap, short_gvap, day])
        print(profit_val, long_gvap, short_gvap)
        self.sp.dump([[self.figi, val, profit_val, long_gvap, short_gvap, day]])
        print('yes dump')

  def pp_run(self, day_frame, pred, profit_val):
    val = pred
    day = dayselect(day_frame['time'].iat[0])
    max_mass = [-10 ** 10]
    min_mass = [10 ** 10]
    frame = day_frame.reset_index(drop=True)
    hi = frame['high']
    lo = frame['low']
    cl = frame['close'].copy()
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
    ma_cl = ma_cl[mask]
    cl_mi = cl_mi[mask]
    cl_lcp_diff = cl_lcp_diff[mask]
    prediction = frame['prediction'].copy()[mask]
    trade_time = trade_time[mask]
    # print(ma_cl)
    # print(cl_mi)
    print(np.all((ma_cl >= profit_val) == (cl_mi >= profit_val)))
    # print(ma_cl[ma_cl >= profit_val])
    trade_long_mass = np.where(prediction == val, np.where(ma_cl >= profit_val, profit_val, cl_lcp_diff), 0)
    trade_short_mass = np.where(prediction == val, np.where(cl_mi >= profit_val, profit_val, -cl_lcp_diff), 0)
    # print(trade_long_mass)
    # print(trade_short_mass)
    long_gvap = trade_long_mass.sum()
    short_gvap = trade_short_mass.sum()
    # mass.append([self.figi, val, profit_val, long_gvap, short_gvap, day])
    print(id(long_gvap), id(short_gvap))
    return long_gvap, short_gvap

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
    cl = frame['close'].copy()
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
    mass = []
    for pred in available_prediction:
      # print(pred)
      is_now_pred = prediction == pred  # m
      inp_mat = np.repeat(np.array([is_now_pred]), repeats=m, axis=0)
      mat_with_pred_profit_yes = ma_cl_profit_yes * inp_mat
      mat_with_pred_profit_no = ma_cl_profit_no * inp_mat
      price_profit_yes = mat_with_pred_profit_yes * profit_val_mat
      price_profit_no = mat_with_pred_profit_no * last_close_mat
      result_mat = price_profit_yes + price_profit_no

      long_result_sum_array = np.sum(result_mat, axis=1)
      result_max_sum = long_result_sum_array.max()

      res_arr_series = pd.Series(long_result_sum_array)
      best_profit_val = r[res_arr_series == result_max_sum][0]
      mass.append(np.array([np.full(m, pred), long_result_sum_array, r]).T)
      winner_point = result_mat[res_arr_series == result_max_sum][0]
      # cls.display(day_frame, join_points=np.where(~np.isnan(winner_point), cl, np.nan), max_mass=max_mass)
    return np.concatenate(mass)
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
  figi = 'bbg006l8g4h1'
  # mp = LCBigDots(figi, frame)
  mp = PredictionStaticProfitVal(figi)
  # print(mp.check_ready_explore(is_last_day_check=False))
  mp.explore()
