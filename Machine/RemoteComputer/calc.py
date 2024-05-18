import asyncio
import datetime
from decimal import Decimal

import pandas as pd
import tinkoff.invest
from advanced_ta.LorentzianClassification.Classifier import LorentzianClassification
from tinkoff.invest.utils import decimal_to_quotation

import main_pb2
from DataBasesStruct.stocks_database import StockDataBase
from Machine.RemoteComputer.order_types import Orders
from other_vars import PrintTest, test_settings, timecast, save_timecast, timeisoformat, async_test_settings
from main_pb2_init import proto_quotation_to_tinkoff_quotation as p2t, tinkoff_quotation_to_proto_quotation as t2p, \
  UnionQuotation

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
               order_channel: "Channel",
               upload_candles_class):
    self.icp << "InvestCalculation - " << figi << "Start" << logend
    self.upload_db = UploadDb(figi_db)
    self.figi = figi
    self.order_channel = order_channel
    self.uc = upload_candles_class


  async def twice_prediction_alg(self):
    denied = 30
    while True:
      sleep_time = await self.uc.get_from_main()
      if sleep_time < denied:
        continue
      st = datetime.datetime.now()
      if self.upload_db.upload_frame():
        if MESSMODE: print(f"continue twice")
        continue
      et = datetime.datetime.now()
      ts = (et - st).total_seconds()
      new_sleep_time = (sleep_time - ts)
      if new_sleep_time < denied:
        continue

      lc = LorentzianClassification(self.upload_db.data).data
      now_candle = self.upload_db.data.iloc[-1]
      cl_de = Decimal(str(now_candle['close']))
      bias_de = Decimal("21.70")
      if now_candle['prediction'] >= -8:
        await self.order_channel.send_to_to_main(
          main_pb2.Position(
            pos=main_pb2.LongShort.LONG,
            start_price=t2p(decimal_to_quotation(
              cl_de
            )),
            end_price=t2p(decimal_to_quotation(
              cl_de
            ) + decimal_to_quotation(bias_de)),
            alg_name='twice_prediction_alg'
          )
        )

      if now_candle['prediction'] <= 10:
        await self.order_channel.send_to_to_main(
          main_pb2.Position(
            pos=main_pb2.LongShort.SHORT,
            start_price=t2p(decimal_to_quotation(
              cl_de
            )),
            end_price=t2p(decimal_to_quotation(
              cl_de
            ) - decimal_to_quotation(bias_de)),
            alg_name='twice_prediction_alg'
          )
        )

  # @async_test_settings(**DEFTRUEKWARGS)
  # async def wait_connection(self):
  #   input("ERROR")
  #   self.wait_connection_p << "InvestCalculation - " << "wait_connection" << logend
  #
  #   await asyncio.Event().wait()
  #   self.lcs = MachineLastCandleStatus(*(await asyncio.open_connection(self.ip, self.port)))
  #   asyncio.create_task(self.lcs.start())
  #   self.wait_connection_p << "InvestCalculation - " << "wait_connection" << True << logend

  # @async_test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS)
  # async def first_prediction_alg(self, **kwargs):
  #   input("OLD ALG")
  #   denied = 30
  #   while True:
  #     sleep_time = await self.uc.get_from_main()
  #     if sleep_time < denied:
  #       continue
  #     st = datetime.datetime.now()
  #     self.upload_db.upload_frame()
  #     et = datetime.datetime.now()
  #     ts = (et - st).total_seconds()
  #     if (sleep_time - ts) < denied:
  #       continue
  #
  #     lc = LorentzianClassification(self.upload_db.data).data
  #     now_candle = lc.iloc[-1]
  #
  #     if now_candle['prediction'] >= -8:
  #       await order.long(now_candle['close'], "21.70")
  #
  #     if now_candle['prediction'] <= 10:
  #       await order.short(now_candle['close'], "21.70")


