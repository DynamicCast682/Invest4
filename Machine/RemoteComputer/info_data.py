

import pickle

from DataBasesStruct.stocks_database import StockDataBase
from other_vars import DataBaseInfo

machine_info = {
  'machine_name': 'test_machine',
  'available_figi': 9,
  'algs_db_info':  ['127.0.0.1', 3306, 'root', 'mysql_pass', 'algs_db'],
}

stocks_db_info_list = ['127.0.0.1', 3306, 'root', 'mysql_pass', 'stocks_candles']
stocks_db_info = DataBaseInfo(*stocks_db_info_list, StockDataBase.columns, StockDataBase.types)
lcp_stv_sl_list = ['127.0.0.1', 3306, 'root', 'mysql_pass', 'lcp_stv_sl_db']
# pickle.dump(info, open('info.dat', 'wb'))