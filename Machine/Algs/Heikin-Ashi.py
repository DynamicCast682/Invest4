import datetime

import pandas as pd
import numpy as np
import ta
from pandas import Timestamp
from ta.utils import _ema, _sma
from numpy.lib.stride_tricks import sliding_window_view
from Machine.Algs.Display import Display
from scipy.signal import argrelextrema
# from Machine.PineScriptUtils import Ta
from Machine.PineScriptUtils.Ta import Color, na, pss
from other_vars import dayselect, timecast


def getMAValue(src, length, this_type, isDoubleSmooth):
  maValue = _ema(pd.Series(src), length)
  return maValue.to_numpy()


def getHAOpen(prevOpen, prevClose):
  return ((prevOpen + prevClose) / 2)


def getHAClose(o, h, l, c):
  return ((o + h + l + c) / 4)


def getHALow(o, l, c):
  return np.minimum(np.minimum(o, l), c)


def getHAHigh(o, h, c):
  return np.maximum(np.maximum(o, h), c)


def isZero(val, eps):
  return np.abs(val) < eps


def big_sum(fst, snd):
  EPS = 1e-10
  res = fst + snd
  return np.where(isZero(res, EPS), 0, np.where(~isZero(res, 10 ** -4), res, 15))


def pine_stdev(src, length):
  avg = _sma(pd.Series(src), length).to_numpy()
  sumOfSquareDeviations = []
  for i in range(length):
    s = big_sum(src[i], -avg)
    sumOfSquareDeviations.append(s ** 2)
  sumOfSquareDeviations = np.array(sumOfSquareDeviations)
  sumOfSquareDeviations = sumOfSquareDeviations.sum()
  stdev = np.sqrt(sumOfSquareDeviations / length)
  return stdev


def pine_sum(src, length):
  return np.concatenate([np.full(length - 1, np.nan), np.sum(sliding_window_view(src, window_shape=length), axis=1)])


