import os.path
import pickle
from typing import Callable


class FastDb:
  def __init__(self, file_way: str, count: int, data_create_func: Callable,
               func_args: list | tuple, func_kwargs: dict):
    self.file_way = file_way
    self.count = count
    self.data_create_func = data_create_func
    self.func_args = func_args
    self.func_kwargs = func_kwargs

  def get_dat(self):
    with open(self.file_way, 'rb') as file:
      return pickle.load(file)

  def put_dat(self, info):
    with open(self.file_way, 'wb') as file:
      pickle.dump(info, file)

  def check(self):
    if not os.path.exists(self.file_way):
      self.put_dat([-1, -1])

  def start(self):
    self.check()
    data = self.get_dat()
    if data[0] == -1 or data[0] != self.count:
      result = self.data_create_func(*self.func_args, **self.func_kwargs)
      self.put_dat([self.count, result])
      return result
    return data[1]


def fastdb(file_way: str, count: int):
  def inner_dec(func):
    def inner(*args, **kwargs):
      fast_db_ex = FastDb(file_way, count, func, args, kwargs)

      return fast_db_ex.start()
    return inner
  print(inner_dec)
  return inner_dec
