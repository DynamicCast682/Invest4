import numpy as np
from ta.utils import _ema


class Color:
  @classmethod
  def rgb(cls, *args):
    ...


class pss:
  def __init__(self, src):
    self.src = src

  def __getitem__(self, c) -> np.ndarray:
    return np.concatenate([np.full(c, np.nan), self.src])[:-c]


def na(src):
  return np.isnan(src)

# class Ta:
#   @classmethod
#   def ema(cls, src, length):
#     return _ema(src, length)
