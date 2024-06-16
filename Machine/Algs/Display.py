import numpy as np
import pandas as pd
import plotly.graph_objs as go


def pre_display(func):
  def inner(self, *args, **kwargs):
    self.funcs.append(getattr(self, f'_{func.__name__}'))
    self.func_args.append(args)
    self.func_kwargs.append(kwargs)

  return inner


class Display:
  def __init__(self):
    self.data = []
    self.funcs = []
    self.func_args = []
    self.func_kwargs = []

  @pre_display
  def add_candles(self, *args, **kwargs):
    ...

  def _add_candles(self, target):
    self.data.append(go.Candlestick(x=target['time'],
                                    open=target['open'],
                                    high=target['high'],
                                    low=target['low'],
                                    close=target['close']
                                    )
                     )

  @pre_display
  def add_line(self, *args, **kwargs):
    ...

  def _add_line(self, x, y, fillcolor=''):
    if fillcolor:
      self.data.append(go.Scatter(x=x, y=y, line={'color': fillcolor}, mode='lines'))
    else:
      self.data.append(go.Scatter(x=x, y=y, mode='lines'))

  @pre_display
  def add_scatter(self, *args, **kwargs):
    ...

  def _add_scatter(self, x, y, fillcolor=None, width=None):
    line = {}
    if fillcolor is not None:
      line.update({'color': fillcolor})
    if width is not None:
      line.update({'width': width})
    else:
      line.update({'width': 12})
    self.data.append(go.Scatter(x=x, y=y, mode='markers', line=line))

  def display(self, mask=None):
    length_mass = []
    if mask is not None:
      for i in range(len(self.funcs)):
        new_args = []
        for ar in self.func_args[i]:
          # print(self.funcs[i].__name__, ar[mask])
          pre_ar = None
          if type(ar) is pd.Series:
            pre_ar = np.array(ar.to_list())
          else:
            pre_ar = ar
          pre_ar = pre_ar[mask]
          length_mass.append(len(pre_ar))
          # print(pre_ar)
          new_args.append(pre_ar)
        self.funcs[i](*new_args, **self.func_kwargs[i])
    else:
      for i in range(len(self.funcs)):
        self.funcs[i](*self.func_args[i], **self.func_kwargs[i])
    if length_mass:
      length_mass = np.array(length_mass)
      fl = length_mass[0]
      assert np.all(fl == length_mass), f'{length_mass}'
    fig = go.Figure(data=self.data)
    fig.show()
