import plotly.graph_objs as go


def pre_display(func):
  def inner(self, *args, **kwargs):
    print(func.__name__)
    self.funcs.append(getattr(self, f'_{func.__name__}'))
    print(args)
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

  @pre_display
  def add_line(self, *args, **kwargs):
    ...

  def _add_candles(self, target):
    self.data.append(go.Candlestick(x=target['time'],
                                    open=target['open'],
                                    high=target['high'],
                                    low=target['low'],
                                    close=target['close']
                                    )
                     )

  def _add_line(self, x, y, fillcolor=''):
    if fillcolor:
      self.data.append(go.Scatter(x=x, y=y, line={'color': fillcolor}))
    else:
      self.data.append(go.Scatter(x=x, y=y))

  def display(self, mask=None):
    if mask is not None:
      for i in range(len(self.funcs)):
        new_args = []
        for ar in self.func_args[i]:
          print(ar)
          new_args.append(ar[mask])
        self.funcs[i](*new_args, **self.func_kwargs[i])
    else:
      for i in range(len(self.funcs)):
        self.funcs[i](*self.func_args[i], **self.func_kwargs[i])
    fig = go.Figure(data=self.data)
    fig.show()
