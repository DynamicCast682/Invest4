import datetime
import os
import random
from abc import abstractmethod
from decimal import Decimal
from typing import Union

from Machine.RemoteComputer.remote_computer_chanels import MachineLastCandleStatus
from other_vars import test_settings, PrintTest, isTestmode

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class Orders:
  def __init__(self, alg_name: str, figi: str, lcs: MachineLastCandleStatus):
    self.alg_name = alg_name
    self.figi = figi
    self.lcs = lcs

  async def __long_short(self, order_type, price: float, bias: str, ):
    price = str(price)
    return {'origin': self.alg_name,
            'type': 'limit_order',
            'key': os.environ['TINKOFF_KEY'],
            'data': {
              'type': order_type,
              'price': price,
              'bias': bias,
              'figi': self.figi
            }
            }

  @test_settings(test_mode=True and TESTMODE)
  async def long(self, price: float, bias: str, **kwargs):
    order_request = await self.__long_short('long', price, bias)
    await self.lcs.send_to_chanel(order_request)

  @test_settings(test_mode=True and TESTMODE)
  async def short(self, price: float, bias: str, **kwargs):
    order_request = await self.__long_short('short', price, bias)
    await self.lcs.send_to_chanel(order_request)

  async def auto_finish_order(self):
    order_request = {'origin': self.func_name,
                     'type': 'auto_finish_order',
                     'key': os.environ['TINKOFF_KEY'],
                     'data': {
                       'figi': self.figi
                     }
                     }
    await self.lcs.send_to_chanel(order_request)


if __name__ == "__main__":
  ...
  # if TESTMODE:
  #   for i in range(1000000):
  #     rs = random.randint(-10000, 100000)
  #     rf = random.randint(0, 46543215)
  #
  #     s = str(rs) + '.' + str(rf).rjust(11, '0')
  #     d1 = Decimal(s)
  #     q = decimal_to_quotation(d1)
  #     d2 = quotation_to_decimal(q)
  #     assert float(d1) == float(d2), f"{d1=} {d2=} {float(d1)} {float(d2)} {s=}"
