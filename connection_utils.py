import asyncio
import json
import pickle
from abc import abstractmethod
from typing import Any, Callable, Union

from errors import PickleParseError, TypeCheckNone, AnyBetween, OptionalType
from other_vars import jsoncast, jsondecast, async_test_settings, PrintTest, isTestmode, isDebugmode, jsoncastnotsql


LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class Auth:
  async def send_auth(self: "Connection", **info: dict):
    await self.send_json(info)

  async def get_auth(self: "Connection"):
    try:
      return await self.get_json()
    except json.JSONDecodeError:
      return None


class Connection(Auth):
  def __init__(self,
               reader: asyncio.StreamReader,
               writer: asyncio.StreamWriter):
    self.reader = reader
    self.writer = writer

  async def send_message(self, message: Any):
    if not isinstance(message, str):
      message: str = str(message)
    self.writer.write(message.encode("Utf-8") + b'\n')
    await self.writer.drain()

  async def get_message(self) -> str:
    received_message: str = (await self.reader.readline()).decode("UTF-8")[:-1]
    return received_message

  async def send_bytes(self, message: bytes):
    self.writer.write(message + b'\n')
    await self.writer.drain()

  async def get_bytes(self) -> bytes:
    received_message: str = (await self.reader.readline())[:-1]
    return received_message

  @classmethod
  def type_check(cls, response, types, *, recursion=False):
    t = type(types)
    if t is list or t is tuple:
      assert type(response) is t, f"\n{response=}\n{types=}"
      assert len(response) == len(types), f"\n{response=}\n{types=}"
      for res, ty in zip(response, types):
        cls.type_check(res, ty, recursion=True)

    else:
      if types is Any:
        return
      if t is OptionalType:
        types.any(response)

        return

      assert type(response) is types, f"\n{response=}\n{types=}"

  async def send_pickle(self, message: Any):
    await self.send_bytes(pickle.dumps(message))

  @async_test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS)
  async def get_pickle(self, types=TypeCheckNone, close=True, **kwargs) -> Union[Any, PickleParseError]:
    message = await self.get_bytes()
    try:
      response: Any = pickle.loads(message)
      if types is not TypeCheckNone:
        self.type_check(response, types)
    except pickle.UnpicklingError:
      print(f"pickle.UnpicklingError")
      response = PickleParseError
      if close:
        self.writer.close()
      if isTestmode(kwargs):
        assert False, f"pickle.UnpicklingError {message=}"

    return response

  # @classmethod
  # def pickle_type_check(cls, response, types, *, recursion=False):
  #   match types:
  #     case list():
  #       assert types(response) is list, f"{response=}"
  #       for this_type in types:
  #         cls.pickle_type_check(this_type)
  #     case dict():
  #

  async def send_json(self, message: Any):
    await self.send_message(jsoncastnotsql(message))

  @async_test_settings(test_mode=True and TESTMODE, **DEFTRUEKWARGS,
                       debug_mode=True and DEBUGMODE)
  async def get_json(self, **kwargs) -> Any:
    self.get_json_p << "GET JSON start" << logend
    message = await self.get_message()

    try:
      json_message = jsondecast(message)
      self.get_json_p << "GET JSON end" << logend
      return json_message
    except json.JSONDecodeError:
      self.get_json_p @ "json.JSONDecodeError" @ e
      self.get_json_p @ f"{message=}" @ e
      if isDebugmode(kwargs):
        exit()
      return None

  def close(self):
    self.writer.close()


class Channel:
  def __init__(self):
    self.side2main = asyncio.Queue()
    self.main2side = asyncio.Queue()

  async def get_max_from_chanel(self):
    mass = []
    if self.side2main.empty():
      return await self.get_from_chanel()
    while not self.side2main.empty():
      mass.append(await self.get_from_chanel())

    return max(mass)

  async def get_from_chanel(self):
    return await self.side2main.get()

  async def send_to_chanel(self, message: Any):
    await self.main2side.put(message)

  async def get_from_main(self):
    return await self.main2side.get()

  async def send_to_main(self, message: Any):
    await self.side2main.put(message)
