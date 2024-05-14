import asyncio
import os
import uuid
from abc import abstractmethod

from tinkoff.invest import OrderDirection, Quotation, OrderType, PostOrderResponse
from tinkoff.invest.async_services import AsyncServices

from DataBasesStruct.order_database import OrderDataBase
from Server.server_channels import ServerLastCandleStatus
from figi_info import Figi
from tinkoff_async_client import Client
from other_vars import PrintTest, async_test_settings, isTestmode

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class Orders(Client):
  odb = OrderDataBase()
  direction_dict = {
    'buy': OrderDirection(1),
    'sell': OrderDirection(2)
  }

  @classmethod
  async def get_orders(cls) -> list:
    return await cls.client.orders.get_orders(
      account_id=Client.account_id
    ).orders

  @classmethod
  @abstractmethod
  async def cansel_all_orders(cls, alg_name: str) -> list:
    all_orders = await cls.get_orders()
    all_order_ids = cls.odb.select(alg_name)
    for order_id in all_order_ids:
      await cls.client.orders.cancel_order(
        order_id=order_id
      )
      cls.odb.delete(f"`order_id` = {cls.odb.quo(order_id)}")
    return all_order_ids

  @classmethod
  async def change_all_orders_to_market(cls, alg_name: str):
    all_order_ids = await cls.cansel_all_orders(alg_name)
    open_length = len(all_order_ids)
    await cls.market_order(open_length, )

  @classmethod
  async def long(cls,
                 quantity: int,
                 price: Quotation,
                 bias: Quotation,
                 ):
    cls.market_order(quantity, 'buy')

  @classmethod
  async def market_order(cls,
                         quantity: int,
                         direction: str
                         ):
    order_id = str(uuid.uuid4())
    response: PostOrderResponse = await cls.client.orders.post_order(
      instrument_id=figi_info.instrument_id,
      quantity=quantity,
      direction=cls.direction_dict[direction],
      account_id=Client.account_id,
      order_type=OrderType(2),
      order_id=order_id,
    )

  @classmethod
  async def limit_order(cls,
                        figi_info: Figi,
                        quantity: int,
                        direction: str,
                        price: Quotation,
                        ):
    order_id = str(uuid.uuid4())
    response: PostOrderResponse = await cls.client.orders.post_order(
      # figi=self.figi_info.figi,
      instrument_id=figi_info.instrument_id,
      quantity=quantity,
      price=price,
      direction=cls.direction_dict[direction],
      account_id=Client.account_id,
      order_type=OrderType(1),
      order_id=order_id,

    )

    print(response)


async def trading_test():
  await Client.client_init()
  # await LimitOrder.limit_order(1, 'buy', Quotation(1500, 0), Quotation(1, 0))
  mp = await Client.money_and_positions()
  print(mp)
  figi_info = Figi(figi='bbg006l8g4h1')
  print()
  for order in (await get_orders()).orders:
    print(order)


if __name__ == "__main__":
  if TESTMODE:
    asyncio.run(trading_test())


class Direct:
  ...


class FirstPredictionAlgOrders(Direct):
  @classmethod
  def direct(cls, order_dict: "OrderDict"):
    data = OrderDict(order_dict['data'])
    match data['type']:
      case 'long':
        ...
      case _:
        ...

class TwicePredictionAlg:
  @classmethod
  def direct(cls, order_dict: "OrderDict"):
    data = OrderDict(order_dict['data'])
    match data['type']:
      case 'long':
        ...
      case 'short':
        ...
      case _:
        ...


class FigiTrading:

  def __init__(self,
               figi_info: Figi,
               lcs: ServerLastCandleStatus,
               ):
    self.figi_info = figi_info
    self.lcs = lcs

  @async_test_settings(test_mode=True and TESTMODE, message_available=True and MESSMODE)
  async def start(self, **kwargs):
    while True:
      order = await self.lcs.get_from_chanel()
      order_dict = OrderDict(order)
      if order_dict.typecheck() and order_dict.keycheck():
        match order_dict['origin']:
          # case 'first_prediction_alg':
          #   FirstPredictionAlgOrders.direct(order_dict)
          case 'twice_prediction_alg':
            TwicePredictionAlg.direct(order_dict)
          case _:
            self.start_p @ f'error {order_dict=}' @ e
      else:
        self.start_p @ f'error {order_dict=}' @ e


class OrderDict:
  def __init__(self, sl):
    self.sl = sl

  def typecheck(self):
    return type(self.sl) is dict

  def keycheck(self):
    return self['key'] == os.environ['TINKOFF_KEY']

  def __getitem__(self, item):
    return self.sl.get(item, ...)
