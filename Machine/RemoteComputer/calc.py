import asyncio
import datetime

import pandas as pd
from advanced_ta.LorentzianClassification.Classifier import LorentzianClassification

from DataBasesStruct.stocks_database import StockDataBase
from Machine.RemoteComputer.order_types import Orders
from other_vars import PrintTest, test_settings, timecast, save_timecast, timeisoformat, async_test_settings

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class UploadDb:
  def __init__(self, figi_db: StockDataBase):
    self.db = figi_db
    self.data = pd.DataFrame([], columns=self.db.columns)

  @test_settings(**DEFTRUEKWARGS)
  def last_db_candle_time(self, **kwargs):
    times = self.db.load(select='time', params='order by time desc limit 1')
    if times:
      return times[0][0]

    return None

  @test_settings(**DEFTRUEKWARGS)
  def last_frame_candle_time(self, **kwargs) -> datetime.datetime:
    self.last_frame_candle_time_p @ self.data @ e
    if self.data.empty:
      return timecast("1555-01-01 01:01:00")
    return save_timecast(self.data['time'].max())

  @test_settings(**DEFTRUEKWARGS)
  def upload_frame(self,
                   **kwargs) -> bool:
    ldct = timeisoformat(self.last_frame_candle_time())
    self.upload_p @ f"where '{ldct}' < time" @ e
    ld = self.db.load(params=f"where '{ldct}' < time")
    temp_db = pd.DataFrame(ld, columns=self.db.columns)
    self.data = pd.concat([self.data, temp_db])
    return temp_db.empty


class InvestCalculation:
  my_uuid = 0
  icp = PrintTest(**DEFTRUEKWARGS)

  def __init__(self,
               figi_db: StockDataBase,
               figi: str,
               ip,
               port):
    self.icp << "InvestCalculation - " << figi << "Start" << logend
    self.upload_db = UploadDb(figi_db)
    self.ip = ip
    self.port = port
    self.figi = figi

  # @async_test_settings(**DEFTRUEKWARGS)
  # async def wait_connection(self):
  #   input("ERROR")
  #   self.wait_connection_p << "InvestCalculation - " << "wait_connection" << logend
  #
  #   await asyncio.Event().wait()
  #   self.lcs = MachineLastCandleStatus(*(await asyncio.open_connection(self.ip, self.port)))
  #   asyncio.create_task(self.lcs.start())
  #   self.wait_connection_p << "InvestCalculation - " << "wait_connection" << True << logend

  @async_test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS)
  async def first_prediction_alg(self, **kwargs):
    await self.wait_connection()
    order = Orders('first_prediction_alg', self.figi, self.lcs)
    await order.auto_finish_order()
    denied = 30
    while True:
      sleep_time = await self.uc.get_from_main()
      if sleep_time < denied:
        continue
      st = datetime.datetime.now()
      self.upload_db.upload()
      et = datetime.datetime.now()
      ts = (et - st).total_seconds()
      if (sleep_time - ts) < denied:
        continue

      lc = LorentzianClassification(self.upload_db.data).data
      now_candle = lc.iloc[-1]

      if now_candle['prediction'] >= -8:
        await order.long(now_candle['close'], "21.70")

      if now_candle['prediction'] <= 10:
        await order.short(now_candle['close'], "21.70")

  @async_test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS)
  async def twice_prediction_alg(self, **kwargs):
    self.twice_prediction_alg_p << "twice_prediction_alg" << logend
    await self.wait_connection()
    order = Orders('first_prediction_alg', self.figi, self.lcs)
    await order.auto_finish_order()
    denied = 30
    while True:
      sleep_time = await self.uc.get_from_main()
      if sleep_time < denied:
        continue
      st = datetime.datetime.now()
      if not self.upload_db.upload():
        self.twice_prediction_alg_p @ f"continue twice" @ e
        continue
      et = datetime.datetime.now()
      ts = (et - st).total_seconds()
      if (sleep_time - ts) < denied:
        continue

      lc = LorentzianClassification(self.upload_db.data).data
      now_candle = self.upload_db.data.iloc[-1]

      if now_candle['prediction'] >= -8:
        await order.long(now_candle['close'], "21.70")

      if now_candle['prediction'] <= 10:
        await order.short(now_candle['close'], "21.70")
