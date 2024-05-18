from typing import Iterable, AsyncIterable

import google.protobuf.empty_pb2
import grpc
import numpy as np
import pandas as pd
from tinkoff.invest.async_services import OperationsService

import main_pb2
import main_pb2_grpc
from DataBasesStruct.register_machine import RegisterMachineDB
from Server.all_init import all_init
from Server.for_channel import ForChannel
from Server.tinkoff_async_client import Client
from other_vars import async_test_settings, PrintTest, test_settings, isTestmode, selected_one, timeisoformat

import abc
import asyncio
import datetime
from abc import abstractmethod
from types import NoneType

import numpy as np
import pandas as pd

from DataBasesStruct.register_machine import RegisterMachineDB
from Server.candles import Candles
from Server.figi_info import Figi
from Server.for_channel import ForChannel
from connection_utils import Channel, Connection
from errors import PickleParseError, OptionalType, FigiFindError
from other_vars import async_test_settings, PrintTest, isTestmode, minuteselect, test_settings, timecast, selected_one, \
  to_hash

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(message_available=MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class FigiDistribution(main_pb2_grpc.FigiDistributionServicer):
  move = 0
  rm_db = RegisterMachineDB()

  def issue_func(self, figi_available, figi_used, machine_name: str) -> list:
    dont_use_figi = self.rm_db.load(select='figi')
    if TESTMODE:
      db_figi = selected_one(
        self.rm_db.load(params=f'where `machine_name` = {self.rm_db.quo(machine_name)}', select='figi'))
      fs = sorted(db_figi)
      ss = sorted(figi_used)
      assert fs == ss, f"{fs=} {ss=}"

      fr = pd.DataFrame(self.rm_db.load(), columns=self.rm_db.columns)
      assert np.all(fr.groupby('machine_name').value_counts(
        subset=['figi']) == 1), f"{fr.groupby('machine_name').value_counts(subset=['figi'])}"
    available_figi = list(set(self.figi_mass) - set(selected_one(dont_use_figi)))[:figi_available]

    return available_figi

  def __init__(self, figi_mass: list[str]):
    self.figi_mass = figi_mass
    super().__init__()

  async def MachineAvailableFigi(self,
                                 request: main_pb2.MachineFigiAndFigiCount,
                                 context) -> main_pb2.ToMachineFigiToUse:
    available_figi_count = request.available_figi_count
    already_used_figi = request.already_used_figi
    machine_name = request.machine_name
    if MESSMODE: print(f'{machine_name=}')
    available_figi = self.issue_func(available_figi_count, already_used_figi, machine_name)
    self.rm_db.dump(list(zip(available_figi, [machine_name for i in range(len(available_figi))])))
    mf = self.rm_db.load(params=f'where `machine_name` = {self.rm_db.quo(machine_name)}', select='figi')
    db_machine_figi = set(selected_one(mf))
    available_figi_set = set(available_figi)
    if TESTMODE:
      assert len(selected_one(mf)) == len(db_machine_figi), f"{len(selected_one(mf))=} {len(db_machine_figi)=}"
      assert len(available_figi) == len(available_figi_set), f"{len(available_figi)=} {len(available_figi_set)=}"
    return main_pb2.ToMachineFigiToUse(
      add_figi=available_figi,
      remove_figi=[]
    )


class UploadCandles(main_pb2_grpc.UploadCandlesServicer):
  async def UploadCandlesNow(self, request: main_pb2.FigiAndStartTime, context):
    print(f'{id(Client)=}')

    try:
      figi_info: Figi = Figi(figi=request.figi)
    except FigiFindError:
      if MESSMODE: print("FigiFindError")
      return
    if MESSMODE: print(f"{id(Candles)=}")
    candle = Candles(figi_info)
    #
    if not request.HasField('start_time'):
      start_time = figi_info.ticker['first_1min_candle_date']
    else:
      start_time: datetime.datetime = timecast(request.start_time.time)
    if MESSMODE: print(f"{start_time=}")
    if TESTMODE:
      assert start_time == minuteselect(start_time), f"{start_time=} {minuteselect(start_time)=}"
    async for candle in candle.upload(start_time):
      yield main_pb2.Candle(
        open=candle[0],
        high=candle[1],
        low=candle[2],
        close=candle[3],
        volume=candle[4],
        time=main_pb2.ProtoDatetime(
          time=timeisoformat(candle[5])
        )
      )


class CandleStatus(main_pb2_grpc.CandleStatusServicer):
  async def LongShortPosition(self, request_iterator: AsyncIterable[main_pb2.Position], context):
    return


async def start_server(figi_mass: list,
                       channel_obj: asyncio.Queue):
  p = PrintTest(**DEFTRUEKWARGS)
  server = grpc.aio.server()
  fd = FigiDistribution(figi_mass)
  uc = UploadCandles()
  main_pb2_grpc.add_FigiDistributionServicer_to_server(fd, server)
  main_pb2_grpc.add_UploadCandlesServicer_to_server(uc, server)
  server.add_insecure_port('[::]:13564')
  p @ f"GRPC Server start" @ e
  await channel_obj.put((fd, uc,))
  await server.start()
  await server.wait_for_termination()


async def test_main():
  await all_init()
  print(f'{id(Client)=}')
  async for item in start_server():
    print(item)


if __name__ == '__main__':
  asyncio.run(test_main())
