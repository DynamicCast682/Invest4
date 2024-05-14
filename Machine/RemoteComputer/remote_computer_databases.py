import datetime

from DataBasesStruct.databases import DataBases, DEFDBARGS
from other_vars import DataBaseInfo

DEFDBMACHINEARGS = ['127.0.0.1', 3306, 'root', 'mysql_pass', 'machine_db']


class MachineFigi(DataBases):
  columns = ['figi']
  types = {
    'figi': str
  }

  def __init__(self):
    database_info = DataBaseInfo(*DEFDBMACHINEARGS, self.columns, self.types)
    super().__init__(table_name='machine_figi',
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
figi varchar(255) not null
)
''')
    self.stocks_connection.commit()


class TwiceDb(DataBases):
  columns = ['gvap', 'profit_val', 'deal_count', 'time']
  types = {
    'gvap': float,
    'profit_val': float,
    'deal_count': int,
    'time': datetime.datetime
  }

  def __init__(self, figi: str):
    database_info = DataBaseInfo(*['127.0.0.1', 3306, 'root', 'mysql_pass', 'twice_db'],
                                 self.columns, self.types)
    super().__init__(table_name=figi,
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
gvap float not null,
profit_val float not null,
deal_count int not null,
time datetime not null
)
''')
    self.stocks_connection.commit()
