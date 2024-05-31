import abc
import copy
import datetime
import logging
import random
from abc import abstractmethod
from string import ascii_lowercase, ascii_uppercase
from typing import Union, Tuple, Any, Dict

import numpy as np
import pandas as pd
from pandas import Timestamp

from math import ceil, isclose, floor
import pymysql

from other_vars import async_test_settings, PrintTest, isTestmode, minuteselect, test_settings, rightkwargs, \
  DataBaseInfo, timeisoformat, save_timecast, selected_one

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class RandomValues:

  @classmethod
  @test_settings(log_available=False, message_available=False)
  def random_float(cls,
                   start_val: float = 0.0,
                   end_val: float = 100.0,
                   accuracy: int = 3,
                   **kwargs):
    start_val = ceil(start_val * 10 ** accuracy) / (10 ** accuracy)
    end_val = floor(end_val * 10 ** accuracy) / (10 ** accuracy)
    c = int((end_val - start_val) // (0.1 ** accuracy))
    cls.random_float_p @ f'{start_val=} {end_val=} {c=}' @ e
    r = (start_val + (0.1 ** accuracy) * random.randint(0, c))
    return r

  @staticmethod
  def random_int(start_val: int = 0,
                 end_val: int = 100):
    return random.randint(start_val, end_val)

  @staticmethod
  def random_datetime():
    return datetime.datetime(year=random.randint(1990, 2500),
                             month=random.randint(1, 11),
                             day=random.randint(1, 20))

  @staticmethod
  def random_bool():
    return bool(random.randint(0, 1))

  @staticmethod
  def random_str():
    st = ascii_lowercase + ascii_uppercase
    l = len(st) - 1
    return ''.join([st[random.randint(0, l)] for i in range(10)])

  def random_value(self: "DataBases", val_name: str):
    this_type: type = self.types[val_name]
    if this_type is float:
      return self.random_float()
    elif this_type is int:
      return self.random_int()
    elif this_type is datetime.datetime:
      return self.random_datetime()
    elif this_type is bool:
      return self.random_bool()
    elif this_type is str:
      return self.random_str()
    else:
      raise AssertionError(f'{this_type=}')


class DataBaseRandomFill(RandomValues):
  dbrfp = PrintTest(**DEFFALSEKWARGS)

  @abstractmethod
  def __init__(self: "DataBases", types: list):
    self.types = types

  @test_settings(debug_mode=False and DEBUGMODE, test_mode=False and TESTMODE)
  def random_fill(self: "DataBases", val: int = 1, **kwargs: Dict[str, list]):
    if isTestmode(kwargs):
      for _ in rightkwargs(kwargs):
        assert val == len(kwargs[_])
    rez_dict_mass = []
    include = set(self.columns)
    exclude = set(rightkwargs(kwargs).keys())
    for v in range(val):
      rez_dict = {}
      self.random_fill_p @ rightkwargs(kwargs) @ e
      rez_dict.update({_: kwargs[_][v] for _ in rightkwargs(kwargs)})

      for _ in list(include - exclude):
        rez_dict[_] = self.random_value(_)
      rez_dict_mass.append(rez_dict)

    rez_mass = []
    for rez_dict in rez_dict_mass:
      rez_mass.append([])
      for column in self.columns:
        rez_mass[-1].append(rez_dict[column])
      self.dump(rez_mass)


DEFDBARGS = ['127.0.0.1', 3306, 'root', 'mysql_pass', 'speed_test']


class DataBases(DataBaseRandomFill):
  @classmethod
  @test_settings(**DEFTRUEKWARGS)
  def get_cursor_and_connection(cls, host, port, user, password, database, **kwargs):
    stocks_connection = pymysql.connect(
      host=host,
      port=port,
      user=user,
      password=password,
      database=database,
      cursorclass=pymysql.cursors.Cursor
    )
    stocks_cursor = stocks_connection.cursor()
    # cls.get_cursor_and_connection_p @ f'cursor_and_connection' @ e
    # cls.get_cursor_and_connection_p @ f'inner {id(stocks_cursor)=} {id(stocks_connection)=}' @ e
    return stocks_cursor, stocks_connection

  p = PrintTest(**DEFTRUEKWARGS)

  @abstractmethod
  def __init__(self,
               *,
               table_name: str,
               database_info: DataBaseInfo
               ):

    if database_info.columns is None:
      columns = []
    if database_info.types is None:
      types = []
    self.types = database_info.types
    self.columns = database_info.columns
    self.table_name = table_name
    self.host, self.port, self.user, self.password, self.database = database_info.get_key()
    self.stocks_cursor, self.stocks_connection = self.get_cursor_and_connection(self.host, self.port, self.user,
                                                                                self.password, self.database)
    # self.p @ f'{id(self.stocks_cursor)=} {id(self.stocks_connection)=}' @ e
    self.create_table()
    super().__init__(database_info.types)

  def load_unique(self, columns: list[str], params=''):
    self.stocks_cursor.execute(f'''select distinct {', '.join(columns)} from {self.table_name} {params}''')
    return self.stocks_cursor.fetchall()

  @staticmethod
  def check_unique(view_df: pd.DataFrame) -> int:
    ...

  @staticmethod
  def select_unique(view_df: pd.DataFrame):
    ...

  @abstractmethod
  def create_table(self):
    ...

  def load(self, *, params='', select: str = '*') -> tuple[tuple, ...]:
    main_params = ''
    self.stocks_cursor.execute(
      f'select {select} from {self.table_name} {main_params} ' + params)
    return self.stocks_cursor.fetchall()

  @test_settings(message_available=True and MESSMODE)
  def dump(self, this_values: list[list], **kwargs):
    values = copy.deepcopy(this_values)
    for i in range(len(values)):
      for j in range(len(values[0])):
        match values[i][j]:
          case datetime.datetime():
            values[i][j] = timeisoformat(values[i][j])
          case Timestamp():
            values[i][j] = timeisoformat(save_timecast(values[i][j]))

    b = 100_000
    for i in range(0, len(values), b):
      d = values[i:i + b]
      str_values = str(d).replace('[', '(').replace(']', ')').replace("'", '"').replace('False', 'false').replace(
        'True', 'true')[1:-1]

      ex_command = f'insert {self.table_name}({", ".join(self.columns)}) values ' + str_values
      # self.dump_p @ ex_command @ e
      self.stocks_cursor.execute(ex_command)

    self.stocks_connection.commit()

  @classmethod
  def quo(cls, something, q=False):
    if q:
      return f"`{something}`"
    match something:
      case datetime.datetime():
        return f"'{timeisoformat(something)}'"

      case str():
        return f"'{something}'"

    return something

  @test_settings(test_mode=True and TESTMODE)
  def change(self, set_sl: dict, params: str, **kwargs):
    for key in set_sl.keys():
      st = f'update {self.quo(self.table_name, True)} set {self.quo(key, True)} = {self.quo(set_sl[key])} where {params}'
      self.change_p @ st @ e
      self.stocks_cursor.execute(st)
    self.stocks_connection.commit()

  @test_settings(test_mode=True and TESTMODE)
  def add_column(self, column_name: str, column_params: str, **kwargs):
    try:
      self.stocks_cursor.execute(f'alter table {self.table_name} add column {column_name} {column_params}')
      self.stocks_connection.commit()
    except:
      self.add_column_p @ 'column add error' @ e

  def drop_table(self):
    self.stocks_cursor.execute(f'drop table if exists {self.table_name}')
    self.stocks_connection.commit()

  def delete_data(self):
    self.stocks_cursor.execute(f'drop table if exists {self.table_name}')
    self.create_table()
    self.stocks_connection.commit()

  def delete(self, params):
    self.stocks_cursor.execute(f'delete from {self.table_name} where {params}')
    self.stocks_connection.commit()

  def get_tables(self):
    self.stocks_cursor.execute(f'show tables')
    return selected_one(self.stocks_cursor.fetchall())



  def delete_and_dump(self, values: list[list]):
    input(f"CONFIRM DELETE {self.table_name}")
    self.delete_data()
    self.dump(values)

  def refresh_table(self):
    input(f"CONFIRM DELETE {self.table_name}")
    self.stocks_cursor.execute(f'drop table if exists {self.table_name}')
    self.stocks_connection.commit()
    self.create_table()

  def refresh_cursor(self):
    self.stocks_cursor.close()
    self.stocks_cursor = self.stocks_connection.cursor()

  @classmethod
  def copy_table(cls, new_table_name: str, copy_db: "DataBases"):
    this = DataBases(table_name=new_table_name,
                     database_info=DataBaseInfo(*DEFDBARGS, copy_db.columns, copy_db.types))
    # this.delete_table()
    this.stocks_cursor.execute(f'create table {new_table_name} like {copy_db.table_name}')
    this.stocks_cursor.execute(f'insert into {new_table_name} select * from {copy_db.table_name}')
    this.stocks_connection.commit()


if __name__ == "__main__":
  ...
