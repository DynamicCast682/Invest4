import asyncio
import os

import pandas as pd
from tinkoff.invest import AsyncClient, GetAccountsResponse, PositionsResponse, SecurityTradingStatus, \
  TradingSchedulesResponse, TradingDay
from tinkoff.invest.async_services import AsyncServices, InstrumentsService
from tinkoff.invest.constants import INVEST_GRPC_API_SANDBOX, INVEST_GRPC_API
from tinkoff.invest.utils import quotation_to_decimal
import myenv
from other_vars import PrintTest

TOKEN = os.environ["INVEST_TOKEN"]

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class Client:
  client: AsyncServices
  account_id: str
  info: pd.DataFrame
  schedules: dict[str, list[TradingDay]]

  @classmethod
  async def client_init(cls):
    hide_client = AsyncClient(TOKEN, target=INVEST_GRPC_API_SANDBOX)
    # hide_client = AsyncClient(TOKEN, target=INVEST_GRPC_API)
    cls.client = await hide_client.__aenter__()
    cls.account_id = await cls.__choose_account()
    await Client.get_schedules()
    await Client.get_info()

  @classmethod
  async def __choose_account(cls) -> str:
    await cls.check_sandbox_account()
    ga: GetAccountsResponse = await cls.client.users.get_accounts()
    print(ga)
    return ga.accounts[0].id

  @classmethod
  async def money_and_positions(cls) -> PositionsResponse:
    pr: PositionsResponse = await cls.client.operations.get_positions(account_id=cls.account_id)
    return pr

  @classmethod
  async def get_schedules(cls) -> TradingSchedulesResponse:
    response = await cls.client.instruments.trading_schedules()
    cls.schedules = {}
    for exchange in response.exchanges:
      cls.schedules[exchange.exchange.lower()] = exchange.days

  @classmethod
  async def get_exchange_market_names(cls):
    frame: pd.DataFrame = pd.DataFrame(Client.info)
    return frame["exchange"].drop_duplicates()

  @classmethod
  async def get_info(cls) -> list:
    instruments: InstrumentsService = cls.client.instruments
    tickers: list = []
    #  "bonds", "etfs", "currencies", "futures"
    for method in ["shares"]:
      for item in (await getattr(instruments, method)()).instruments:
        exchange_days = cls.schedules[item.exchange.lower()][0]

        tickers.append(
          {
            "name": item.name,
            "ticker": item.ticker,
            "class_code": item.class_code,
            "first_1min_candle_date": item.first_1min_candle_date,
            "first_1day_candle_date": item.first_1day_candle_date,
            "figi": item.figi,
            "isin": item.isin,
            "uid": item.uid,
            "type": method,
            "min_price_increment": quotation_to_decimal(
              item.min_price_increment
            ),
            "date": exchange_days.date,
            "trading_start_time": exchange_days.start_time,
            "trading_end_time": exchange_days.end_time,
            "is_trading_day": exchange_days.is_trading_day,
            "scale": 9 - len(str(item.min_price_increment.nano)) + 1,
            "lot": item.lot,
            "trading_status": str(
              SecurityTradingStatus(item.trading_status).name
            ),
            "api_trade_available_flag": item.api_trade_available_flag,
            "currency": item.currency,
            "exchange": item.exchange,
            "buy_available_flag": item.buy_available_flag,
            "sell_available_flag": item.sell_available_flag,
            "short_enabled_flag": item.short_enabled_flag,
            "klong": quotation_to_decimal(item.klong),
            "kshort": quotation_to_decimal(item.kshort),
          }
        )
    cls.info = pd.DataFrame(tickers)

  @classmethod
  async def check_sandbox_account(cls):
    accounts = await cls.client.users.get_accounts()
    print(accounts.accounts)
    if not accounts.accounts:
      print('yes')
      await cls.client.sandbox.open_sandbox_account()


