import datetime
import hashlib
import json
import logging
from types import EllipsisType
from typing import Any, Union

import numpy as np
from pandas import Timestamp

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


def timecast(time_string: str, *, tzinfo=True) -> datetime.datetime:
  if tzinfo:
    return datetime.datetime.strptime(time_string, '%Y-%m-%d %H:%M:%S').replace(tzinfo=datetime.timezone.utc)
  return datetime.datetime.strptime(time_string, '%Y-%m-%d %H:%M:%S')


if __name__ == '__main__':
  t = timecast("2024-05-20 00:00:00")
  print(t.weekday())


def timeisoformat(this_time: datetime.datetime | str) -> str:
  if type(this_time) is datetime.datetime:
    return this_time.isoformat(sep=' ').split('+')[0]
  return this_time


def save_timecast(this_time: datetime.datetime | Timestamp) -> datetime.datetime:
  if type(this_time) is datetime.datetime:
    return this_time
  if type(this_time) is Timestamp:
    return this_time.to_pydatetime()
  raise TypeError(f"{this_time=} {type(this_time)=}")


def dayselect(this_time: datetime.datetime | Timestamp) -> datetime.datetime:
  this_time: datetime.datetime = save_timecast(this_time)
  return this_time.replace(hour=0, minute=0, second=0, microsecond=0)


def minuteselect(this_time: datetime.datetime | Timestamp) -> datetime.datetime:
  this_time: datetime.datetime = save_timecast(this_time)
  return this_time.replace(second=0, microsecond=0)