class HeikinAshi:
  @classmethod
  def heikin_ashi(cls, frame):
    g_TimeframeSettings = 'Display & Timeframe Settings'
    time_frame = ''

    showWicks = True

    g_SmoothedHASettings = 'Smoothed HA Settings'
    smoothedHALength = 10
    smoothedMAType = 'Exponential'
    smoothedHAalmaSigma = 6
    smoothedHAalmaOffset = 0.85

    g_DoubleSmoothingSettings = 'Double-smoothed HA Settings'
    doDoubleSmoothing = True
    doubleSmoothedHALength = 10
    doubleSmoothedMAType = 'Exponential'
    doubleSmoothedHAalmaSigma = 6
    doubleSmoothedHAalmaOffset = 0.85

    doDoubleSmoothing = True

    actualOpen = frame['open'].copy()
    actualHigh = frame['high'].copy()
    actualLow = frame['low'].copy()
    actualClose = frame['close'].copy()
    actualTime = frame['time'].copy()
    smoothedMA1open = getMAValue(actualOpen, smoothedHALength, smoothedMAType, False)
    smoothedMA1high = getMAValue(actualHigh, smoothedHALength, smoothedMAType, False)
    smoothedMA1low = getMAValue(actualLow, smoothedHALength, smoothedMAType, False)
    smoothedMA1close = getMAValue(actualClose, smoothedHALength, smoothedMAType, False)

    smoothedHAClose = getHAClose(smoothedMA1open, smoothedMA1high, smoothedMA1low, smoothedMA1close)

    smoothedHAOpen: np.ndarray = smoothedMA1open
    smoothedHAOpen = np.where(na(pss(smoothedHAOpen)[1]), smoothedMA1open,
                              getHAOpen(pss(smoothedHAOpen)[1], pss(smoothedHAClose)[1]))

    smoothedHAHigh = getHAHigh(smoothedHAOpen, smoothedMA1high, smoothedHAClose)

    smoothedHALow = getHALow(smoothedHAOpen, smoothedMA1low, smoothedHAClose)

    openToPlot = smoothedHAOpen
    closeToPlot = smoothedHAClose
    highToPlot = smoothedHAHigh
    lowToPlot = smoothedHALow

    if doDoubleSmoothing:
      openToPlot = getMAValue(smoothedHAOpen, doubleSmoothedHALength, doubleSmoothedMAType, True)
      closeToPlot = getMAValue(smoothedHAClose, doubleSmoothedHALength, doubleSmoothedMAType, True)
      highToPlot = getMAValue(smoothedHAHigh, doubleSmoothedHALength, doubleSmoothedMAType, True)
      lowToPlot = getMAValue(smoothedHALow, doubleSmoothedHALength, doubleSmoothedMAType, True)

    colorBullish = 1
    colorBearish = 2
    candleColor = np.where((closeToPlot > openToPlot), colorBullish,
                           np.where((closeToPlot < openToPlot), colorBearish, -1.0))

    for i in range(len(candleColor)):
      if candleColor[i] == -1:
        if i == 0:
          candleColor[i] = np.nan
        else:
          candleColor[i] = candleColor[i - 1]

    result_candle_frame = pd.DataFrame(
      [], columns=['open', 'high', 'low', 'close', 'time', 'color']
    )
    result_candle_frame['open'] = openToPlot
    result_candle_frame['high'] = highToPlot
    result_candle_frame['low'] = lowToPlot
    result_candle_frame['close'] = closeToPlot
    result_candle_frame['color'] = candleColor
    result_candle_frame['time'] = actualTime.to_numpy()
    # print(actualTime)
    # print(len(actualClose), len(actualTime))
    # print(result_candle_frame)
    # color = candleColor
    return result_candle_frame


  def volume_flow_indicator(self, frame):
    length = 130
    coef = 0.2
    vcoef = 0.5
    signalLength = 30
    smoothVFI = False

    hi = frame['high'].to_numpy()
    lo = frame['low'].to_numpy()
    cl = frame['close'].to_numpy()
    vol = frame['volume'].to_numpy()
    x = frame['time'].to_numpy()
    hlc3 = (hi + lo + cl) / 3
    dis = Display()

    def ma(x, y) -> np.ndarray:
      if smoothVFI:
        return _sma(x, y).to_numpy()
      return x

    typical = hlc3
    # print(typical)
    inter = np.log(typical) - np.log(pss(typical)[1])
    # inter = inter[1:]
    # dis.add_line(x, inter)
    # print(inter)
    # vinter = pine_stdev(inter, 30)
    # print(np.any(np.isnan(inter)))
    vinter = np.concatenate([np.full(29, np.nan), np.std(sliding_window_view(inter, window_shape=30), axis=1)])

    # print(vinter)
    cutoff = coef * vinter * cl
    # dis = Display()
    # dis.add_line(self.ft, coef)
    # dis.add_line(self.ft, cutoff)

    # dis.add_line(self.ft, vinter)

    # print(cutoff)
    # dis.add_line(x, cutoff)
    vave = pss(_sma(pd.Series(vol), length).to_numpy())[1]
    # dis.add_line(self.ft, vave)
    # print(vave)
    # dis.add_line(x, vave)
    vmax = vave * vcoef
    # dis.add_line(self.ft, vmax)
    vc = np.where(vol < vmax, vol, vmax)

    mf = typical - pss(typical)[1]
    vcp = np.where(mf > cutoff, vc, np.where(mf < -cutoff, -vc, 0))
    # print(vcp)
    vfi = ma(pine_sum(vcp, length) / vave, 3)
    vfima = _ema(pd.Series(vfi), signalLength).to_numpy()
    d = vfi - vfima
    # dis.add_line(x, vfima, fillcolor='orange')
    # dis.add_line(x, vfi, fillcolor='green')
    # dis.display(day_mask)
    # dis.add_line(self.ft, vcp)
    # dis.add_line(self.ft, pine_sum(vcp, length))

    # dis.add_line(self.ft, vfima, fillcolor='orange')
    # dis.add_line(self.ft, vfi, fillcolor='green')
    # dis.display(self.see_mask)
    return vfima, vfi

  def main(self, frame, day):

    ema200 = _ema(frame['close'].copy(), 200)

    hi = frame['high'].copy().to_numpy()
    lo = frame['low'].copy().to_numpy()
    cl = frame['close'].copy().to_numpy()
    op = frame['open'].copy().to_numpy()
    l = len(frame)
    f_time = frame['time'].copy().to_numpy()
    self.ft = f_time

    day_mask_ = (day <= frame['time']) & (frame['time'] < (day + datetime.timedelta(days=1)))
    bias_time = datetime.timedelta(hours=3)
    # timecast()
    MAX_time = f_time[day_mask_].max().to_pydatetime()
    MIN_time = f_time[day_mask_].min().to_pydatetime()
    MAX_see_time = MAX_time - bias_time
    MIN_see_time = MIN_time + bias_time
    # print(f_time[day_mask_].max().to_pydatetime(), MAX_time)
    # print(MIN_time, MAX_time)

    day_mask = (MIN_time <= f_time) & (f_time <= MAX_time)
    self.see_mask = (MIN_see_time <= f_time) & (f_time <= MAX_see_time)

    orange, green = self.volume_flow_indicator(frame)
    ha = self.heikin_ashi(frame)

    # print(np.any(day_mask == True))

    time_not_buy = Timestamp(MAX_time - datetime.timedelta(hours=2))

    trade_time = (f_time <= time_not_buy) & day_mask
    not_trade_time = ~trade_time
    where_index_trade = np.where(trade_time)[0]
    first_trade_index = where_index_trade[0]
    last_trade_index = where_index_trade[-1]
    last_close_price = cl[last_trade_index]
    hi[not_trade_time] = last_close_price
    lo[not_trade_time] = last_close_price
    cl[not_trade_time] = last_close_price
    op[not_trade_time] = last_close_price
    min_op_cl = np.minimum(op, cl)
    slow_ema = (np.array(_ema(_ema(pd.Series(min_op_cl), 5), 5).to_list()))

    not_trade_time = np.array(not_trade_time)

    dis = Display()

    ha_hi = ha['high']

    low_hi_ema200 = lo > ema200
    lo_hi_ha = lo > ha_hi
    # dis.add_scatter(f_time, np.where(lo_hi_ha, slow_ema, np.nan), fillcolor='pink')
    bear_candle = cl > op
    # dis.add_scatter(f_time, np.where(bear_candle, slow_ema, np.nan), fillcolor='pink')
    green_hi_orange = green > orange
    # dis.add_scatter(f_time, np.where(green_hi_orange, slow_ema, np.nan), fillcolor='pink')
    orange_hi_0 = orange > 0
    # print((orange[day_mask] > 0).sum())
    # print(orange[(timecast("2024-05-29 13:00:00") <= f_time) & (f_time <= timecast("2024-05-29 13:52:00"))])
    # dis.add_scatter(f_time, np.where(orange_hi_0, slow_ema - 3, np.nan), fillcolor='blue')

    # long_diff = slow_ema

    local_minimum = self.local_extremes(slow_ema)

    # print(local_minimum)
    # dis.add_line(f_time, local_minimum, fillcolor='yellow')

    dis.add_candles(frame)
    # dis.add_line(f_time, slow_ema, fillcolor='blue')
    # dis.add_line(f_time, ema200, fillcolor='blue')
    # dis.add_line(f_time, local_minimum, fillcolor='gray')

    # r = argrelextrema(diff_ema, np.less)[0]
    # p = np.full(len(diff_ema), np.nan)
    # p[r] = 1
    # p *= diff_ema
    # print(p)
    # dis.add_scatter(f_time, p, fillcolor='purple')
    # input()

    long_conditions = trade_time & low_hi_ema200 & lo_hi_ha & bear_candle & green_hi_orange & orange_hi_0
    # dis.add_line(f_time, np.where(long_conditions, ema200, np.nan), fillcolor='pink')
    long_stop_loss = local_minimum
    long_neg_profit_val = cl - long_stop_loss
    long_take_profit = cl + long_neg_profit_val * 1.5
    long_pos_profit_val = long_neg_profit_val * 1.5

    dis.add_candles(ha)
    dis.add_scatter(f_time, np.where(long_conditions, cl, np.nan), fillcolor='orange')
    dis.add_scatter(f_time, np.where(long_conditions, long_take_profit, np.nan), fillcolor='green')
    dis.add_scatter(f_time, np.where(long_conditions, long_stop_loss, np.nan), fillcolor='red')

    dis.display(self.see_mask)  # & (f_time > timecast("2024-06-03 20:00:00")
    range_array = np.arange(l)

    s = 0
    for i in range(first_trade_index, last_trade_index + 1):
      if long_conditions[i]:
        where_profit = np.where((hi > long_take_profit[i]) & (i < range_array))[0]
        where_loss = np.where((lo < cl[i]) & (i < range_array))[0]
        if where_profit.size == 0 and where_loss.size == 0:
          s += last_close_price - cl[i]
          continue
        if where_profit.size == 0:
          # loss win
          s -= long_neg_profit_val[i]
          continue
        if where_loss.size == 0:
          # profit win
          s += long_pos_profit_val[i]
          continue
        profit_index = where_profit[0]
        loss_index = where_loss[0]
        if profit_index < loss_index:
          s += long_pos_profit_val[i]
        else:
          s -= long_neg_profit_val[i]
    print(s)
    input()
    return s

  def local_extremes(self, src):
    moc_diff_ = np.concatenate([np.array([np.nan]), np.diff(src)])
    # moc_diff[(-1 <= moc_diff) & (moc_diff < 0)] = -1
    # moc_diff = [moc_diff_[0]]
    # for i in range(1, len(moc_diff_)):
    #   if (-1 <= moc_diff_[i]) and (moc_diff_[i] < 0):
    #     moc_diff.append(moc_diff_[-1])
    sl = sliding_window_view(moc_diff_, window_shape=6)
    if_local = ((np.sum(sl[:, 0:3], axis=1)) < -0.5) & ((np.sum(sl[:, 3:6], axis=1)) > 0.5)
    if_local = np.concatenate([np.array([np.nan, np.nan]), if_local, np.array([np.nan, np.nan, np.nan])])
    # print(if_local)

    if_local_index = np.where(if_local == True)[0]
    src_local = if_local * src
    sp = np.split(src_local, if_local_index)
    mass_to_concat = [sp[i] * (sp[i] != 0) + sp[i][0] * (sp[i] == 0) for i in range(len(sp))]
    # print(mass_to_concat)
    return np.concatenate(mass_to_concat)
    # moc_diff = 1 * (moc_diff > 0) - 1 * (moc_diff < 0)
    # lo_diff[lo_diff == 0] = np.nan
    # moc_diff_r = np.concatenate([moc_diff[1:], np.array([np.nan])])
    # is_local_minimum = moc_diff_r > moc_diff
    # r = np.nan
    # ls = len(src)
    # mass = []
    # print(np.where(moc_diff == -1)[0])

    # return np.concatenate(
    #   [np.arange(x.size) == 0 if (np.where(x == 1)[0].size != 0) else np.full(x.size, False)
    #    for x in np.split(moc_diff, np.where(moc_diff == -1)[0])]
    # )

  def explore(self):
    frame = pd.read_csv('last_csv.csv', dtype={
      'open': 'float64',
      'high': 'float64',
      'low': 'float64',
      'close': 'float64',
      'volume': 'int64',
    }, parse_dates=True)
    del frame['Unnamed: 0']
    frame['time'] = frame['time'].map(pd.Timestamp)
    days = frame['time'].map(lambda x: dayselect(x)).drop_duplicates().sort_values(ascending=False)
    # print(days)
    for i in range(min(30, len(days))):
      if i in list(range(0, 4)):
        continue
      # day_mask = ((last_day - datetime.timedelta(days=1)) <= frame['time']) & (frame['time'] < last_day)
      day = days.iat[i]
      print(day)
      self.main(frame, day)


