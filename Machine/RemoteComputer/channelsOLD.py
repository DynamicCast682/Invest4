import asyncio
import datetime
import os
from typing import Optional

# from Machine.RemoteComputer.remote_computer_calc import UploadDb
from Machine.RemoteComputer.rc_databases import MachineFigi
from connection_utils import Connection, Channel
from other_vars import async_test_settings, PrintTest, isTestmode, timecast, minuteselect, selected_one

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(message_available=MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}




machine_name = 'test_machine'
available_figi_count = 3


def default_auth_dict(goal: str):
  return {
    "key": os.environ["INVEST_KEY"],
    "machine_name": machine_name,
    "goal": goal
  }


def default_auth_dict_with_figi(goal: str, figi: str):
  return {
    "key": os.environ["INVEST_KEY"],
    "machine_name": machine_name,
    "goal": goal,
    "figi": figi
  }


class MachineFigiDistribution(Connection, Channel):
  mf = MachineFigi()

  def __init__(self, reader, writer):
    Connection.__init__(self, reader, writer)
    Channel.__init__(self)

  @async_test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS)
  async def start(self, **kwargs) -> Optional[list]:
    await self.send_auth(**default_auth_dict('figi_distribution'))
    self.start_p << "MachineFigiDistribution" << "AUTH" << True << logend
    machine_figi = self.mf.load()
    available = max(0, available_figi_count - len(machine_figi))
    await self.send_json([available, selected_one(machine_figi)])
    self.start_p << "MachineFigiDistribution" << f"send_available" << True << logend
    self.start_p @ f'{available=}' @ e
    decree = await self.get_json()
    self.start_p @ f'{decree=}' @ e
    if 'add' not in decree or 'remove' not in decree:
      raise AttributeError(f"{decree=}")
    for add in decree['add']:
      self.mf.dump([[add]])
    for remove in decree['remove']:
      self.mf.delete(f'where `figi` = {self.mf.quo(remove)}')
    return selected_one(self.mf.load())


class MachineLastCandleStatus(Connection, Channel):
  def __init__(self, reader, writer):
    Connection.__init__(self, reader, writer)
    Channel.__init__(self)

  @async_test_settings()
  async def start(self, **kwargs):
    await self.send_auth(**default_auth_dict('last_candle_status'))
    while True:
      order_request = await self.get_from_main()
      await self.send_json(order_request)


class MachineUploadCandles(Connection, Channel):
  def __init__(self, reader, writer):
    Connection.__init__(self, reader, writer)
    Channel.__init__(self)

  @async_test_settings(test_mode=True and TESTMODE)
  async def json_start(self,
                  figi: str,
                  upload_db: "UploadDb",
                  **kwargs):
    upt = upload_db.last_db_candle_time()
    if upt is None:
      start_time = None
    else:
      start_time: datetime.datetime = upt + datetime.timedelta(minutes=1)
    self.start_p @ f'{start_time=}' @ e
    await self.send_auth(**default_auth_dict_with_figi('upload_candles', figi))
    self.start_p @ [figi, start_time] @ e
    await self.send_json([figi, start_time])
    while True:
      candle: list = await self.get_json()
      if isTestmode(kwargs):
        assert type(candle) is list, f"{type(candle)=}"
      self.start_p @ f'{candle=}' @ e
      upload_db.db.dump([candle])
      if isTestmode(kwargs):
        time_select = selected_one(upload_db.db.load(select='time'))
        assert time_select == sorted(time_select)
      start_time = candle[5] + datetime.timedelta(minutes=1)
      now_dt = datetime.datetime.now()
      rp_now_dt = minuteselect(now_dt)
      sleep_time: float = min(60.5, max(0.0, (
              rp_now_dt + datetime.timedelta(minutes=1) - now_dt).total_seconds())) + 2

      if start_time == rp_now_dt:
        await self.send_to_chanel(sleep_time)
  @async_test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS)
  async def start(self, figi: str,
                  upload_db: "UploadDb",
                  **kwargs):
    upt = upload_db.last_db_candle_time()
    if upt is None:
      start_time = None
    else:
      start_time: datetime.datetime = upt + datetime.timedelta(minutes=1)
    self.start_p @ f'{start_time=}' @ e
    await self.send_auth(**default_auth_dict_with_figi('upload_candles', figi))
    self.start_p @ [figi, start_time] @ e
    await self.send_pickle((figi, start_time))
    while True:
      candle: list = await self.get_pickle(
        types=[float, float, float, float, int, datetime.datetime]
      )
      self.start_p @ f'{candle=}' @ e
      upload_db.db.dump([candle])
      if isTestmode(kwargs):
        time_select = selected_one(upload_db.db.load(select='time'))
        assert time_select == sorted(time_select)
      start_time = candle[5] + datetime.timedelta(minutes=1)
      now_dt = datetime.datetime.now()
      rp_now_dt = minuteselect(now_dt)
      sleep_time: float = min(60.5, max(0.0, (
              rp_now_dt + datetime.timedelta(minutes=1) - now_dt).total_seconds())) + 2

      if start_time == rp_now_dt:
        await self.send_to_chanel(sleep_time)
