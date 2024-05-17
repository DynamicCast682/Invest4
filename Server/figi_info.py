from Server.tinkoff_async_client import Client
import pandas as pd
from tinkoff.invest import SecurityTradingStatus

from DataBasesStruct.suitable_stocks_database import SuitableStocksDataBase

from connection_utils import Channel
from errors import FigiFindError
from other_vars import async_test_settings, PrintTest, isTestmode, minuteselect, test_settings

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class MetaFigi(type):
  __meta_figi_storage = {}
  __meta_stocks_name_storage = {}

  def __call__(cls: "Figi",
               *,
               stocks_name: str = None,
               figi: str = None) -> "Figi":
    print(f'{id(Client)=}')
    if figi is None and stocks_name is None:
      raise ValueError(f"{figi=} {stocks_name=}")
    if figi is None:
      # stocks_name
      if stocks_name not in MetaFigi.__meta_stocks_name_storage:
        obj = object.__new__(cls)
        obj.__init__(stocks_name)
        figi = obj.figi
        MetaFigi.__meta_figi_storage[figi] = obj
        MetaFigi.__meta_stocks_name_storage[stocks_name] = obj
    elif stocks_name is None:
      if figi not in MetaFigi.__meta_figi_storage:
        obj = object.__new__(cls)
        obj.choose_figi_by_figi(figi)
        figi = obj.figi
        MetaFigi.__meta_figi_storage[figi] = obj
        MetaFigi.__meta_stocks_name_storage[stocks_name] = obj

    return MetaFigi.__meta_figi_storage[figi]


class Figi(Client, metaclass=MetaFigi):
  stocks_info_db = SuitableStocksDataBase()

  @test_settings(test_mode=True and TESTMODE)
  def check_figi(self, **kwargs):

    frame = pd.DataFrame(self.stocks_info_db.load(), columns=self.stocks_info_db.columns)
    find: pd.DataFrame = frame[frame['figi'] == self.figi]
    if find.empty:
      self.stocks_info_db.dump([[self.figi, 0, 0]])
    if isTestmode(kwargs):
      assert len(find) <= 1, f"{len(find)=}"
    while True:
      input("UNFINISHED")
    # self.stocks_info_db.change({"verified"}, params=f"figi={self.figi}")

  def choose_figi_by_name(self):
    choose = Client.info["ticker"] == self.ticker_name
    choose &= Client.info["api_trade_available_flag"] == True
    ticker_df: pd.DataFrame = Client.info[choose]
    if ticker_df.empty:
      raise FigiFindError(f"ticker_df.empty")
    self.ticker = ticker_df.iloc[0]


  def choose_figi_by_figi(self, figi: str) -> None:
    choose = Client.info["figi"] == figi.upper()
    choose &= Client.info["api_trade_available_flag"] == True
    ticker_df: pd.DataFrame = Client.info[choose]
    if ticker_df.empty:
      raise FigiFindError(f"ticker_df.empty")
    self.ticker = ticker_df.iloc[0]
    self.figi = self.ticker["figi"]
    self.instrument_id = self.ticker["uid"]
    self.ticker_name = self.ticker["ticker"]

  def __init__(self, stocks_name: str):
    self.ticker_name = stocks_name
    self.choose_figi_by_name()
    # tmp_df = pd.DataFrame([], columns=['ii', 'exchange'])
    # pd.DataFrame().groupby().value_counts(['exchange'])

    # trading_status: SecurityTradingStatus = self.info["trading_status"]
    # trading_status == 5
    # choose &= self.info["trading_status"] == 5

    self.figi = self.ticker["figi"]
    self.instrument_id = self.ticker["uid"]
    # self.check_figi()
