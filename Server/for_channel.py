import asyncio

from connection_utils import Channel, Connection
from other_vars import to_hash, isTestmode



class ForChannel(Channel):
  __queue_dict: dict[str, asyncio.Queue] = {}

  @classmethod
  def __get_key(cls, *args, **kwargs) -> str:
    if isTestmode(kwargs):
      for arg in args:
        try:
          to_hash(arg)
        except:
          cls.get_key_p @ f'TO HASH ERROR {arg=} {args=}' @ e
          raise ValueError()

    key = ''
    for arg in args:
      key += to_hash(arg)
    return key

  @classmethod
  def __fill_dict(cls, key: str, **kwargs):
    if key not in ForChannel.__queue_dict:
      print( f"{id(ForChannel.__queue_dict)=}")
      ForChannel.__queue_dict[key] = asyncio.Queue()

  @classmethod
  async def get(cls, *args, **kwargs):
    key = cls.__get_key(*args)
    cls.__fill_dict(key)
    return await ForChannel.__queue_dict[key].get()

  @classmethod
  async def create(cls, *args, **kwargs):
    key = cls.__get_key(*args)
    cls.__fill_dict(key)
    obj = object.__new__(cls)
    obj.__init__()
    await ForChannel.__queue_dict[key].put(obj)
    return obj

  async def put_connection(self, reader, writer):
    self.connection = Connection(reader, writer)
