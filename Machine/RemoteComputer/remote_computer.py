import asyncio
import datetime
import os

import pandas as pd

from Machine.Algs.first_prediction_alg import PredictionAlgInstruments, TwiceDangerAlg

from Machine.Algs.first_prediction_alg import PredictionAlgInstruments
from Machine.Algs.first_prediction_alg_databases import FirstPredictionAlgDB
from DataBasesStruct.stocks_database import StockDataBase
from Machine.RemoteComputer.remote_computer_calc import InvestCalculation, UploadDb
from Machine.RemoteComputer.remote_computer_chanels import MachineFigiDistribution, MachineUploadCandles
from Machine.RemoteComputer.remote_computer_databases import DEFDBMACHINEARGS
from connection_utils import Connection, Channel
from other_vars import async_test_settings, PrintTest, isTestmode, DataBaseInfo
import multiprocessing as mp
import myenv

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}

ip = "192.168.1.129"
port = 61753


def change_mode():
  global MESSMODE, LOGMODE
  MESSMODE = not MESSMODE
  LOGMODE = not LOGMODE


class FullCheck:
  def __init__(self, stocks_figi_db: StockDataBase, figi: str):
    self.figi_db = stocks_figi_db
    self.figi = figi
    self.figi_frame = pd.DataFrame(self.figi_db.load(params='order by time asc limit 20'), columns=self.figi_db.columns)

  async def wait_full_check_end(self, cnt: int = 10):
    # PredictionAlgInstruments(self.fpa_db, self.figi_frame).main_motion2()
    tda = TwiceDangerAlg(self.figi, self.figi_frame)
    if tda.ready_to_compute():
      tda.twice_danger_alg()


class Main:
  @classmethod
  @async_test_settings(**DEFTRUEKWARGS)
  async def main_figi(cls,
                      figi: str,
                      stocks_db_info: DataBaseInfo,
                      **kwargs):
    stocks_figi_db = StockDataBase(figi, database_info=stocks_db_info)
    cls.main_figi_p << "FullCheck(stocks_figi_db, figi).wait_full_check_end()" << logend
    await FullCheck(stocks_figi_db, figi).wait_full_check_end()
    cls.main_figi_p << "FullCheck(stocks_figi_db, figi).wait_full_check_end()" << True << logend
    # asyncio.create_task(InvestCalculation(stocks_figi_db, figi, ip, port).first_prediction_alg)
    # ic = InvestCalculation(stocks_figi_db, figi, ip, port)
    uc = MachineUploadCandles(*(await asyncio.open_connection(ip, port)))
    upload_db = UploadDb(stocks_figi_db)
    asyncio.create_task(
      uc.start(figi,
               upload_db)
    )
    # asyncio.create_task(ic.twice_prediction_alg())

    # asyncio.create_task()

    # asyncio.create_task(ic.first_prediction_alg())

  @classmethod
  async def main(cls, **kwargs):
    p = PrintTest(**DEFTRUEKWARGS)
    # reader: asyncio.StreamReader
    # writer: asyncio.StreamWriter
    # change_mode()
    figi_distribution = MachineFigiDistribution(*(await asyncio.open_connection(ip, port)))
    p @ f'class figi_distribution register' @ e
    figi_mass = await figi_distribution.start()
    p @ f'{figi_mass=}' @ e
    stocks_db_info = DataBaseInfo(*['127.0.0.1', 3306, 'root', 'mysql_pass', 'stocks_candles'], StockDataBase.columns,
                                  StockDataBase.types)
    for figi in figi_mass:
      asyncio.create_task(cls.main_figi(
        figi,
        stocks_db_info,
      ))

    await asyncio.Event().wait()

  @classmethod
  async def machine_test(cls):
    ...


if __name__ == "__main__":
  asyncio.run(Main.main())
  # asyncio.run(main_figi("bbg006l8g4h1"))
