import datetime

import numpy as np
import pandas as pd

from DataBasesStruct.databases import DEFDBARGS, DataBases
from DataBasesStruct.ex_database import ExDataBase
from other_vars import PrintTest, test_settings, rightkwargs, DataBaseInfo

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class MetaStocksDBCache(type):
  __meta_db_storage = {}

  def __call__(cls: "StockDataBase",
               table_name: str,
               *,
               database_info: DataBaseInfo = None) -> "StockDataBase":

    if database_info is None:
      database_info = DataBaseInfo(*DEFDBARGS, cls.columns, cls.types)
    key = database_info.get_key()
    if key not in MetaStocksDBCache.__meta_db_storage:
      obj = object.__new__(cls)
      obj.__init__(table_name,
                   database_info=database_info)
      MetaStocksDBCache.__meta_db_storage[key] = obj
    return MetaStocksDBCache.__meta_db_storage[key]


class StockDataBase(DataBases, metaclass=MetaStocksDBCache):
  columns = ['open', 'high', 'low', 'close', 'volume', 'time']
  types = {
    'open': float,
    'high': float,
    'low': float,
    'close': float,
    'volume': float,
    'time': datetime.datetime
  }

  def __init__(self,
               figi: str,
               *,
               database_info: DataBaseInfo,
               ):
    self.figi = figi
    super().__init__(table_name=figi,
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
open float not null,
high float not null,
low float not null,
close float not null,
volume float not null,
time datetime not null
)''')
    self.stocks_connection.commit()

  @staticmethod
  def select_unique(view_df: pd.DataFrame):
    return view_df.drop_duplicates(subset=['time'])

  @staticmethod
  def check_unique(view_df: pd.DataFrame) -> int:
    check = view_df.loc[:, ['time', 'open']].groupby('time').count()
    check_b = np.any(check['open'] != 1)
    if check_b:
      return (check['open'] != 1).sum()
    return 0

  @test_settings(message_available=True and MESSMODE)
  def make_unique_and_asc(self, **kwargs):
    d = self.select_unique(pd.DataFrame(self.load(params='order by time asc'), columns=self.columns)).to_numpy()
    self.make_unique_and_asc_p @ len(d) @ e
    self.delete_and_dump(d.tolist())
    self.make_unique_and_asc_p @ len(self.load()) @ e
    # self.make_unique_and_asc_p @  @ e

  @test_settings(message_available=True and MESSMODE)
  def check_asc(self, **kwargs):
    without_asc = self.load(select='time')
    with_asc = self.load(params='order by time asc', select='time')
    # print(with_asc)
    # print(pd.DataFrame(without_asc, columns=['time']).loc[:, 'time'].dtype)
    without_asc_series = pd.DataFrame(without_asc, columns=['time'])['time']
    with_asc_series = pd.DataFrame(with_asc, columns=['time'])['time']
    self.check_asc_p @ f'{without_asc_series.dtype}' @ e
    self.check_asc_p @ f'{with_asc_series.dtype}' @ e
    d = with_asc_series != without_asc_series
    if np.any(d):
      self.check_asc_p @ without_asc_series.iloc[:4] @ e
      self.check_asc_p @ with_asc_series.iloc[:4] @ e
      self.check_asc_p @ d[d].index @ e
      return False
    return True


if __name__ == "__main__":
  if TESTMODE:
    f = StockDataBase("bbg006l8g4h1")
    print(f.check_asc())
    # print(f.make_unique_and_asc())
