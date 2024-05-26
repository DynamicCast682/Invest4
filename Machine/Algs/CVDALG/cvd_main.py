import ta as python_ta


class ta:
  @classmethod
  def ema(cls, *args, **kwargs):
    return python_ta.wrapper.EMAIndicator(*args, **kwargs).ema_indicator()

  @classmethod
  def sma(cls, *args, **kwargs):
    return python_ta.wrapper.SMAIndicator(*args, **kwargs).sma_indicator()

  @classmethod
  def macd(cls, close):
    src = close
    sma_source = "EMA"
    sma_signal = "EMA"
    show_Hist = True
    fast_length = 12
    slow_length = 26
    signal_length = 9

    if sma_source == "SMA":
      fast_ma = ta.sma(src, fast_length)
      slow_ma = ta.sma(src, slow_length)
    else:
      fast_ma = ta.ema(src, fast_length)
      slow_ma = ta.ema(src, slow_length)

    macd = fast_ma - slow_ma
    if sma_signal == "SMA":
      signal = ta.sma(macd, signal_length)

    else:
      signal = ta.ema(macd, signal_length)


    hist = macd - signal
    rez = show_Hist * hist

