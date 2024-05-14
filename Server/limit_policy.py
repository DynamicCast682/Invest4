import asyncio
import datetime
from typing import Callable

from tinkoff.invest.utils import now

from DataBasesStruct.suitable_stocks_database import SuitableStocksDataBase
from tinkoff_async_client import Client
from connection_utils import Channel
from other_vars import async_test_settings, PrintTest, isTestmode, minuteselect, test_settings

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class MetaLimitPolicyCache(type):
  __meta_storage = {}

  def __call__(cls: "LimitPolicy", limit_name: str) -> "LimitPolicy":
    if limit_name not in MetaLimitPolicyCache.__meta_storage:
      match limit_name:
        case 'orders':
          base_val = 100
        case 'candles':
          base_val = 300
        case 'test_candle':
          base_val = 1000
        case _:
          raise Exception(f"{limit_name=}")
      obj = object.__new__(cls)
      obj.__init__(base_val - 5)
      MetaLimitPolicyCache.__meta_storage[limit_name] = obj
    return MetaLimitPolicyCache.__meta_storage[limit_name]


class LimitPolicy(metaclass=MetaLimitPolicyCache):
  limit_policy_p = PrintTest(message_available=True and MESSMODE)

  def __init__(self, base_val: int):
    self.base_val = base_val
    self.iter = base_val
    self.now_min: int = now().minute

  async def __aenter__(self):
    if self.iter <= 0:
      now_dt: datetime.datetime = now()
      sl_t = (datetime.timedelta(minutes=1) - (now_dt - now_dt.replace(second=0))).total_seconds() + 1
      await asyncio.sleep(sl_t)
      next_min = now().minute
      if self.now_min != next_min:
        self.now_min: int = next_min
        self.iter = self.base_val
      else:
        await asyncio.sleep(0.1)
        await self.__aenter__()

  async def __aexit__(self, exc_type, exc_val, exc_tb):
    next_min = now().minute
    if self.now_min != next_min:
      self.now_min: int = next_min
      self.iter = self.base_val
    else:
      self.iter -= 1


async def limit_policy_main():
  p = PrintTest()
  f: LimitPolicy = LimitPolicy('candles')
  if TESTMODE:

    for i in range(301):
      async with f:
        p @ f'yes {i}' @ e


      break


if __name__ == '__main__':
  asyncio.run(limit_policy_main())
