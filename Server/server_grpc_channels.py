import asyncio
import datetime
import uuid
from typing import AsyncIterable

import grpc
import numpy as np
import pandas as pd
import tinkoff.invest
from tinkoff.invest import PostOrderResponse, OrderDirection, OrderType

import main_pb2
import main_pb2_grpc
from DataBasesStruct.register_machine import RegisterMachineDB
from Server.all_init import all_init, Client
from Server.candles import Candles
from Server.figi_info import Figi
from Server.main_brain import MainBrain
from errors import FigiFindError
from main_pb2_init import proto_quotation_to_tinkoff_quotation as p2t
from other_vars import PrintTest, minuteselect, timecast, selected_one
from other_vars import timeisoformat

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
  async def actions(self, position: main_pb2.Position, quantity: int):
    figi_info = Figi(figi=position.figi)
    order_id = str(uuid.uuid4())
    if position.pos == main_pb2.Position.pos.LONG:
      market_buy_response: PostOrderResponse = await Client.client.orders.post_order(
        instrument_id=figi_info.instrument_id,
        quantity=quantity,
        direction=OrderDirection.ORDER_DIRECTION_BUY,
        account_id=Client.account_id,
        order_type=OrderType.ORDER_TYPE_MARKET,
        order_id=order_id,
      )
      # доделать
      limit_buy_response: PostOrderResponse = await Client.client.orders.post_order(
        # figi=self.figi_info.figi,
        instrument_id=figi_info.instrument_id,
        quantity=quantity,
        price=price,
        direction=OrderDirection.ORDER_DIRECTION_SELL,
        account_id=Client.account_id,
        order_type=OrderType.ORDER_TYPE_LIMIT,
        order_id=order_id,

      )


  async def LongShortPosition(self, request_iterator: AsyncIterable[main_pb2.Position], context):
    async for position in request_iterator:
      start_price: tinkoff.invest.Quotation = p2t(position.start_price)
      end_price: tinkoff.invest.Quotation = p2t(position.end_price)
      quantity: int = await MainBrain.ask_for_permission(position)
      if quantity == 0:
        continue
      asyncio.create_task(self.actions(position, quantity))


async def start_server(figi_mass: list,
                       channel_obj: asyncio.Queue):
  p = PrintTest(**DEFTRUEKWARGS)
  server = grpc.aio.server()
  fd = FigiDistribution(figi_mass)
  uc = UploadCandles()
  cs = CandleStatus()
  main_pb2_grpc.add_FigiDistributionServicer_to_server(fd, server)
  main_pb2_grpc.add_UploadCandlesServicer_to_server(uc, server)
  main_pb2_grpc.add_CandleStatusServicer_to_server(cs, server)
  server.add_insecure_port('[::]:13564')
  p @ f"GRPC Server start" @ e
  await channel_obj.put((fd, uc, cs))
  await server.start()
  await server.wait_for_termination()


async def test_main():
  await all_init()
  print(f'{id(Client)=}')
  async for item in start_server():
    print(item)


if __name__ == '__main__':
  asyncio.run(test_main())
