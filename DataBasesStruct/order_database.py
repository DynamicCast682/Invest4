import numpy as np

from DataBasesStruct.databases import DataBases, DEFDBARGS
from other_vars import DataBaseInfo, PrintTest

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


# class OrderDataBase(DataBases):
#   columns = ['order_id', 'alg_name']
#   type = {
#     'order_id': str,
#     'alg_name': str,
#   }
#
#   def __init__(self):
#     database_info = DataBaseInfo(*DEFDBARGS, self.columns, self.type)
#     super().__init__(table_name='orders',
#                      database_info=database_info)
#
#   def create_table(self):
#     self.stocks_cursor.execute(f'''
# create table if not exists {self.table_name}
# (
# order_id varchar(100) not null,
# alg_name varchar(100) not null
# )''')
#     self.stocks_connection.commit()
#
#   def select(self, alg_name: str) -> list:
#     t = np.array(self.load(params=f'where `alg_name` = {self.quo(alg_name)}', select='order_id')
#                  ).T.tolist()
#     if t:
#       return t[0]
#     return t


class MarketOrderStart(DataBases):
  columns = ['order_id', 'alg_name']
  type = {
    'order_id': str,
    'alg_name': str,
  }

  def __init__(self):
    database_info = DataBaseInfo(*DEFDBARGS, self.columns, self.type)
    super().__init__(table_name='market_order_start',
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
order_id varchar(100) not null,
alg_name varchar(100) not null
)''')
    self.stocks_connection.commit()


class LimitOrderEnd(DataBases):
  columns = ['order_id', 'alg_name', 'market_order_id']
  type = {
    'order_id': str,
    'alg_name': str,
    'market_order_id': str
  }

  def __init__(self):
    database_info = DataBaseInfo(*DEFDBARGS, self.columns, self.type)
    super().__init__(table_name='limit_order_end',
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
order_id varchar(100) not null,
alg_name varchar(100) not null,
market_order_id varchar(100) not null,
)''')
    self.stocks_connection.commit()


if __name__ == "__main__":
  if TESTMODE:
    odb = OrderDataBase()
    # odb.random_fill(10)

    print(odb.select('BcMSQMAkGC'))
