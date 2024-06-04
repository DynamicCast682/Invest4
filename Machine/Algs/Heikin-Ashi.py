import datetime

import pandas as pd
import numpy as np
import ta
from ta.utils import _ema, _sma
from numpy.lib.stride_tricks import sliding_window_view
from Machine.Algs.Display import Display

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

  @classmethod
  def volume_flow_indicator(cls, frame):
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
    # print(cutoff)
    # dis.add_line(x, cutoff)
    vave = pss(_sma(pd.Series(vol), length).to_numpy())[1]
    # print(vave)
    # dis.add_line(x, vave)
    vmax = vave * vcoef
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
    return vfima, vfi

  def main(self, frame, day):
    hi = frame['high'].to_numpy()
    lo = frame['low'].to_numpy()
    cl = frame['close'].to_numpy()
    op = frame['open'].to_numpy()
    min_op_cl = np.minimum(op, cl)

    ema200 = _ema(cl, 200)
    ema20 = _ema(cl, 20)

    ha = self.heikin_ashi(frame)
    ha_hi = ha['high']
    orange, green = self.volume_flow_indicator(frame)

    low_hi_ema200 = lo > ema200
    lo_hi_ha = lo > ha_hi
    bear_candle = cl > op
    green_hi_orange = green > orange
    orange_hi_0 = orange > 0

    lo_diff = np.concatenate([np.array([np.nan]), np.diff(lo)])
    lo_diff[lo_diff < 0] = -1
    lo_diff[lo_diff > 0] = 1
    lo_diff[lo_diff == 0] = np.nan
    lo_diff_r = np.concatenate([lo_diff[1:], np.array([np.nan])])
    is_local_minimum = lo_diff_r > lo_diff
    local_minimum = self.local_extremes(min_op_cl, is_local_minimum)

    long_conditions = low_hi_ema200 & lo_hi_ha & bear_candle & green_hi_orange & orange_hi_0


  def local_extremes(self, src, is_local):
    r = np.nan
    mass = []
    for i in range(len(src)):
      if is_local[i]:
        mass.append(r)
        r = src[i]
        continue
      mass.append(r)
    return np.array(mass)

  def explore(self):
    day_mask = ((day - datetime.timedelta(days=1)) < frame['time']) & (frame['time'] < day)








if __name__ == '__main__':
  frame = pd.read_csv('last_csv.csv', dtype={
    'open': 'float64',
    'high': 'float64',
    'low': 'float64',
    'close': 'float64',
    'volume': 'int64',
  }, parse_dates=True)
  del frame['Unnamed: 0']
  frame['time'] = frame['time'].map(pd.Timestamp)
  last_day = dayselect(frame['time'].max())
  # frame = frame[((last_day - datetime.timedelta(days=1)) < frame['time']) & (frame['time'] < last_day)]
  # print(frame['time'])
  ha = HeikinAshi.heikin_ashi(frame)
  # dis = Display()
  fl = HeikinAshi.volume_flow_indicator(frame, last_day)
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
