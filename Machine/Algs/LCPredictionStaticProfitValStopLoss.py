import datetime
import math
import pickle
import sys

import matplotlib.pyplot as plt
import cupy as np
import pandas as pd

from DataBasesStruct.FastDb import fastdb
from Machine.advanced_ta.LorentzianClassification.Classifier import LorentzianClassification

from pandas import Timestamp

from DataBasesStruct.databases import DataBases
from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.first_prediction_alg import PredictionAlgInstruments
from Machine.Algs.lc_df import LCDFDB
from other_vars import selected_one, dayselect, PrintTest, DataBaseInfo, MarkTime

import seaborn as sns


class PredictionStaticProfitValStopLoss(PredictionAlgInstruments):

  @staticmethod
  def lpnim3(pred_list, prediction, m_, n):
    lpl = len(pred_list)
    is_pred_array = np.resize(np.repeat(np.array(pred_list, dtype=np.int8), repeats=m_ * n, axis=0), (lpl, m_, n))
    prediction_mat_array = np.repeat(np.array([np.repeat(np.array([prediction]), repeats=m_, axis=0)]), repeats=lpl,
                                     axis=0)
    right_pred_mat3 = is_pred_array == prediction_mat_array

    long_pos_index_mat3 = np.repeat(np.array([np.ones((m_, n), dtype=np.uint16) * np.nan]), repeats=lpl, axis=0)
    long_neg_index_mat3 = np.repeat(np.array([np.ones((m_, n), dtype=np.uint16) * np.nan]), repeats=lpl, axis=0)

    long_pos_index_mat3[right_pred_mat3] = np.inf
    long_neg_index_mat3[right_pred_mat3] = np.inf
    return long_pos_index_mat3, long_neg_index_mat3

  # @fastdb('SL_dat/sl_dat1.dat', count=8)
  def index_find(self, profit_val_mat, neg_profit_val_mat, cl, hi, lo, m_, n, r):
    print('index_find yes')
    # lpl = len(pred_list)
    # is_pred_array = np.resize(np.repeat(np.array(pred_list, dtype=np.int8), repeats=m_ * n, axis=0), (lpl, m_, n))
    # prediction_mat_array = np.repeat(np.array([np.repeat(np.array([prediction]), repeats=m_, axis=0)]), repeats=lpl,
    #                                  axis=0)
    # right_pred_mat3 = is_pred_array == prediction_mat_array
    # input(right_pred_mat3)

    # long_pos_index_mat3 = np.repeat(np.array([np.ones((m_, n), dtype=np.uint16) * np.nan]), repeats=lpl, axis=0)
    # long_neg_index_mat3 = np.repeat(np.array([np.ones((m_, n), dtype=np.uint16) * np.nan]), repeats=lpl, axis=0)
    #
    # long_pos_index_mat3[right_pred_mat3] = np.inf
    # long_neg_index_mat3[right_pred_mat3] = np.inf

    long_pos_index_mat3 = np.ones((m_, n), dtype=np.uint16) * np.nan
    long_neg_index_mat3 = np.ones((m_, n), dtype=np.uint16) * np.nan

    cl_mat = np.repeat(np.array([cl]), repeats=m_, axis=0)

    long_cl_pv = cl_mat + profit_val_mat
    long_neg_cl_pv = cl_mat + neg_profit_val_mat

    long_cl_pv = long_cl_pv.astype(dtype=np.float32)
    long_neg_cl_pv = long_neg_cl_pv.astype(dtype=np.float32)
    space_size = 12
    split_things = np.linspace(0, m_, space_size + 1).astype(dtype=np.uint32)

    index_mat = np.triu(np.ones((n, n), dtype=np.bool_), k=1)

    for split_index in range(space_size):
      bias = split_things[split_index]
      long_cl_pv_splitted = long_cl_pv[bias:split_things[split_index + 1]]
      long_neg_cl_pv_splitted = long_neg_cl_pv[bias:split_things[split_index + 1]]

      this_m = len(long_cl_pv_splitted)

      index_mat3 = np.repeat(np.array([index_mat]), repeats=this_m, axis=0)

      long_cl_with_pv_mat3 = np.resize(np.repeat(long_cl_pv_splitted, repeats=n, axis=1), (this_m, n, n))
      # print(cl)
      # input(long_cl_with_pv_mat3)

      # lo_mat3 = np.repeat(np.array([np.repeat(np.array([lo]), repeats=n, axis=0)]), repeats=this_m, axis=0)
      # first_index_long_pos = (long_cl_with_pv_mat3 >= lo_mat3) & index_mat3
      # del lo_mat3

      hi_mat3 = np.repeat(np.array([np.repeat(np.array([hi]), repeats=n, axis=0)]), repeats=this_m, axis=0)
      first_index_long_pos = (hi_mat3 >= long_cl_with_pv_mat3) & index_mat3
      del long_cl_with_pv_mat3
      del hi_mat3

      long_neg_cl_with_pv_mat3 = np.resize(np.repeat(long_neg_cl_pv_splitted, repeats=n, axis=1), (this_m, n, n))
      # hi_mat3 = np.repeat(np.array([np.repeat(np.array([hi]), repeats=n, axis=0)]), repeats=this_m, axis=0)
      lo_mat3 = np.repeat(np.array([np.repeat(np.array([lo]), repeats=n, axis=0)]), repeats=this_m, axis=0)
      first_index_long_neg = (lo_mat3 <= long_neg_cl_with_pv_mat3) & index_mat3
      del lo_mat3
      del long_neg_cl_with_pv_mat3

      del index_mat3

      # соревнуются индексы закрытия pv_good и pv_bad
      # находим индексы и находим минимаотный
      pv_axis_bias, cl_axis, more_then_hi_axis = self.mat_index_fill(first_index_long_pos, bias)
      long_pos_index_mat3[pv_axis_bias, cl_axis] = more_then_hi_axis
      pv_axis_bias, cl_axis, more_then_hi_axis = self.mat_index_fill(first_index_long_neg, bias)
      long_neg_index_mat3[pv_axis_bias, cl_axis] = more_then_hi_axis
      # for pred in pred_list:
      #   print(pred)
      #   is_pred = prediction == pred
      #
      #   is_pred_mat3 = np.repeat(np.array([np.repeat(np.array([is_pred]), repeats=n, axis=0).T]), repeats=this_m,
      #                            axis=0)
      #
      #   filter_long_pos_indexes_mat3 = first_index_long_pos * is_pred_mat3
      #   pv_axis_bias, cl_axis, more_then_hi_axis = self.mat_index_fill(filter_long_pos_indexes_mat3, pred, bias)
      #   del filter_long_pos_indexes_mat3
      #   long_pos_index_mat3[pred + 8, pv_axis_bias, cl_axis] = more_then_hi_axis
      #
      #   filter_long_neg_indexes_mat3 = first_index_long_neg * is_pred_mat3
      #   pv_axis_bias, cl_axis, more_then_hi_axis = self.mat_index_fill(filter_long_neg_indexes_mat3, pred, bias)
      #   del filter_long_neg_indexes_mat3
      #   long_neg_index_mat3[pred + 8, pv_axis_bias, cl_axis] = more_then_hi_axis

      # del pv_axis_bias
      # del cl_axis
      # del more_then_hi_axis

    return long_pos_index_mat3, long_neg_index_mat3

  def bd_spc_good_cpu(self, day_frame):
    # pickle.dump(day_frame, file=open('day_frame.dat', 'wb'))
    # cls.display(day_frame)
    # day_frame = cls.day_frame_creator()
    # cls.display(day_frame)
    day = dayselect(day_frame['time'].iat[0])

    frame = day_frame.reset_index(drop=True)
    hi = np.array(frame['high'].to_list())
    lo = np.array(frame['low'].to_list())
    cl = np.array(frame['close'].to_list())
    f_time = frame['time']
    time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=2))

    trade_time = (f_time <= time_not_buy)
    not_trade_time = ~trade_time
    last_trade_index = trade_time[not_trade_time].index[0]
    last_close_price = cl[last_trade_index]

    not_trade_time = np.array(not_trade_time)

    l = len(frame) - 1
    max_mass, min_mass = self.max_min_mass(l, not_trade_time, last_close_price, hi, lo)

    cl[not_trade_time] = last_close_price

    mask_ = trade_time
    # day_frame = day_frame
    cl = cl.astype(dtype=np.float32)
    hi = hi.astype(dtype=np.float32)
    lo = lo.astype(dtype=np.float32)
    # cl_lcp_diff = cl_lcp_diff[mask]
    prediction = np.array(frame['prediction'].to_list(), dtype=np.int8)
    prediction[~mask_] = 50

    # trade_time = trade_time[mask]
    step = 0.01
    di = max_mass[0] - min_mass[0] + step
    cdi = int(di * 100) / 100
    cdi = 20.0

    # print(d)
    # long_start: pd.Series = (prediction == best_pred)
    r = np.linspace(0, cdi, int(cdi * 100) + 1)
    # input(r[r > 140].tolist())
    assert len(r) < 20000
    m_ = len(r)
    n = len(cl)

    pred_list = np.array(list(range(-8, 9)))

    # long_pos_index_mat3, long_neg_index_mat3 = self.lpnim3(pred_list, prediction, m_, n)

    print('start')
    profit_val_mat = np.repeat(np.array([r]), repeats=n, axis=0).T
    neg_profit_val_mat = np.repeat(np.array([-r]), repeats=n, axis=0).T
    long_pos_index_mat3, long_neg_index_mat3 = self.index_find(profit_val_mat, neg_profit_val_mat, cl, hi,
                                                               lo, m_, n, r)

    print(long_pos_index_mat3)
    print(long_neg_index_mat3)
    # input()
    space_size = 1200
    split_things = np.linspace(0, m_, space_size + 1).astype(dtype=np.uint32)
    ma = [None, None, -float('inf')]
    for pred in pred_list:
      for split_index in list(range(space_size))[::-1]:
        bias = split_things[split_index]
        long_pos_index_mat3_splitted: np.ndarray = long_pos_index_mat3[bias:split_things[split_index + 1]]
        long_pos_profit_val_mat = profit_val_mat[bias:split_things[split_index + 1]]
        # this_m n
        this_m = len(long_pos_index_mat3_splitted)
        # print('---------------')
        # print(this_m)
        # print(long_pos_index_mat3_splitted.shape)
        # print(long_pos_index_mat3_splitted.dtype)

        long_pos_mat3 = np.resize(np.repeat(np.flip(long_pos_index_mat3_splitted, axis=1), repeats=m_, axis=1),
                                  (this_m, m_, n))
        long_neg_mat3 = np.repeat(np.array([long_neg_index_mat3]), repeats=this_m, axis=0)
        # long_pos_mat3: np.ndarray
        # long_neg_mat3 = np.repeat(np.array([long_neg_index_mat3]), )

        # long_pos_mat3 = np.repeat(np.array([np.flip(long_pos_index_mat3_splitted, axis=1)]), repeats=m_, axis=0)
        # long_neg_mat3 = np.resize(np.repeat(long_neg_index_mat3, repeats=m_, axis=1), (m_, n, m_))

        long_pos_pv_mat3 = np.resize(np.repeat(np.flip(long_pos_profit_val_mat, axis=1), repeats=m_, axis=1),
                                     (this_m, m_, n))
        long_neg_pv_mat3 = np.repeat(np.array([neg_profit_val_mat]), repeats=this_m, axis=0)

        # long_pos_pv_mat3 = np.resize(np.repeat(this_profit_val_mat, repeats=m_, axis=1), (m_, n, m_))
        # long_neg_pv_mat3 = np.repeat(np.array([np.flip(neg_profit_val_mat, axis=1)]), repeats=m_, axis=0)
        # pred, pv, cl
        long_eq = long_neg_mat3 <= long_pos_mat3 # this_m m_ n
        long_min_indexes = (long_eq == True) * long_neg_mat3 + (long_eq == False) * long_pos_mat3
        long_min_indexes = long_min_indexes.astype(dtype=np.uint16)
        del long_pos_mat3
        del long_neg_mat3
        long_price_ = (long_eq == True) * long_pos_pv_mat3 + (long_eq == False) * long_neg_pv_mat3
        pred_array = prediction == pred
        prediction_lines = np.repeat(np.array([np.repeat(np.array([pred_array]), repeats=m_, axis=0)]), repeats=this_m,
                                     axis=0)
        pred_long_price = long_price_ * prediction_lines
        long_min_indexes = long_min_indexes * prediction_lines
        long_pv_sum_mat = pred_long_price.sum(axis=2)
        print(f'{float(r[bias])} zero count', (long_pv_sum_mat == 0).sum(), 'all count ', long_pv_sum_mat.shape)
        del long_price_
        max_sum = long_pv_sum_mat.max()

        ws = np.where(long_pv_sum_mat == max_sum)
        print(f'{bias=}')
        pv_p = int(ws[0][0]) + bias
        pv_n = int(ws[1][0])

        print(pred_long_price[pv_p - bias, pv_n])
        print(long_min_indexes[pv_p - bias, pv_n])

        pn_max_sum = [float(r[pv_p]), float(r[pv_n]), max_sum]

        ma = max(pn_max_sum, ma, key=lambda x: x[2])
        print(pn_max_sum, pred_array.sum(), ma)
        # input()
        low_sum = self.low_cpu_check_long(day_frame, pred, float(r[pv_p]), float(r[pv_n]))
        self.index_mat_check(hi, lo, cl, long_min_indexes[pv_p - bias, pv_n], long_eq[pv_p - bias, pv_n], float(r[pv_p]), float(r[pv_n]))
        input()
        print(low_sum)
        assert low_sum == max_sum
        # print(m, ma)
      print(ma)
      input()

    # long_min_indexes = np.minimum([long_pos_index_mat3, long_neg_index_mat3])
    # long_min_indexes_mat3 = np.resize(np.repeat(long_min_indexes, repeats=n, axis=1), (m_, n, n))
    # range_mat2 = np.repeat(np.array([np.arange(n)]), repeats=n, axis=0)
    # range_mat3 = np.repeat(np.array([range_mat2]), repeats=m_, axis=0)
    # k = long_min_indexes_mat3 == range_mat3
    # cl_matt2 = np.repeat(np.array([cl]), repeats=n, axis=0)

  @staticmethod
  def mat_index_fill(filter_long_pos_indexes_mat3, bias):
    print(f'{bias=}')
    where_first = np.where(filter_long_pos_indexes_mat3 == True)
    pv_axis = where_first[0] + bias
    cl_axis = where_first[1]
    more_then_hi_axis = where_first[2]

    df = pd.DataFrame([], columns=['pv_axis_bias', 'cl_axis', 'more'])
    df['pv_axis_bias'] = pd.Series(pv_axis.tolist())
    df['cl_axis'] = pd.Series(cl_axis.tolist())
    df['more'] = pd.Series(more_then_hi_axis.tolist())
    print(df)
    gb = df.groupby(['pv_axis_bias', 'cl_axis']).min().reset_index()
    print('yes')
    print(gb)

    # del where_first

    # zr = np.concatenate([np.array([np.nan]), pv_axis[:-1]])
    # z_mask = pv_axis == zr
    # dont_repeat = ~(pv_axis == zr)
    # del zr
    pv_cl_axis = np.array([pv_axis, cl_axis])
    # print(pv_cl_axis[:, :-1].shape)
    # print(np.array([[np.nan, np.nan]]).T.shape)
    pv_cl_axis_r = np.concatenate([np.array([[np.nan, np.nan]]).T, pv_cl_axis[:, :-1]], axis=1)
    # print(pv_cl_axis_r)
    pv_cl_mask = pv_cl_axis == pv_cl_axis_r
    pv_cl_mask = pv_cl_mask[0] & pv_cl_mask[1]
    dont_repeat = ~pv_cl_mask
    pv_axis_bias = pv_axis[dont_repeat]
    cl_axis = cl_axis[dont_repeat]
    more_then_hi_axis = more_then_hi_axis[dont_repeat]
    print(np.all(np.array(gb['more'].to_list()) == more_then_hi_axis))
    input(more_then_hi_axis)
    # input(more_then_hi_axis)

    # yr = np.concatenate([np.array([np.nan]), cl_axis[:-1]])
    # y_mask = cl_axis == yr
    # del yr
    # dont_repeat =


    # pv_axis = pv_axis[dont_repeat]
    # cl_axis = cl_axis[dont_repeat]
    # more_then_hi_axis = more_then_hi_axis[dont_repeat]
    # del dont_repeat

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
    return pv_axis_bias, cl_axis, more_then_hi_axis

    #
    # print(self.first_index_mat3[pred + 8])

  def low_cpu_check_long(self, day_frame, pred, pv_p, pv_n):
    day = dayselect(day_frame['time'].iat[0])

    frame = day_frame.reset_index(drop=True)
    hi = np.array(frame['high'].to_list())
    lo = np.array(frame['low'].to_list())
    cl = np.array(frame['close'].to_list())
    f_time = frame['time']
    time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=2))

    trade_time = (f_time <= time_not_buy)
    not_trade_time = ~trade_time
    last_trade_index = trade_time[not_trade_time].index[0]
    last_close_price = cl[last_trade_index]

    not_trade_time = np.array(not_trade_time)

    l = len(frame) - 1
    max_mass, min_mass = self.max_min_mass(l, not_trade_time, last_close_price, hi, lo)
    step = 0.01
    di = max_mass[0] - min_mass[0] + step
    cdi = int(di * 100) / 100
    cdi = 20.0

    # print(d)
    # long_start: pd.Series = (prediction == best_pred)
    r = np.linspace(0, cdi, int(cdi * 100) + 1)
    cl[not_trade_time] = last_close_price

    mask_ = trade_time
    # day_frame = day_frame
    cl = cl.astype(dtype=np.float32)
    hi = hi.astype(dtype=np.float32)
    lo = lo.astype(dtype=np.float32)
    # cl_lcp_diff = cl_lcp_diff[mask]
    prediction = np.array(frame['prediction'].to_list(), dtype=np.int8)
    prediction[~mask_] = 50
    # trade_time = trade_time[mask]
    print('--------------------')
    pv_p = float(pv_p)
    pv_n = float(pv_n)
    print(pred, pv_p, pv_n)

    print(type(pv_p))
    print('--------------------')
    # prices = []
    # s = 0
    # for i in range(len(cl)):
    #   new_prices = []
    #   for price in prices:
    #     if price[0] >= lo[i]:
    #       s += pv_p
    #     elif price[1] <= hi[i]:
    #       s -= pv_n
    #     else:
    #       new_prices.append(price)
    #   prices = new_prices.copy()
    #   if prediction[i] == pred:
    #     prices.append((cl[i] + pv_p, cl[i] - pv_n))
    # print(s)
    # print('--------------------')
    n = len(cl)
    # index_mat = np.triu(np.ones((n, n), dtype=np.bool_), k=1)
    # s = 0
    # for i in range(n):
    #   if prediction[i] == pred:
    #     # print(hi)
    #     # print(cl[i])
    #     # print(pv_p)
    #     pos_mass = (cl[i] + pv_p) >= lo
    #     wh: np.ndarray = np.where(pos_mass == True)[0]
    #     wh = wh[wh > i]
    #     # print(wh)
    #     if wh.size == 0:
    #       wh = -1
    #     else:
    #       wh = wh[0]
    #     neg_mass = (cl[i] - pv_n) <= hi
    #     wl = np.where(neg_mass == True)[0]
    #     wl = wl[wl > i]
    #     if wl.size == 0:
    #       wl = -1
    #     else:
    #       wl = wl[0]
    #     # print()
    #     if wh == -1 and wl == -1:
    #       s += last_close_price - cl[i]
    #     elif wh <= wl:
    #       # s += lo[wh] - cl[i]
    #       s += pv_p
    #       # print(wh)
    #     elif wl <= wh:
    #       # s += hi[wl] - cl[i]
    #       s -= pv_n
    #       # print(wl)
    # print(s)
    # print('--------------------')
    s = 0
    for i in range(n):
      if prediction[i] == pred:
        future_win = cl[i] + pv_p
        future_loss = cl[i] - pv_n
        for j in range(i + 1, n):
          if hi[j] >= future_win:
            s += pv_p
            print(j)
            print(hi[j], cl[i], pv_p, future_win)
            break
          elif lo[j] <= future_loss:
            s -= pv_n
            # print(j)
            break
          if j == n - 1:
            s += last_close_price - cl[i]

    print(s)
    print('--------------------')
    # self.display(day_frame,
    #              join_points=np.where(prediction == pred))
    return s

  def max_min_mass(self, l, not_trade_time, last_close_price, hi, lo):
    max_mass = [-10 ** 10]
    min_mass = [10 ** 10]

    for i in range(l, -1, -1):
      if not_trade_time[i]:
        max_mass.append(last_close_price)
        min_mass.append(last_close_price)
      else:
        max_mass.append(max(max_mass[-1], hi[i]))
        min_mass.append(min(min_mass[-1], lo[i]))
      if i == l:
        max_mass.pop(0)
        min_mass.pop(0)
    max_mass = np.concatenate([np.array(max_mass[::-1][1:]), np.array([np.nan])])
    min_mass = np.concatenate([np.array(min_mass[::-1][1:]), np.array([np.nan])])
    return max_mass, min_mass

  def __init__(self, figi: str):
    self.figi = figi
    self.lc_df_db = LCDFDB(self.figi)
  def brute_force_n3(self, day_frame):
    day = dayselect(day_frame['time'].iat[0])

    frame = day_frame.reset_index(drop=True)
    hi = np.array(frame['high'].to_list())
    lo = np.array(frame['low'].to_list())
    cl = np.array(frame['close'].to_list())
    f_time = frame['time']
    time_not_buy = Timestamp(f_time.max() - datetime.timedelta(hours=2))

    trade_time = (f_time <= time_not_buy)
    not_trade_time = ~trade_time
    last_trade_index = trade_time[not_trade_time].index[0]
    last_close_price = cl[last_trade_index]

    not_trade_time = np.array(not_trade_time)

    l = len(frame) - 1
    max_mass, min_mass = self.max_min_mass(l, not_trade_time, last_close_price, hi, lo)
    step = 0.01
    di = max_mass[0] - min_mass[0] + step
    cdi = int(di * 100) / 100
    cdi = 20.0

    # print(d)
    # long_start: pd.Series = (prediction == best_pred)
    r = np.linspace(0, cdi, int(cdi * 100) + 1)
    cl[not_trade_time] = last_close_price

    mask_ = trade_time
    # day_frame = day_frame
    cl = cl.astype(dtype=np.float32)
    hi = hi.astype(dtype=np.float32)
    lo = lo.astype(dtype=np.float32)
    # cl_lcp_diff = cl_lcp_diff[mask]
    prediction = np.array(frame['prediction'].to_list(), dtype=np.int8)
    prediction[~mask_] = 50
  def explore(self, *, days_size=20, explore_size=100):
    day_frame_dict = self.lc_df_db.load()
    for_val = 30
    for day in list(day_frame_dict.keys())[:for_val]:
      day_frame = day_frame_dict[day]
      mat = self.bd_spc_good_cpu(day_frame)
      # self.low_cpu_check_long(day_frame, -7, 16.51, 0.73)
      input("END ONE DAY")

  def index_mat_check(self, hi, lo, cl, min_index_mass, neg_win, pv_p, pv_n):
    # mass[mass == 0] = np.nan
    s = 0
    for i in range(len(min_index_mass)):
      if not min_index_mass[i] == 0 and not np.isnan(min_index_mass[i]):
        print(i)
        hif = hi[min_index_mass[i]]
        lof = lo[min_index_mass[i]]
        if ((lof - cl[i]) <= -pv_n) and (neg_win[i]):
          continue
          # s -= pv_n
        elif ((hif - cl[i]) >= pv_p) and (not neg_win[i]):
          continue
        if ((lof - cl[i]) <= -pv_n) ^ (neg_win[i]):
          raise ValueError()
        elif ((hif - cl[i]) >= pv_p) ^ (not neg_win[i]):
          print('-----------------------')
          print(i, min_index_mass[i])
          print('----------------')
          print(lof)
          print(cl[i])
          print(lof - cl[i])
          print(-pv_n)
          print(neg_win[i])
          print('-----------------------')
          print(hif)
          print(cl[i])
          print(hif - cl[i])
          print(pv_p)
          print(not neg_win[i])
          print('-----------------------')
          raise ValueError()
          s += pv_p

    print('index_mat_check ', s)
    return s



# @njit
# def while_true():
#   while True:
#     1 + 1

if __name__ == '__main__':
  # while_true()
  figi = 'bbg006l8g4h1'
  mp = PredictionStaticProfitValStopLoss(figi)
  mp.explore()

