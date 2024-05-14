
import datetime

import numpy as np
import pandas as pd

from DataBasesStruct.databases import DEFDBARGS, DataBases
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


class MetaExDBCache(type):
  __meta_db_storage = {}

  def __call__(cls: "ExDataBase",
               *,
               table_name: str = 'ex_db',
               database_info: DataBaseInfo = None) -> "ExDataBase":
    columns = ['gvap', 'minupval', 'mindownval', 'profit_val', 'prediction_sum', 'time', 'deal_count', 'id']
    types = {
      'gvap': float,
      'minupval': int,
      'mindownval': int,
      'profit_val': float,
      'prediction_sum': int,
      'time': datetime.datetime,
      'deal_count': int,
      'id': int
    }
    if database_info is None:
      database_info = DataBaseInfo(*DEFDBARGS, columns, types)
    key = database_info.get_key()
    if key not in MetaExDBCache.__meta_db_storage:
      obj = object.__new__(cls)
      obj.__init__(table_name=table_name,
                   database_info=database_info)
      MetaExDBCache.__meta_db_storage[key] = obj
    return MetaExDBCache.__meta_db_storage[key]


class ExDataBase(DataBases, metaclass=MetaExDBCache):
  def __init__(self,
               *,
               table_name: str = None,
               database_info: DataBaseInfo = None):

    super().__init__(table_name=table_name, database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
gvap float not null,
minupval int not null,
mindownval int not null,
profit_val float not null,
prediction_sum int not null,
time datetime not null
)''')
    self.stocks_connection.commit()


if __name__ == '__main__':
  # ExDataBase.copy_table('copy_ex_db', ExDataBase())
  ExDataBase().add_column('deal_count', 'int')
  # if TESTMODE:
  #   f = ExDataBase()
  #   s = ExDataBase()
  #   assert id(f) == id(s)
