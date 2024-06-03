import datetime
import math
import os.path
import pickle
import random
import sys

import matplotlib.pyplot as plt
import cupy as np
import pandas as pd

from DataBasesStruct.FastDb import fastdb
from Machine.Algs.Algs_db.LCPSPVSL_db import LCPSPVSL_DB
from Machine.Algs.Algs_db.PickleStopLossDb import PickleStopLossDb
from Machine.Algs.LCPredictionStaticProfitValStopLossBruteForce import PredictionStaticProfitValStopLossBruteForce
from Machine.advanced_ta.LorentzianClassification.Classifier import LorentzianClassification

from pandas import Timestamp, MultiIndex

from DataBasesStruct.databases import DataBases
from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.first_prediction_alg import PredictionAlgInstruments
from Machine.Algs.lc_df import LCDFDB
from other_vars import selected_one, dayselect, PrintTest, DataBaseInfo, MarkTime

import seaborn as sns

INF_INDEX = 60000


class SlFast(PredictionStaticProfitValStopLossBruteForce):
  def __init__(self, figi):
    self.figi = figi
    self.lc_df_db = LCDFDB(self.figi)

  def gpu_long(self, day_frame, day):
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

    # l = len(frame) - 1
    # max_mass, min_mass = self.max_min_mass(l, not_trade_time, last_close_price, hi, lo)
    # step = 0.01
    # di = max_mass[0] - min_mass[0] + step
    # cdi = int(di * 100) / 100
    # cdi = 20.0
    #
    # # print(d)
    # # long_start: pd.Series = (prediction == best_pred)
    # r = np.linspace(0, cdi, int(cdi * 100) + 1)
    cl[not_trade_time] = last_close_price

    mask_ = trade_time
    # day_frame = day_frame
    cl = cl.astype(dtype=np.float32)
    hi = hi.astype(dtype=np.float32)
    lo = lo.astype(dtype=np.float32)
    # cl_lcp_diff = cl_lcp_diff[mask]
    prediction = np.array(frame['prediction'].to_list(), dtype=np.int8)
    prediction[~mask_] = 50

    result = None
    while True:
      pred_pos_neg = yield result
      result = self.brute_force_with_pos_mat_index(hi, lo, cl, prediction, last_close_price, day,
                                                    *pred_pos_neg)

  def brute_force_with_pos_mat_index(self,
                                     hi, lo, cl, prediction, last_close_price, day,
                                     pred, pos, neg):

    elements = 21000
    r = np.arange(0, elements) * 0.01 + 0.01
    rn = -r
    at_the_same_time = 100
    n = len(cl)
    m = len(r)

    cl_mat = np.repeat(np.array([cl]), repeats=m, axis=0)  # матрица close
    pv_p_mat = np.repeat(np.array([r]), repeats=n, axis=0).T  # транспонированная матрица профит валов
    cl_pv_p_mat = cl_mat + pv_p_mat  # матрица цен закрытия с профит валами

    cl_mat = np.repeat(np.array([cl]), repeats=m, axis=0)
    pv_n_mat = np.repeat(np.array([r]), repeats=n, axis=0).T
    cl_pv_n_mat = cl_mat - pv_n_mat

    p_pv_mat = np.repeat(np.array([r]), repeats=n, axis=0).T
    n_pv_mat = np.repeat(np.array([rn]), repeats=n, axis=0).T

    # last_close_price_array = np.repeat(last_close_price, repeats=n, axis=0) # массив цены закрытия последнгей котировки
    diff_lcp_cl = last_close_price - cl  # разница всех цен закрытия и послдней цены (ТОЛЬКО ДЛЯ ЛОНГА)
    diff_lcp_cl_mat = np.repeat(np.array([diff_lcp_cl]), repeats=m,
                                axis=0)  # матрица разницы цен закрытия и последней цены (m, n)

    # input('end')
    this_time = 1
    # print(datetime.timedelta(seconds=int(((elements - pos) // at_the_same_time) * (this_time))).__str__())

    result_array_mass = []
    this_p_r = r[pos:pos + at_the_same_time]  # просто для continue
    this_m = at_the_same_time

    if this_p_r.size == 0:
      return
    this_cl_pv_p_mat = cl_pv_p_mat[
                       pos:pos + at_the_same_time]  # обрезанная матрица цен закрытия с в лонг позитивными профит валами
    this_p_pv_mat = p_pv_mat[
                    pos:pos + at_the_same_time]  # обрезанная матрица лонговских позитивных профит валов (flip не нужен)
    this_p_pv_mat3 = np.repeat(np.array([this_p_pv_mat]), repeats=at_the_same_time, axis=0).transpose((1, 0, 2))
    # print(this_p_pv_mat3[1])
    # обрезанная ячейка позитивных профит валов транспонированная в нужное положение
    index_p_mat = self.min_index_hi(this_m, n, hi, this_cl_pv_p_mat)  # ячейка минимальных индексов
    # print(index_p_mat)
    slice_pos_mat3 = np.repeat(np.array([index_p_mat]), repeats=at_the_same_time, axis=0).transpose((1, 0, 2))
    # ячейка минимальных индексов готовая для сравнения
    # print(index_p_mat)
    # print(slice_pos_mat3[0])
    this_n_r = rn[neg:neg + at_the_same_time]  # просто для continue
    if this_n_r.size == 0:
      return
    this_diff_lcp_cl_mat = diff_lcp_cl_mat[
                           neg:neg + at_the_same_time]  # текущая матрица разниц последней цены и цен закрытия
    this_diff_lcp_cl_mat3 = np.repeat(np.array([this_diff_lcp_cl_mat]), repeats=at_the_same_time,
                                      axis=0)  # ячейка разниц последней цены и цен закрытия
    # print(this_diff_lcp_cl_mat3)
    this_cl_pv_n_mat = cl_pv_n_mat[neg:neg + at_the_same_time]  # массив цен закрытия с негативным профит валом
    index_n_mat = self.min_index_lo(this_m, n, lo,
                                    this_cl_pv_n_mat)  # текущая матрица негативных минимальных индексов
    this_n_pv_mat = n_pv_mat[neg:neg + at_the_same_time]  # текущий масиив негативных профит валов
    this_n_pv_mat3 = np.repeat(np.array([this_n_pv_mat]), repeats=at_the_same_time,
                               axis=0)  # ячейка негативных профит валов
    # print(this_n_pv_mat3[1])
    slice_neg_mat3 = np.repeat(np.array([index_n_mat]), repeats=at_the_same_time,
                               axis=0)  # ячейка негативнх индексов готовая для сравнения
    # print(slice_neg_mat3[0])
    long_eq = slice_neg_mat3 <= slice_pos_mat3  # ячейка указывающая на минимальные индексы
    # assert_min_index = np.minimum(slice_neg_mat3, slice_pos_mat3)
    # assert_index_tuple = np.array([slice_neg_mat3, slice_pos_mat3])

    long_where_inf = (slice_neg_mat3 == INF_INDEX) & (slice_pos_mat3 == INF_INDEX)
    # находим места в которых позитивный и негативный профит вал не исполняются
    long_price_mat3 = long_eq * this_n_pv_mat3 + (~long_eq) * this_p_pv_mat3  # заполняем нужными профит валами
    long_price_mat3 = long_where_inf * this_diff_lcp_cl_mat3 + (~long_where_inf) * long_price_mat3
    # раполняем те позиции которые не исполнились разницой последней цены закрытия и просто цены закрытия

    pred_array = prediction == pred
    pred_mat = np.repeat(np.array([pred_array]), repeats=at_the_same_time,
                         axis=0)  # матрица маска текущего предикшена
    pred_mat3 = np.repeat(np.array([pred_mat]), repeats=at_the_same_time,
                          axis=0)  # ячейка маска текущего предикшена

    long_price_pred = long_price_mat3 * pred_mat3  # ячейка праильных профитвалов с маской предикшена

    # assert_long_eq = long_eq * pred_mat3
    # assert_long_where_inf = long_where_inf * pred_mat3

    long_price_sum = long_price_pred.sum(axis=2)  # сумируем полученные профит валы
    return long_price_sum


  def explore(self):
    day_frame_dict = self.lc_df_db.load()
    for_val = 30
    # mi = float('inf')
    # ma = -float('inf')
    elements = 21000
    r = np.arange(0, elements) * 0.01 + 0.01
    rn = -r
    at_the_same_time = 100
    gens = [self.gpu_long(day_frame_dict[day], day) for day in list(day_frame_dict.keys())[:for_val]]
    for gen in gens:
      next(gen)
    # ma = [None, None, None, -float('inf')]
    # pred_start = -8
    # neg_start = 0
    # pos_start = 0
    if not os.path.exists('sl_fast.dat'):
      with open('sl_fast.dat', 'wb') as file:
        pickle.dump([[8, 0, 0], [None, None, None, -float('inf')]], file)
    with open('sl_fast.dat', 'rb') as file:
      last_ma = pickle.load(file)
      last = last_ma[0]
      ma = last_ma[1]
      pred_start = last[0]
      pos_start = last[1]
      neg_start = last[2]

    this_time = 1
    for pred in range(pred_start, -9, -1):
      for neg in range(neg_start, -at_the_same_time, -at_the_same_time):

        print(datetime.timedelta(seconds=int((17*210-neg//at_the_same_time) * (this_time))).__str__())
        st = datetime.datetime.now()
        this_n_r = rn[neg:neg + at_the_same_time]
        for pos in range(pos_start, -at_the_same_time, -at_the_same_time):
          neg_start = 17500
          pos_start = 17500
          with open('sl_fast.dat', 'wb') as file:
            pickle.dump([[pred, pos, neg], ma], file)
          this_p_r = r[pos:pos + at_the_same_time]
          mass = []
          for gen in gens:
            mass.append(gen.send((pred, pos, neg)))
          mass = np.array(mass)
          long_price_sum = mass.sum(axis=0)
          max_sum = long_price_sum.max()
          where_max_sum = np.argwhere(long_price_sum == max_sum)

          max_sum_index = where_max_sum[0]
          # print(max_sum_index)
          x = max_sum_index[0]
          y = max_sum_index[1]
          pv_p = float(this_p_r[x])
          pv_n = float(this_n_r[y])
          this_four = [pred, pv_p, pv_n, max_sum]
          ma = max(ma, this_four, key=lambda item: item[3])
          print(pred, pos, neg, this_four, ma)
          # while True:
        et = datetime.datetime.now()
        this_time = (et - st).total_seconds()

    #   try:
    #     ...
    #   except StopIteration:
    #     break
    # for day in list(day_frame_dict.keys())[:for_val]:
    #   day_frame = day_frame_dict[day]
    #   # ma = max(day_frame['high'].max() - day_frame['low'].min(), ma)
    #   self.gpu_long(day_frame, day)


if __name__ == '__main__':
  figi = 'bbg006l8g4h1'
  mp = SlFast(figi)
  mp.explore()
