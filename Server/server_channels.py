import abc
import asyncio
import datetime
from abc import abstractmethod

import numpy as np
import pandas as pd

from DataBasesStruct.register_machine import RegisterMachineDB
from Server.candles import Candles
from Server.figi_info import Figi
from Server.for_channel import ForChannel
from connection_utils import Channel, Connection
from other_vars import async_test_settings, PrintTest, isTestmode, minuteselect, test_settings, timecast, selected_one, \
  to_hash

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class ServerFigiDistribution(ForChannel):
  move = 0
  goal = 'figi_distribution'
  rm_db = RegisterMachineDB()

  @classmethod
  @async_test_settings(**DEFTRUEKWARGS)
  async def get(cls, machine_name: str, **kwargs):
    cls.get_p @ f"ServerFigiDistribution.get INNER {id(ForChannel)=}" @ e
    return await ForChannel.get(machine_name, cls.goal)

  @test_settings(test_mode=True and TESTMODE)
  def issue_func(self, **kwargs) -> list:
    dont_use_figi = self.rm_db.load(select='figi')
    if isTestmode(kwargs):
      db_figi = selected_one(
        self.rm_db.load(params=f'where `machine_name` = {self.rm_db.quo(self.machine_name)}', select='figi'))
      fs = sorted(db_figi)
      ss = sorted(self.figi_used)
      assert fs == ss, f"{fs=} {ss=}"

      fr = pd.DataFrame(self.rm_db.load(), columns=self.rm_db.columns)
      assert np.all(fr.groupby('machine_name').value_counts(
        subset=['figi']) == 1), f"{fr.groupby('machine_name').value_counts(subset=['figi'])}"
    available_figi = list(set(self.figi_mass) - set(selected_one(dont_use_figi)))[:self.figi_available]

    return available_figi

  def check_format(self, figi_available_and_used):
    assert type(figi_available_and_used) is list, f"{type(figi_available_and_used)=} {figi_available_and_used=}"
    assert type(
      figi_available_and_used[0]) is int, f"{type(figi_available_and_used[0])=} {figi_available_and_used[0]=}"
    assert type(
      figi_available_and_used[1]) is list, f"{type(figi_available_and_used[1])=} {figi_available_and_used[1]=}"
    if figi_available_and_used[1]:
      assert type(
        figi_available_and_used[1][
          0]) is str, f"{type(figi_available_and_used[1][0])=} {figi_available_and_used[1][0]=}"

  @async_test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS)
  async def start(self, **kwargs):
    self.start_p << "ServerFigiDistribution" << "Start" << logend
    figi_available_and_used: list[int, list[str]] = await self.connection.get_json()
    if isTestmode(kwargs):
      self.check_format(figi_available_and_used)
    else:
      try:
        self.check_format(figi_available_and_used)
      except AssertionError:
        self.start_p @ f"Connection close - ServerFigiDistribution"
        self.connection.close()
    self.figi_available = figi_available_and_used[0]
    self.figi_used = figi_available_and_used[1]
    available_figi = self.issue_func()
    sl_send = {
      'add': available_figi,
      'remove': []
    }
    self.start_p @ f'{sl_send=}' @ e
    await self.connection.send_json(sl_send)
    self.rm_db.dump(list(zip(available_figi, [self.machine_name for i in range(len(available_figi))])))

    mf = self.rm_db.load(params=f'where `machine_name` = {self.rm_db.quo(self.machine_name)}', select='figi')
    db_machine_figi = set(selected_one(mf))
    available_figi_set = set(available_figi)
    if isTestmode(kwargs):
      assert len(selected_one(mf)) == len(db_machine_figi), f"{len(selected_one(mf))=} {len(db_machine_figi)=}"
      assert len(available_figi) == len(available_figi_set), f"{len(available_figi)=} {len(available_figi_set)=}"
    all_figi = list(db_machine_figi | available_figi_set)
    return all_figi


# if __name__ == "__main__":
#   if DEBUGMODE:
#     obj = object.__new__(ServerFigiDistribution)
#     obj.
#     asyncio.run(ServerFigiDistribution.start(obj))


class ServerUploadCandles(ForChannel):
  goal = 'upload_candles'

  @classmethod
  async def get(cls, figi: str, machine_name: str):
    return await ForChannel.get(figi, machine_name, cls.goal)

  @async_test_settings(test_mode=True and TESTMODE)
  async def start(self, **kwargs):
    self.figi_info: Figi
    candle = Candles(self.figi_info)
    figi_start_time: list = await self.connection.get_json()
    if isTestmode(kwargs):
      assert type(figi_start_time) is list, f"{type(figi_start_time)=}"
      assert len(figi_start_time) == 2, f"{len(figi_start_time)=}"
    self.start_p @ f'{figi_start_time=}' @ e
    figi, start_time = figi_start_time
    if isTestmode(kwargs):
      assert type(start_time) is str or start_time is None, f"{type(start_time)=}"
      assert figi == self.figi_info.figi, f"{figi=} {self.figi_info.figi=}"
    self.start_p @ f'{start_time=}' @ e
    if start_time is None:
      start_time = self.figi_info.ticker['first_1min_candle_date']
    else:
      start_time = timecast(start_time)
    print(f'{start_time=}')
    if isTestmode(kwargs):
      assert start_time == minuteselect(start_time), f"{start_time=} {minuteselect(start_time)=}"
    candle_gen = candle.upload(start_time)
    async for candle in candle_gen:
      await self.connection.send_json(candle)

  @async_test_settings(test_mode=True and TESTMODE)
  async def start(self, **kwargs):
    self.figi_info: Figi
    candle = Candles(self.figi_info)
    figi_start_time: tuple = await self.connection.get_pickle()
    if isTestmode(kwargs):
      assert type(figi_start_time) is tuple, f"{figi_start_time=}"
      assert len(figi_start_time) == 2, f"{figi_start_time=}"
      assert type(figi_start_time[0]) is str, f"{figi_start_time=}"
      assert type(figi_start_time[1]) is datetime.datetime, f"{figi_start_time=}"
    figi, start_time = figi_start_time
    if start_time is None:
      start_time = self.figi_info.ticker['first_1min_candle_date']
    else:
      start_time = timecast(start_time)
    self.start_p @ f'{start_time=}' @ e
    if isTestmode(kwargs):
      assert start_time == minuteselect(start_time), f"{start_time=} {minuteselect(start_time)=}"
    candle_gen = candle.upload(start_time)
    async for candle in candle_gen:
      await self.connection.send_pickle(candle)


class ServerLastCandleStatus(ForChannel):
  goal = 'last_candle_status'

  @classmethod
  async def get(cls, figi: str, machine_name: str):
    return await ForChannel.get(figi, machine_name, cls.goal)

  @async_test_settings(test_mode=True and TESTMODE)
  async def start(self, **kwargs):
    while True:
      order = await self.connection.get_json()
      if isTestmode(kwargs):
        assert type(order) is dict

      await self.send_to_chanel(order)