if __name__ == '__main__':
  h = HeikinAshi()
  h.explore()
  # frame = pd.read_csv('last_csv.csv', dtype={
  #   'open': 'float64',
  #   'high': 'float64',
  #   'low': 'float64',
  #   'close': 'float64',
  #   'volume': 'int64',
  # }, parse_dates=True)
  # del frame['Unnamed: 0']
  # frame['time'] = frame['time'].map(pd.Timestamp)
  # last_day = dayselect(frame['time'].max())
  # frame = frame[((last_day - datetime.timedelta(days=1)) < frame['time']) & (frame['time'] < last_day)]
  # print(frame['time'])
  # ha = HeikinAshi.heikin_ashi(frame)
  # dis = Display()
  # fl = HeikinAshi.volume_flow_indicator(frame, last_day)
  # dis.add_candles(frame)
  # dis.add_candles(ha)
  # dis.add_line(frame['time'], fl[0])
  # dis.add_line(frame['time'], fl[1])
  # print(ha['time'])
  # print(ha['close'])
  # dis.add_line(ha['time'], ha['close'].to_numpy())
  # dis.display()
  # dis.add_candles(frame.tail(720))
  # target = heikin_ashi(frame.tail(120))
  # print(target['close'])
  # print(target['open'])

  # dis.add_candles()
  # dis.display()
