import uuid

import numpy as np
import pandas as pd

from DataBasesStruct.databases import DataBases
from Machine.Algs.alg import DEFALGARGS
from other_vars import DataBaseInfo, PrintTest, test_settings

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(message_available=MESSMODE)
le = PrintTest(log_available=LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}

class PVDPCPU(DataBases):
  columns = ['figi', 'prediction', 'last_datetime', 'min_profit_val', 'max_profit_val']
  table_name = 'PVDPCPU'
  types = {}

  def __init__(self):
    database_info = DataBaseInfo(*DEFALGARGS, self.columns, self.types)
    super().__init__(table_name=PVDPCPU.table_name,
                     database_info=database_info)

  def create_table(self):
    self.stocks_cursor.execute(f'''
create table if not exists {self.table_name}
(
figi varchar(100) not null,
prediction int not null,
last_datetime datetime not null,
min_profit_val float not null,
max_profit_val float not null
)''')
    self.stocks_connection.commit()



  @test_settings(message_available=MESSMODE)
  def dump_mmp(self, figi, dayselect_datetime, min_series, max_series, prediction_series, **kwargs):
    rez_frame = pd.DataFrame([], columns=['1', '2', '3', '4', '5'])

    rez_frame['1'] = np.full(len(prediction_series), figi)
    rez_frame['2'] = prediction_series
    rez_frame['3'] = dayselect_datetime
    rez_frame['4'] = min_series
    rez_frame['5'] = max_series

    self.dump_mmp_p @ f'rez_frame nd' @ e
    rez = rez_frame.to_numpy()
    self.dump(rez.tolist())



#-----------------------------------------------------------------------------------------

# class PVDP(DataBases):
#   columns = ['figi', 'prediction', 'min_max_id', 'last_datetime']
#   table_name = 'PVDP'
#   types = {}
#
#   def __init__(self):
#     self.pvdp_array = PVDPArray()
#     database_info = DataBaseInfo(*DEFALGARGS, self.columns, self.types)
#     super().__init__(table_name=PVDP.table_name,
#                      database_info=database_info)
#
#   def create_table(self):
#     self.stocks_cursor.execute(f'''
# create table if not exists {self.table_name}
# (
# figi varchar(100) not null,
# prediction int not null,
# min_max_id varchar(100) primary key not null,
# last_datetime datetime not null
# )''')
#     self.stocks_connection.commit()
#
#   def dump_mmp(self, figi, last_datetime, max_series, min_series, prediction_series):
#     input('NO')
#     for i in range(len(max_series)):
#       this_max = max_series.iloc[i]
#       this_min = min_series.iloc[i]
#       this_prediction = prediction_series.iloc[i]
#       this_uuid = uuid.uuid4().hex
#       self.dump([figi, this_prediction, this_uuid, last_datetime])
#       self.pvdp_array.dump_min_max_by_figi_prediction(
#         figi, this_prediction, this_min, this_max
#       )
#
#
# class PVDPArray(DataBases):
#   columns = ['min_max_id', 'max_profit_val', 'min_profit_val']
#   types = []
#   table_name = 'PVDPArray'
#
#   def __init__(self):
#     database_info = DataBaseInfo(*DEFALGARGS, self.columns, self.types)
#     super().__init__(table_name=PVDPArray.table_name,
#                      database_info=database_info)
#
#   # def dump_min_max_by_figi_prediction(self, figi: str, prediction: int, min_val: float, max_val: float):
#   #   self.stocks_cursor.execute(
#   #     f'insert {PVDPArray.table_name} select min_max_id, {min_val}, {max_val} from {PVDP.table_name} where figi = "{figi}" and prediction = {prediction}')
#   #   self.stocks_connection.commit()
#
#
#   def create_table(self):
#     self.stocks_cursor.execute(f'''
# create table if not exists {self.table_name}
# (
# min_max_id varchar(100) primary key not null,
# max_profit_val float not null,
# min_profit_val float not null
# )''')
#     self.stocks_connection.commit()


if __name__ == '__main__':
  ...
  # p = PVDP()
  # p.dump(['some'])