def allminuteselect(this_time: datetime.datetime | Timestamp, interval: int) -> datetime.datetime:
  this_time: datetime.datetime = save_timecast(this_time)
  minute = (this_time.minute // interval) * interval

  return datetime.datetime(year=this_time.year,
                           month=this_time.month,
                           day=this_time.day,
                           hour=this_time.hour,
                           minute=minute,
                           second=0,
                           microsecond=0)


from tinkoff.invest.utils import now

if __name__ == '__main__':
  r = allminuteselect(now(), 5)
  # r.tzinfo = datetime.timezone.utc
  r.astimezone(tzinfo=datetime.timezone.utc)
  print(r.tzinfo)


# def allselect(this_time: datetime.datetime | Timestamp, interval: int) -> datetime.datetime:
#   this_time: datetime.datetime = save_timecast(this_time)
#   minute = this_time.minute // interval
#
#   return datetime.datetime(year=this_time.year,
#                            month=this_time.month,
#                            day=this_time.day,
#                            minute=minute,
#                            second=0,
#                            microsecond=0)


class PrintTest:
  def __init__(self, log_available: bool = True, message_available: bool = True, *, log_end: bool = False):
    self.log_available = log_available
    self.message_available = message_available
    self.__ilshift_storage = []
    self.log_end = log_end

  def __matmul__(self, val):
    if self.message_available:
      if type(val) is PrintTest:
        print()
      else:
        print(val, end=' ')
    return self

  def __lshift__(self, val: Any):
    if self.log_available:
      if type(val) is PrintTest:
        if val.log_end:
          ready_mass = []
          first = True
          for item in self.__ilshift_storage[::-1]:
            if first and type(item) is bool:
              ready_mass.append(" - Complete" if item else '')
              first = False
            else:
              ready_mass.append(item)
          print(*ready_mass[::-1])
          self.__ilshift_storage.clear()
        else:
          print()
      else:
        self.__ilshift_storage.append(val)
    return self

  def disable(self):
    self.message_available = False
    self.log_available = False


def test_settings(log_available=True,
                  message_available=True,
                  debug_mode=False,
                  test_mode=False):
  def wrap(func):
    def inner(cls, *args, **kwargs):
      func_name = func.__name__
      if len(func_name) >= 2:
        if func_name[0] == '_' and func_name[1] == '_':
          func_name = func_name[2:]
      key: str = func_name + '_p'
      if not hasattr(cls, key):
        setattr(cls, key, PrintTest(log_available=log_available,
                                    message_available=message_available))
      kwargs['dm'] = debug_mode
      kwargs['tm'] = test_mode

      return func(cls, *args, **kwargs)

    return inner

  return wrap


def async_test_settings(log_available=True,
                        message_available=True,
                        debug_mode=False,
                        test_mode=False):
  def wrap(func):
    async def inner(cls, *args, **kwargs):
      key: str = func.__name__ + '_p'
      if not hasattr(cls, key):
        setattr(cls, key, PrintTest(log_available=log_available,
                                    message_available=message_available))
      kwargs['dm'] = debug_mode
      kwargs['tm'] = test_mode

      return await func(cls, *args, **kwargs)

    return inner

  return wrap


system_kwargs = {'dm', 'tm'}

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class ConnectionInfo:
  def __init__(self, dbi: "DataBaseInfo"):
    ...


class DataBaseInfo:
  def __init__(self, host, port, user, password, database, columns, types):
    self.host = host
    self.port = port
    self.user = user
    self.password = password
    self.database = database
    self.columns = columns
    self.types = types

  def get_key(self):
    return self.host, self.port, self.user, self.password, self.database

  def get_all(self):
    return self.host, self.port, self.user, self.password, self.database, self.columns, self.types

  def __str__(self):
    t = self.host, self.port, self.user, self.password, self.database, self.columns, self.types
    return str(t)


def jsoncast(item: Any, *, recursion: bool = False, **kwargs):
  p = PrintTest(**DEFTRUEKWARGS)
  if type(item) is list:
    new_list = []
    for _ in item:
      new_list.append(jsoncast(_, recursion=True))

    if recursion:
      return new_list
    return json.dumps(new_list)

  elif type(item) is dict:
    result_dict = {}
    for key in item:
      result_dict[key] = jsoncast(item[key], recursion=True)
    if recursion:
      return result_dict
    return json.dumps(result_dict)

  elif type(item) is datetime.datetime:
    return f'"{timeisoformat(item)}"'

  if not recursion:
    json.loads(item)
  return item


def jsoncastnotsql(item: Any, *, recursion: bool = False, **kwargs):
  p = PrintTest(**DEFTRUEKWARGS)
  if type(item) is list:
    new_list = []
    for _ in item:
      new_list.append(jsoncastnotsql(_, recursion=True))

    if recursion:
      return new_list
    return json.dumps(new_list)

  elif type(item) is dict:
    result_dict = {}
    for key in item:
      result_dict[key] = jsoncastnotsql(item[key], recursion=True)
    if recursion:
      return result_dict
    return json.dumps(result_dict)

  elif type(item) is datetime.datetime:
    return timeisoformat(item)

  if not recursion:
    json.loads(item)
  return item


def jsondecast(byte_string: Union[bytes, str]) -> Any:
  return json.loads(byte_string)


def rightkwargs(sl: dict):
  keys = set(sl.keys() - system_kwargs)
  return dict(zip(keys, map(lambda _: sl[_], keys)))


def isDebugmode(sl: dict) -> bool:
  return sl.get('dm', False)


def isTestmode(sl: dict) -> bool:
  return sl.get('tm', False)


def to_hash(item: Union[str, bytes, EllipsisType]) -> Union[str, EllipsisType]:
  if item is ...:
    return ...
  if type(item) is str:
    return hashlib.sha256(item.encode('utf-8')).hexdigest()
  return hashlib.sha256(item).hexdigest()


def selected_one(mass: list[list]) -> list:
  rez = np.array(mass).T.tolist()
  if rez:
    return rez[0]
  return rez


class MarkTime:
  def __init__(self, message: str = 'Time -'):
    self.message = message

  def __enter__(self):
    self.st = datetime.datetime.now()

  def __exit__(self, exc_type, exc_val, exc_tb):
    self.et = datetime.datetime.now()
    print(self.message, (self.et - self.st).total_seconds())
