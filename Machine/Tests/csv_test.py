import pandas as pd

from DataBasesStruct.stocks_database import StockDataBase
from Machine.RemoteComputer.info_data import stocks_db_info

d = StockDataBase('bbg006l8g4h1', database_info=stocks_db_info)

pd.DataFrame(d.load(), columns=StockDataBase.columns).to_csv('yndx')