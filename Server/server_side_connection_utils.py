import asyncio
import datetime
import hashlib
import os
from typing import Any, Union, Callable

from other_vars import to_hash
from server_channels import ServerFigiDistribution, ServerUploadCandles, ServerLastCandleStatus
from connection_utils import Connection, Channel
from other_vars import async_test_settings, PrintTest, isTestmode, DataBaseInfo, minuteselect, test_settings
from tinkoff_trading import OrderDict

CURENTIP = '192.168.1.129'
CURENTPORT = 61753

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(message_available=MESSMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}

register_machine = ['test_machine']


class AuthCheck:

  def __init__(self, auth_info: Any):
    self.auth_info = auth_info
    self.passed = None
    if type(self.auth_info) is not dict:
      self.passed = False
    self.auth_info: dict

  def __str__(self):
    return str(self.auth_info)

  def __repr__(self):
    return str(self.auth_info)

  def __getitem__(self, item: str):
    return self.auth_info.get(item, ...)

  @test_settings(**DEFTRUEKWARGS)
  def result(self, **kwargs) -> bool:
    self.result_p << "Starting result(self)" << logend
    if self.passed:
      self.result_p << f"result(self) easy {self.passed=}" << logend
      return self.passed
    return self.select_check_side()

  storage = set()

  @test_settings(**DEFTRUEKWARGS)
  def one_by_key(self, **kwargs) -> bool:
    self.one_by_key_p << "Starting one_by_key(self) " << logend
    if 'machine_name' not in self.auth_info or 'goal' not in self.auth_info:
      self.one_by_key_p << "False one_by_key(self) 'machine_name' not in self.auth_info or 'goal' not in self.auth_info:" << True << logend
      return False
    key = self['goal'] + self['machine_name']
    if key not in self.storage:
      self.storage.add(key)
      self.one_by_key_p << "True one_by_key(self) key not in self.storage" << True << logend
      return True
    self.one_by_key_p << "False one_by_key(self)" << True << logend
    return False

  @test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS)
  def select_check_side(self, **kwargs) -> bool:
    self.select_check_side_p << "Starting select_check_side(self, **kwargs) " << logend
    if self['machine_name'] not in register_machine:
      self.select_check_side_p << "False select_check_side(self) self['machine_name'] not in register_machine" << True << logend
      return False
    if self['key'] != os.environ['INVEST_KEY']:
      self.select_check_side_p << "False select_check_side(self) self['key'] != os.environ['INVEST_KEY']" << True << logend
      return False
    if self['goal'] not in ['figi_distribution', 'last_candle_status', 'upload_candles']:
      self.select_check_side_p << f"False select_check_side(self) {self['goal']=}" << True << logend
      return False
    self.select_check_side_p << " select_check_side(self, **kwargs) " << True << logend
    return self.one_by_key()

  @test_settings(**DEFTRUEKWARGS, test_mode=True and TESTMODE)
  def not_ellipsis(self, *args: list[str], **kwargs) -> bool:
    if isTestmode(kwargs):
      for arg in args:
        assert type(arg) is str
    # print([self[key] is not ... for key in args])
    return all([self[key] is not ... for key in args])


class MetaOneByKey(type):
  __mobk_storage = {}

  def __call__(cls, *args, **kwargs):
    ...


async def user_connected(reader: asyncio.StreamReader, writer: asyncio.StreamWriter, **kwargs):
  user_connected_p = PrintTest(**DEFTRUEKWARGS)
  temp_connection = Connection(reader, writer)
  user_connected_p @ f"User start AUTH" @ e
  auth_info = AuthCheck(await temp_connection.get_auth())
  user_connected_p @ f"User AUTH class inited" @ e
  user_connected_p @ f"{auth_info=}"
  if not auth_info.result():
    user_connected_p @ f"Connection denied" @ e
    temp_connection.close()
    return
  user_connected_p @ f"User connected" @ e
  match auth_info['goal']:
    case 'figi_distribution':
      # user_connected_p.disable()
      if not auth_info.not_ellipsis('machine_name', 'goal'):
        user_connected_p @ f'FIND ELLIPSIS LAST CANDLE STATUS' @ e
        writer.close()
        return
      user_connected_p << 'match case figi_distribution' << logend
      fd = await ServerFigiDistribution.create(auth_info['machine_name'], auth_info['goal'])
      user_connected_p << 'ServerFigiDistribution.create' << True << logend
      user_connected_p @ f'{type(fd)=}' @ e
      await fd.put_connection(reader, writer)
      user_connected_p @ f'{fd.__dict__=}' @ e
      user_connected_p @ f'{id(fd)=}' @  e
      user_connected_p << 'ServerFigiDistribution.put_connection(reader, writer)' << True << logend
    case 'last_candle_status':
      if not auth_info.not_ellipsis('figi', 'machine_name', 'goal'):
        user_connected_p @ f'FIND ELLIPSIS LAST CANDLE STATUS' @ e
        writer.close()
        return
      lcs = await ServerLastCandleStatus.create(auth_info['figi'], auth_info['machine_name'], auth_info['goal'])
      await lcs.put_connection(reader, writer)
    case 'upload_candles':
      if not auth_info.not_ellipsis('figi', 'machine_name', 'goal'):
        user_connected_p @ f'FIND ELLIPSIS LAST CANDLE STATUS' @ e
        writer.close()
        return
      user_connected_p << 'match case upload_candles' << logend
      uc = await ServerUploadCandles.create(auth_info['figi'], auth_info['machine_name'], auth_info['goal'])
      user_connected_p << 'ServerUploadCandles.create' << True << logend
      await uc.put_connection(reader, writer)
  await asyncio.Event().wait()


async def start_server():
  start_server_p = PrintTest(**DEFTRUEKWARGS)
  await asyncio.start_server(user_connected, CURENTIP, CURENTPORT)
  start_server_p << "start_server" << True << logend
  await asyncio.Event().wait()
