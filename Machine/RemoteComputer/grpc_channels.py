import asyncio
import datetime

import grpc

import main_pb2
import main_pb2_grpc
from Machine.RemoteComputer.rc_databases import MachineFigi
from connection_utils import Channel
from other_vars import timecast, PrintTest, selected_one, minuteselect, timeisoformat

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(message_available=MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}

GRPC_IP = '192.168.1.129'
GRPC_PORT = 13564

machine_name = 'test_machine'
available_figi_count = 9


class GRPCMain:
  channel: grpc.Channel

  @classmethod
  async def client_start(cls):
    cls.channel = await grpc.aio.insecure_channel(f'{GRPC_IP}:{GRPC_PORT}').__aenter__()
    # stub = main_pb2_grpc.FigiDistributionStub(channel)
    # response = await stub.MachineAvailableFigi(
    #   main_pb2.MachineFigiAndFigiCount(
    #     available_figi_count=2,
    #     already_used_figi=['asd', 'qwe']
    #   )
    # )
    # print(response)


class OneClassInit(type):
  __class_storage = set()

  def __call__(cls, *args, **kwargs):
    if cls not in OneClassInit.__class_storage:
      if cls is FigiDistribution:
        cls.fd_stub = main_pb2_grpc.FigiDistributionStub(GRPCMain.channel)
      elif cls is UploadCandles:
        cls.uc_stub = main_pb2_grpc.UploadCandlesStub(GRPCMain.channel)
      elif cls is CandleStatus:
        ...
      else:
        print(f"OneClassInit error")
        raise ValueError("OneClassInit error")
      OneClassInit.__class_storage.add(cls)
    return super().__call__(*args, **kwargs)


class FigiDistribution(Channel, GRPCMain, metaclass=OneClassInit):
  fd_stub: main_pb2_grpc.FigiDistributionStub
  mf = MachineFigi()

  def __init__(self):
    Channel.__init__(self)

  async def start(self):
    machine_figi = self.mf.load()
    available = max(0, available_figi_count - len(machine_figi))
    decree: main_pb2.ToMachineFigiToUse = await self.fd_stub.MachineAvailableFigi(
      main_pb2.MachineFigiAndFigiCount(
        available_figi_count=available,
        already_used_figi=selected_one(machine_figi),
        machine_name=machine_name
      )
    )
    for add in decree.add_figi:
      self.mf.dump([[add]])
    for remove in decree.remove_figi:
      self.mf.delete(f'where `figi` = {self.mf.quo(remove)}')
    return selected_one(self.mf.load(select='figi'))


class CandleStatus(GRPCMain, metaclass=OneClassInit):
  cs_stub: main_pb2_grpc


class UploadCandles(Channel, GRPCMain, metaclass=OneClassInit):
  uc_stub: main_pb2_grpc.UploadCandlesStub

  def __init__(self, figi: str, upload_db: "UploadDb"):
    self.figi = figi
    self.upload_db = upload_db
    if MESSMODE: print(f'UPLOAD DB INIT UPLOAD CANDLES {id(self.upload_db)} {id(self.upload_db.db)} {self.upload_db.db.table_name=}')
    Channel.__init__(self)

  async def start(self):
    upt = self.upload_db.last_db_candle_time()
    if upt is not None:
      start_time = upt + datetime.timedelta(minutes=1)
      candle_gen = self.uc_stub.UploadCandlesNow(
        main_pb2.FigiAndStartTime(
          figi=self.figi,
          start_time=main_pb2.ProtoDatetime(
            time=timeisoformat(start_time)
          )
        )
      )
    else:
      candle_gen = self.uc_stub.UploadCandlesNow(
        main_pb2.FigiAndStartTime(
          figi=self.figi
        )
      )

    async for grpc_candle in candle_gen:
      grpc_candle: main_pb2.Candle
      candle = [grpc_candle.open,
                grpc_candle.high,
                grpc_candle.low,
                grpc_candle.close,
                grpc_candle.volume,
                timecast(grpc_candle.time.time)]
      print(f'{self.figi=} {id(self.upload_db)=}')
      self.upload_db.db.dump([candle])

      if TESTMODE:
        ...
        # time_select = selected_one(self.upload_db.db.load(select='time'))
        # assert time_select == sorted(time_select)
      start_time = candle[5] + datetime.timedelta(minutes=1)
      now_dt = datetime.datetime.now()
      rp_now_dt = minuteselect(now_dt)
      sleep_time: float = min(60.5, max(0.0, (
              rp_now_dt + datetime.timedelta(minutes=1) - now_dt).total_seconds())) + 2

      if start_time == rp_now_dt:
        await self.send_to_chanel(sleep_time)


async def gc_test():
  await GRPCMain.client_start()
  await UploadCandles('s', 'f').start()


if __name__ == '__main__':
  asyncio.run(gc_test())
