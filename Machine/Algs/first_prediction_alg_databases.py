import datetime

from DataBasesStruct.databases import DataBases
from other_vars import DataBaseInfo

client_side_db_info = ['127.0.0.1', 3306, 'root', 'mysql_pass', 'first_alg_db']


class FirstPredictionAlgDB(DataBases):
  columns = ['gvap',
             'minupval',
             'mindownval',
             'profit_val',
             'prediction_sum',
             'time',
             'deal_count']
  types = {
    'gvap': float,
    'minupval': int,
    'mindownval': int,
    'profit_val': float,
    'prediction_sum': int,
    'time': datetime.datetime,
    'deal_count': int
  }

  def __init__(self, figi: str, db_info=None):
    if db_info is None:
      db_info = DataBaseInfo(*client_side_db_info, self.columns, self.types)
    super().__init__(table_name=figi,
                     database_info=db_info)

