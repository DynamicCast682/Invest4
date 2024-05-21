from DataBasesStruct.databases import DataBases
from Machine.Algs.alg import DEFALGARGS
from other_vars import DataBaseInfo


class PVDP(DataBases):
  columns = ['figi', 'prediction', 'min_max_id', 'last_datetime']
  table_name = 'PVDP'
  types = {}

  def __init__(self):
    database_info = DataBaseInfo(*DEFALGARGS, self.columns, self.types)
    super().__init__(table_name=self.table_name,
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
figi varchar(100) not null,
prediction int not null,
min_max_id int primary key not null,
last_datetime datetime not null
)''')
    self.stocks_connection.commit()


class PVDPArray(DataBases):
  columns = ['min_max_id', 'max_profit_val', 'min_profit_val']
  types = []

  def __init__(self):
    database_info = DataBaseInfo(*DEFALGARGS, self.columns, self.types)
    super().__init__(table_name='PVDPArray',
                     database_info=database_info)

  def dump_min_max_by_figi_prediction(self, figi: str, prediction: int, min_val: float, max_val: float):
    self.stocks_cursor.execute(
      f'insert {self.table_name} select min_max_id, {min_val}, {max_val} from {PVDP.table_name} where figi = "{figi}" and prediction = {prediction}')
    self.stocks_connection.commit()

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
min_max_id int primary key not null,
max_profit_val float not null,
min_profit_val float not null
)''')
    self.stocks_connection.commit()


if __name__ == '__main__':
  ...
  p = PVDP()
  p.dump(['some'])
  # PVDP().refresh_table()
  # PVDPArray()
