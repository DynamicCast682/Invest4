import datetime
import math
import pickle
import sys

import matplotlib.pyplot as plt
import cupy as np
import pandas as pd

from DataBasesStruct.FastDb import fastdb
from Machine.Algs.Algs_db.LCPSPVSL_db import LCPSPVSL_DB
from Machine.Algs.Algs_db.PickleStopLossDb import PickleStopLossDb
from Machine.advanced_ta.LorentzianClassification.Classifier import LorentzianClassification

from pandas import Timestamp, MultiIndex

from DataBasesStruct.databases import DataBases
from DataBasesStruct.stocks_database import StockDataBase
from Machine.Algs.first_prediction_alg import PredictionAlgInstruments
from Machine.Algs.lc_df import LCDFDB
from other_vars import selected_one, dayselect, PrintTest, DataBaseInfo, MarkTime

import seaborn as sns

INF_INDEX = 60000


class PredictionStaticProfitValStopLossBruteForce(PredictionAlgInstruments):

  def low_cpu_check_long(self, day_frame, day):
    # day = dayselect(day_frame['time'].iat[0])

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
    # trade_time = trade_time[mask]
    # print('--------------------')
    # pv_p = float(pv_p)
    # pv_n = float(pv_n)
    # print(pred, pv_p, pv_n)
    #
    # print(type(pv_p))
    # print('--------------------')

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

    # print('--------------------')
    # d = 200
    # r = []
    # for i in range(d):
    #   r.append(i * 0.01)
    # pv_p_array = np.array(r)
    # pv_n_array = np.array(r)
    # print(pv_p_array)
    # pred_list = np.array(list(range(-8, 9)))
    self.brute_force_with_pos_mat_index(hi, lo, cl, prediction, last_close_price, day)
    # for pred in pred_list:
    #   for pv_n in pv_n_array:
    #     spi = self.brute_force_with_pos_mat_index(hi, lo, cl, pred_list, prediction, last_close_price)
    #     print(spi)
    #     input()
        # with MarkTime():
        #   for j_ in range(d):
        #     pv_p = i_ * 0.01
        #     pv_n = -j_ * 0.01
        #     # print('-------------------')
        #     # with MarkTime():
        #     # sp = self.full_python_brute_force(hi, lo, cl, prediction, pred, pv_p, pv_n, last_close_price)
        #     # print('-------------------')
        #     # with MarkTime():
        #     si = self.brute_force_with_np_index(hi, lo, cl, prediction, pred, pv_p, pv_n, last_close_price)
        #     # print('-------------------')
        #     # print(sp, si)
        #     print(j_)
        #     # input()

    # self.display(day_frame,
    #              join_points=np.where(prediction == pred))
    # return s

  def min_index_hi(self, m, n, hi, cl_pv_p_mat):
    # print('min_index_hi_start')
    # print((m, n, n))
    # print(cl_pv_p_mat.shape)
    assert m == cl_pv_p_mat.shape[0], f"{m=} {cl_pv_p_mat.shape[0]=}"
    cl_pv_p_mat3 = np.resize(np.repeat(cl_pv_p_mat, repeats=n, axis=1), (m, n, n))
    hi_mat = np.repeat(np.array([hi]), repeats=n, axis=0)
    hi_mat3 = np.repeat(np.array([hi_mat]), repeats=m, axis=0)
    index_mat3 = np.repeat(np.array([np.triu(np.ones((n, n), dtype=np.bool_), k=1)]), repeats=m, axis=0)
    range_mat3 = np.repeat(np.array([np.repeat(np.array([np.arange(0, n, dtype=np.uint16)]), repeats=n, axis=0)]), repeats=m, axis=0)
    hi_more_cl = ((hi_mat3 >= cl_pv_p_mat3) & index_mat3)
    hi_more_cl: np.ndarray = hi_more_cl * range_mat3 + (~hi_more_cl) * INF_INDEX
    min_indexes = hi_more_cl.min(axis=2)
    min_indexes = min_indexes.astype(dtype=np.uint16)
    # assert_check1 = np.repeat(np.array([np.arange(0, n)]), repeats=m, axis=0)
    # assert np.all(min_indexes > assert_check1)
    return min_indexes
  def min_index_lo(self, m, n, lo, cl_pv_n_mat):
    # print('min_index_hi_start')
    assert m == cl_pv_n_mat.shape[0], f"{m=} {cl_pv_n_mat.shape[0]=}"
    cl_pv_n_mat3 = np.resize(np.repeat(cl_pv_n_mat, repeats=n, axis=1), (m, n, n))
    lo_mat = np.repeat(np.array([lo]), repeats=n, axis=0)
    lo_mat3 = np.repeat(np.array([lo_mat]), repeats=m, axis=0)
    index_mat3 = np.repeat(np.array([np.triu(np.ones((n, n), dtype=np.bool_), k=1)]), repeats=m, axis=0)
    range_mat3 = np.repeat(np.array([np.repeat(np.array([np.arange(0, n, dtype=np.uint16)]), repeats=n, axis=0)]), repeats=m, axis=0)
    lo_more_cl = ((lo_mat3 <= cl_pv_n_mat3) & index_mat3)
    lo_more_cl: np.ndarray = lo_more_cl * range_mat3 + (~lo_more_cl) * INF_INDEX
    min_indexes = lo_more_cl.min(axis=2)
    min_indexes = min_indexes.astype(dtype=np.uint16)
    # assert_check1 = np.repeat(np.array([np.arange(0, n)]), repeats=m, axis=0)
    # assert np.all(min_indexes > assert_check1)
    return min_indexes

  def brute_force_with_pos_mat_index(self, hi, lo, cl, prediction, last_close_price, day):

    elements = 21000
    r = np.arange(0, elements) * 0.01 + 0.01
    rn = -r
    at_the_same_time = 100
    n = len(cl)
    m = len(r)

    cl_mat = np.repeat(np.array([cl]), repeats=m, axis=0) # матрица close
    pv_p_mat = np.repeat(np.array([r]), repeats=n, axis=0).T # транспонированная матрица профит валов
    cl_pv_p_mat = cl_mat + pv_p_mat # матрица цен закрытия с профит валами

    cl_mat = np.repeat(np.array([cl]), repeats=m, axis=0)
    pv_n_mat = np.repeat(np.array([r]), repeats=n, axis=0).T
    cl_pv_n_mat = cl_mat - pv_n_mat

    p_pv_mat = np.repeat(np.array([r]), repeats=n, axis=0).T
    n_pv_mat = np.repeat(np.array([rn]), repeats=n, axis=0).T

    # last_close_price_array = np.repeat(last_close_price, repeats=n, axis=0) # массив цены закрытия последнгей котировки
    diff_lcp_cl = last_close_price - cl # разница всех цен закрытия и послдней цены (ТОЛЬКО ДЛЯ ЛОНГА)
    diff_lcp_cl_mat = np.repeat(np.array([diff_lcp_cl]), repeats=m, axis=0) # матрица разницы цен закрытия и последней цены (m, n)

    right_pred_list = sorted(set(prediction.tolist()) - set([50]))
    pdb = PickleStopLossDb('E:/InvestPickleData', right_pred_list, self.figi, day)
    # pdb.create_all_files('long', list(range(0, elements, at_the_same_time)))
    # input('end')
    this_time = 1
    for pos in range(0, elements, at_the_same_time):
      print(datetime.timedelta(seconds=int(((elements - pos) // at_the_same_time)*(this_time))).__str__())
      st = datetime.datetime.now()
      result_array_mass = []
      this_p_r = r[pos:pos + at_the_same_time] # просто для continue
      this_m = at_the_same_time

      if this_p_r.size == 0:
        continue
      this_cl_pv_p_mat = cl_pv_p_mat[pos:pos + at_the_same_time] # обрезанная матрица цен закрытия с в лонг позитивными профит валами
      this_p_pv_mat = p_pv_mat[pos:pos + at_the_same_time] # обрезанная матрица лонговских позитивных профит валов (flip не нужен)
      this_p_pv_mat3 = np.repeat(np.array([this_p_pv_mat]), repeats=at_the_same_time, axis=0).transpose((1, 0, 2))
      # print(this_p_pv_mat3[1])
      # обрезанная ячейка позитивных профит валов транспонированная в нужное положение
      index_p_mat = self.min_index_hi(this_m, n, hi, this_cl_pv_p_mat) # ячейка минимальных индексов
      # print(index_p_mat)
      slice_pos_mat3 = np.repeat(np.array([index_p_mat]), repeats=at_the_same_time, axis=0).transpose((1, 0, 2))
      # ячейка минимальных индексов готовая для сравнения
      # print(index_p_mat)
      # print(slice_pos_mat3[0])
      for neg in range(0, elements, at_the_same_time):
        this_n_r = rn[neg:neg + at_the_same_time] # просто для continue
        if this_n_r.size == 0:
          continue
        this_diff_lcp_cl_mat = diff_lcp_cl_mat[neg:neg + at_the_same_time] # текущая матрица разниц последней цены и цен закрытия
        this_diff_lcp_cl_mat3 = np.repeat(np.array([this_diff_lcp_cl_mat]), repeats=at_the_same_time, axis=0) # ячейка разниц последней цены и цен закрытия
        # print(this_diff_lcp_cl_mat3)
        this_cl_pv_n_mat = cl_pv_n_mat[neg:neg + at_the_same_time] # массив цен закрытия с негативным профит валом
        index_n_mat = self.min_index_lo(this_m, n, lo, this_cl_pv_n_mat) # текущая матрица негативных минимальных индексов
        this_n_pv_mat = n_pv_mat[neg:neg + at_the_same_time] # текущий масиив негативных профит валов
        this_n_pv_mat3 = np.repeat(np.array([this_n_pv_mat]), repeats=at_the_same_time, axis=0) # ячейка негативных профит валов
        # print(this_n_pv_mat3[1])
        slice_neg_mat3 = np.repeat(np.array([index_n_mat]), repeats=at_the_same_time, axis=0) # ячейка негативнх индексов готовая для сравнения
        # print(slice_neg_mat3[0])
        long_eq = slice_neg_mat3 <= slice_pos_mat3 # ячейка указывающая на минимальные индексы
        # assert_min_index = np.minimum(slice_neg_mat3, slice_pos_mat3)
        # assert_index_tuple = np.array([slice_neg_mat3, slice_pos_mat3])

        long_where_inf = (slice_neg_mat3 == INF_INDEX) & (slice_pos_mat3 == INF_INDEX)
        # находим места в которых позитивный и негативный профит вал не исполняются
        long_price_mat3 = long_eq * this_n_pv_mat3 + (~long_eq) * this_p_pv_mat3 # заполняем нужными профит валами
        long_price_mat3 = long_where_inf * this_diff_lcp_cl_mat3 + (~long_where_inf) * long_price_mat3
        # раполняем те позиции которые не исполнились разницой последней цены закрытия и просто цены закрытия

        for pred in right_pred_list:
          # print(pred)
          pred_array = prediction == pred
          pred_mat = np.repeat(np.array([pred_array]), repeats=at_the_same_time, axis=0) # матрица маска текущего предикшена
          pred_mat3 = np.repeat(np.array([pred_mat]), repeats=at_the_same_time, axis=0) # ячейка маска текущего предикшена

          long_price_pred = long_price_mat3 * pred_mat3 # ячейка праильных профитвалов с маской предикшена

          # assert_long_eq = long_eq * pred_mat3
          # assert_long_where_inf = long_where_inf * pred_mat3

          long_price_sum = long_price_pred.sum(axis=2) # сумируем полученные профит валы

          # max_sum = long_price_sum.max() # максимальная сумма
          # print(long_price_sum)
          # sum_p_pv = np.repeat(np.array([this_p_r]), repeats=at_the_same_time, axis=0).T
          # sum_n_pv = np.repeat(np.array([this_n_r]), repeats=at_the_same_time, axis=0)
          # print(sum_p_pv)
          # print(sum_n_pv)
          # print(sum_p_pv.ravel().shape)
          # print(sum_n_pv.ravel().shape)
          # print(long_price_sum.ravel().shape)
          # print(np.full(at_the_same_time ** 2, pred).shape)
          # result_array = np.concatenate([np.array([np.full(at_the_same_time ** 2, pred)]), np.array([sum_p_pv.ravel()]), np.array([sum_n_pv.ravel()]), np.array([long_price_sum.ravel()])], axis=0).T
          # result_array = result_array[result_array[:, 3] != 0]
          pdb.append_long(long_price_sum, pred, pos, neg)
          # result_array_mass.append(result_array)
          # result_array = result_array.tolist()
          # print(f'{len(result_array)=}')
          # self.sl_db.dump_many(result_array)
          # input()
          # print(result_array)
          # input()
          # result_array = np.array().T
          # print(result_array)
          # print(result_array[80])
          # input()

          # where_max_sum = np.argwhere(long_price_sum == max_sum) # индексы максимальных сумм

          # max_sum_index = where_max_sum[0] # первый кортеж индексов максимально полученной суммы в лонг
          # # print(max_sum_index)
          # x = max_sum_index[0]
          # y = max_sum_index[1]
          # pv_p = this_p_r[x]
          # pv_n = this_n_r[y]
          # print(pv_p, pv_n)
          #
          # wl = long_where_inf[x, y] * 0 + ((~long_where_inf[x, y]) * (long_eq[x, y] * -1 + (~long_eq[x, y]) * 1))
          # wl = pred_array * wl + (~pred_array) * (-2)
          # pr = long_price_pred[x, y]
          # sp, pwl, pin, ppr = self.full_python_brute_force(hi, lo, cl, prediction, pred, pv_p, -pv_n, last_close_price)
          # sf = self.brute_force_with_np_index( hi, lo, cl, prediction, pred, pv_p, -pv_n, last_close_price)

          # print(wl)
          # print(diff_lcp_cl)
          # pres = ((wl == 1) * pv_p + (wl == 0) * diff_lcp_cl + (wl == -1) * pv_n)
          # print(pres)
          # print(pres.sum())
          # print(pwl)
          # print(wl.shape)
          # print(pwl.shape)
          # print(wl.shape)
          # print(pwl.shape)
          # print(wl)
          # print(pwl)
          # g = np.argwhere(wl != pwl).T[0]
          # print(wl[g])
          # print(pwl[g])
          # print(len(pwl[g]))
          # print((pwl == -1).sum())

          # print(g)
          # print(pin[1])
          # print(assert_index_tuple[0, x, y, 1])
          # print(assert_index_tuple[1, x, y, 1])
          #
          # print()
          # print(sp, sf, max_sum)
          # print(pr)
          # print(ppr)
          # print(np.all(pr == ppr))
          # input()
          # assert math.isclose(sp, max_sum) and math.isclose(sf, max_sum), f"{sf} {sp} {max_sum}"

      # result_array_mass = np.concatenate(result_array_mass).tolist()
      # self.sl_db.dump_many(result_array_mass)
      # self.sl_db.update_sums()
      et = datetime.datetime.now()
      this_time = (et - st).total_seconds()

    # input()
    # del hi_mat3
    # del cl_pv_p_mat3
    # hi_indexes = np.where(hi_more_cl_true)
    # pv_axis = hi_indexes[0]
    # cl_axis = hi_indexes[1]
    # more_then = hi_indexes[2]
    # df = pd.DataFrame([], columns=['pv_axis', 'cl_axis', 'more_then'])
    # df['pv_axis'] = pv_axis.tolist()
    # df['cl_axis'] = cl_axis.tolist()
    # df['more_then'] = more_then.tolist()
    # gb: pd.DataFrame = df.groupby(['pv_axis', 'cl_axis']).min()
    # gb_mat = np.ones((m, n), dtype=np.uint16) * INF_INDEX
    # gb_indexes = np.array(gb.index.to_list()).T
    # gb_values = np.array(gb.values.tolist())

    # print(gb_values.shape)
    # print(gb_values)
    # print(gb_indexes[0].shape)
    # print(gb_indexes[1].shape)

    # gb_mat[gb_indexes[0], gb_indexes[1]] = np.array(gb.values.tolist()).T[0]
    # print('a', gb_mat)
    # print(np.all(gb_mat == min_indexes))

    # print('pd', gb.at[(1, 622), 'more_then'])

    # pv_axis_r = np.concatenate([np.array([np.nan]), pv_axis[:-1]], axis=0)
    # cl_axis_r = np.concatenate([np.array([np.nan]), cl_axis[:-1]], axis=0)
    # dont_repeat = ~((pv_axis == pv_axis_r) & (cl_axis == cl_axis_r))
    # pv_axis = pv_axis[dont_repeat].astype(dtype=np.uint64)
    # cl_axis = cl_axis_r[dont_repeat].astype(dtype=np.uint64)
    # more_then = more_then[dont_repeat].astype(dtype=np.uint64)
    # long_index_mat = np.ones((m, n), dtype=np.uint16) * INF_INDEX
    # long_index_mat[pv_axis, cl_axis] = more_then
    #
    #
    # assert_index_mat = np.repeat(np.array([np.arange(0, n)]), repeats=m, axis=0)
    # print(np.all(long_index_mat > assert_index_mat))
    # where_contract = np.argwhere(~(long_index_mat > assert_index_mat))
    # all_info = np.concatenate([where_contract, np.array([long_index_mat[where_contract[:, 1], where_contract[:, 1]]]).T], axis=1)
    # print(all_info)

    # for i in np.where(prediction == pred)[0]:
    #   ...

  def brute_force_with_np_index(self, hi, lo, cl, prediction, pred, pv_p, pv_n, last_close_price):
    n = len(cl)
    s = 0
    for i in np.where(prediction == pred)[0]:
      # print(hi)
      # print(cl[i])
      # print(pv_p)
      future_win = cl[i] + pv_p
      future_loss = cl[i] - pv_n

      pos_mass = hi >= future_win
      wh: np.ndarray = np.where(pos_mass == True)[0]
      wh = wh[wh > i]
      # print(wh)
      if wh.size == 0:
        wh = 1800
      else:
        wh = wh[0]
      neg_mass = lo <= future_loss
      wl = np.where(neg_mass == True)[0]
      wl = wl[wl > i]
      if wl.size == 0:
        wl = 1800
      else:
        wl = wl[0]
      # print()
      if wh == 1800 and wl == 1800:
        # print(-1)
        s += last_close_price - cl[i]
        ...
      elif wl <= wh:
        # print(wl)
        s -= pv_n
      elif wh < wl:
        # print(wh)
        s += pv_p

    return s

  def full_python_brute_force(self, hi, lo, cl, prediction, pred, pv_p, pv_n, last_close_price):
    print(f'full python {pv_p} {pv_n}')
    s = 0
    n = len(prediction)
    win_loss_last = []
    indexes = []
    price_mass = []
    for i in range(n):
      if prediction[i] == pred:
        future_win = cl[i] + pv_p
        future_loss = cl[i] - pv_n
        for j in range(i + 1, n):
          if lo[j] <= future_loss:
            s -= pv_n
            # print(j)
            win_loss_last.append(-1)
            indexes.append(j)
            price_mass.append(float(-pv_n))
            break
          elif hi[j] > future_win:
            s += pv_p
            # print(j)
            # print(hi[j], cl[i], pv_p, future_win)
            win_loss_last.append(1)
            indexes.append(j)
            price_mass.append(float(pv_p))
            break
          if j == n - 1:
            # print(-1)
            p = float(last_close_price - cl[i])
            s += p
            win_loss_last.append(0)
            indexes.append(j)
            price_mass.append(p)
            break
      else:
        win_loss_last.append(-2)
        indexes.append(-2)
        price_mass.append(0)
    win_loss_last = np.array(win_loss_last)
    indexes = np.array(indexes)
    print(price_mass)
    price_mass = np.array(price_mass)
    assert win_loss_last.size == indexes.size and indexes.size == price_mass.size, f"{win_loss_last.size} {indexes.size} {price_mass.size}"
    return s, win_loss_last, indexes, price_mass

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
    # print(len(self.lc_df_db))
    # input()
    self.sl_db = LCPSPVSL_DB(self.figi)
    # self.sl_db.refresh_table()

  def explore(self, *, days_size=20, explore_size=100):
    day_frame_dict = self.lc_df_db.load()
    for_val = 30
    # mi = float('inf')
    # ma = -float('inf')
    for day in list(day_frame_dict.keys())[:for_val]:
      day_frame = day_frame_dict[day]
      # ma = max(day_frame['high'].max() - day_frame['low'].min(), ma)
      self.low_cpu_check_long(day_frame, day)
      # input("END ONE DAY")
    # print(ma)


if __name__ == '__main__':
  # while_true()
  figi = 'bbg006l8g4h1'
  mp = PredictionStaticProfitValStopLossBruteForce(figi)
  mp.explore()
