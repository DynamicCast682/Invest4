import datetime
import pickle
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from Machine.advanced_ta.LorentzianClassification.Classifier import LorentzianClassification

from pandas import Timestamp

from DataBasesStruct.databases import DataBases
from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.first_prediction_alg import PredictionAlgInstruments
from Machine.Algs.lc_df import LCDFDB
from other_vars import selected_one, dayselect, PrintTest, DataBaseInfo, MarkTime

import seaborn as sns


class PredictionStaticProfitValStopLoss(PredictionAlgInstruments):

  def bd_spc_good_cpu(self, day_frame):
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

    long_ma_cl = (max_mass - cl)
    long_cl_mi = (cl - min_mass)
    # cl_lcp_diff = last_close_price - cl

    mask = trade_time
    day_frame = day_frame[mask]
    cl = cl[mask].to_numpy().astype(dtype=np.float32)
    hi = hi[mask].to_numpy().astype(dtype=np.float32)
    lo = lo[mask].to_numpy().astype(dtype=np.float32)
    long_ma_cl = long_ma_cl[mask]
    long_cl_mi = long_cl_mi[mask]
    # cl_lcp_diff = cl_lcp_diff[mask]
    prediction = frame['prediction'].copy()[mask]
    trade_time = trade_time[mask]

    # long_start: pd.Series = (prediction == best_pred)
    r = np.arange(0, max_mass[0] - min_mass[0], 0.01)
    m_ = len(r)
    n = len(cl)

    range_array = np.arange(n)
    profit_val_mat = np.repeat(np.array([r]), repeats=n, axis=0).T
    neg_profit_val_mat = np.repeat(np.array([-r]), repeats=n, axis=0).T

    # ma_cl
    # mass = []
    # for i in range(len(mask)):
    #   pred = prediction.iat[i]
    #   for pv_good in r:
    #     first_pv_good_index: int
    #     mass.append([])
    #     for pv_bad in r:
    #       # bool_mass = (lo <= (cl.iat[i] - pv_bad)) & (range_array > i)
    #       # find_first
    #       first_pv_bad_index: int
    #       mass[-1].append(min([first_pv_good_index, first_pv_bad_index]))

    # я ищу group by (pred, pv_)
    # m = 1
    cl_mat = np.repeat([cl], repeats=m_, axis=0)

    long_cl_pv = cl_mat + profit_val_mat
    long_neg_cl_pv = cl_mat + neg_profit_val_mat

    long_cl_pv = long_cl_pv.astype(dtype=np.float32)
    long_neg_cl_pv = long_neg_cl_pv.astype(dtype=np.float32)

    print('start')

    space_size = 12
    split_things = np.linspace(0, m_, space_size + 1).astype(dtype=np.int64)

    index_mat = np.triu(np.ones((n, n), dtype=np.bool_), k=1)

    pred_list = list(range(-8, 9))
    lpl = len(pred_list)
    is_pred_array = np.resize(np.repeat(np.array(pred_list), repeats=m_*n, axis=0), (lpl, m_, n))

    print(is_pred_array)
    input()
    long_pos_index_mat3 = np.repeat([np.ones((m_, n)) * np.nan], repeats=lpl, axis=0)
    long_neg_index_mat3 = np.repeat([np.ones((m_, n)) * np.nan], repeats=lpl, axis=0)

    for split_index in range(space_size):

      bias = split_things[split_index]
      long_cl_pv_splitted = long_cl_pv[bias:split_things[split_index + 1]]
      long_neg_cl_pv_splitted = long_neg_cl_pv[bias:split_things[split_index + 1]]

      this_m = len(long_cl_pv_splitted)

      index_mat3 = np.repeat([index_mat], repeats=this_m, axis=0)

      long_cl_with_pv_mat3 = np.resize(np.repeat(long_cl_pv_splitted, repeats=n, axis=1), (this_m, n, n))
      hi_mat3 = np.repeat([np.repeat([hi], repeats=n, axis=0)], repeats=this_m, axis=0)
      first_index_long_pos = (hi_mat3 >= long_cl_with_pv_mat3) & index_mat3
      del hi_mat3
      del long_cl_with_pv_mat3

      long_neg_cl_with_pv_mat3 = np.resize(np.repeat(long_neg_cl_pv_splitted, repeats=n, axis=1), (this_m, n, n))
      lo_mat3 = np.repeat([np.repeat([hi], repeats=n, axis=0)], repeats=this_m, axis=0)
      first_index_long_neg = (lo_mat3 <= long_neg_cl_with_pv_mat3) & index_mat3
      del lo_mat3
      del long_neg_cl_with_pv_mat3

      del index_mat3

      # соревнуются индексы закрытия pv_good и pv_bad
      # находим индексы и находим минимаотный


      for pred in pred_list:
        print(pred)
        is_pred = prediction == pred

        is_pred_mat3 = np.repeat([np.repeat([is_pred], repeats=n, axis=0).T], repeats=this_m, axis=0)

        filter_long_pos_indexes_mat3 = first_index_long_pos * is_pred_mat3
        pv_axis_bias, cl_axis, more_then_hi_axis = self.mat_index_fill(filter_long_pos_indexes_mat3, pred, bias)
        del filter_long_pos_indexes_mat3
        long_pos_index_mat3[pred + 8, pv_axis_bias, cl_axis] = more_then_hi_axis

        filter_long_neg_indexes_mat3 = first_index_long_neg * is_pred_mat3
        pv_axis_bias, cl_axis, more_then_hi_axis = self.mat_index_fill(filter_long_neg_indexes_mat3, pred, bias)
        del filter_long_neg_indexes_mat3
        long_neg_index_mat3[pred + 8, pv_axis_bias, cl_axis] = more_then_hi_axis

        del is_pred_mat3
        del pv_axis_bias
        del cl_axis
        del more_then_hi_axis


    ...
    # pred, pv, cl
    # long_pos_index_mat3[np.isnan(long_pos_index_mat3) & ]


  def mat_index_fill(self, filter_long_pos_indexes_mat3, pred, bias):
    where_first = np.where(filter_long_pos_indexes_mat3 == True)
    pv_axis = where_first[0]
    cl_axis = where_first[1]
    more_then_hi_axis = where_first[2]
    del where_first

    # zr = np.concatenate([np.array([np.nan]), pv_axis[:-1]])
    # dont_repeat = ~(pv_axis == zr)
    # del zr

    yr = np.concatenate([np.array([np.nan]), cl_axis[:-1]])
    dont_repeat = (~(cl_axis == yr))
    del yr

    pv_axis = pv_axis[dont_repeat]
    cl_axis = cl_axis[dont_repeat]
    more_then_hi_axis = more_then_hi_axis[dont_repeat]
    del dont_repeat

    # zx = np.array([pv_axis, cl_axis, more_then_hi_axis]).T
    # zx_df = pd.DataFrame(zx, columns=['pv_axis', 'cl_axis', 'more_then_hi_axis'])
    # gb_zx = zx_df.groupby(['pv_axis', 'more_then_hi_axis']).count()
    # print(gb_zx)

    # pv_cl_indexes = np.array(gb_zx.index.to_list()).T
    # more_hi_values = gb_zx.values.T[0]
    # # pv cl ...
    # print(pv_cl_indexes)
    # print(more_then_hi_axis)
    # input()
    # if not pv_cl_indexes.size == 0:
    # pred_mat3[pred + 8][pv_cl_indexes[0] + bias, pv_cl_indexes[1]] = pred_mat3[pred + 8][
    #                                                                    pv_cl_indexes[0] + bias, pv_cl_indexes[
    #                                                                      1]] + more_hi_values
    return pv_axis + bias, cl_axis, more_then_hi_axis

    #
    # print(self.first_index_mat3[pred + 8])

  def __init__(self, figi: str):
    self.figi = figi
    self.lc_df_db = LCDFDB(self.figi)

  def explore(self, *, days_size=20, explore_size=100):
    day_frame_dict = self.lc_df_db.load()
    for_val = 30
    for day in list(day_frame_dict.keys())[:for_val]:
      day_frame = day_frame_dict[day]
      mat = self.bd_spc_good_cpu(day_frame)


if __name__ == '__main__':
  figi = 'bbg006l8g4h1'
  mp = PredictionStaticProfitValStopLoss(figi)
  mp.explore()
