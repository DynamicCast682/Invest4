import asyncio
import datetime
from typing import AsyncGenerator

import numpy as np
import pandas as pd
from tinkoff.invest import HistoricCandle, CandleInterval
from tinkoff.invest.utils import now, get_intervals

from DataBasesStruct.stocks_database import StockDataBase
from Server.all_init import all_init
from Server.info import yndx_figi
from figi_info import Figi, Client
from limit_policy import LimitPolicy

from other_vars import isTestmode, timeisoformat, async_test_settings, PrintTest, save_timecast, \
  minuteselect, timecast

LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}


class Candles(Client):
  candle_lp = LimitPolicy('candles')

  def __init__(self, figi_info: "Figi"):
    self.figi_info = figi_info
    super().__init__()

  # @async_test_settings(test_mode=True and TESTMODE)
  async def candles_to_csv(self, start_time, csv_path, **kwargs):
    candles_mass = []
    self.pumping_quotes_p = PrintTest(**DEFTRUEKWARGS)
    while True:
      cand_gen = self._candles(start_time, now() + 3 * datetime.timedelta(minutes=1))
      empty = True
      mass = []
      async for candle in cand_gen:
        list_candle = await self.candle_to_list(candle)
        start_time = list_candle[5]

        self.pumping_quotes_p @ f'{list_candle=}' @ e
        mass.append(list_candle)
        candles_mass.append(list_candle)
        empty = False

      now_dt: datetime.datetime = now()
      rp_now_dt = minuteselect(now_dt)
      ready_to_check = (start_time + datetime.timedelta(minutes=1))
      self.pumping_quotes_p @ f"empty time {ready_to_check=} {rp_now_dt}" @ e
      if empty and ready_to_check != rp_now_dt:
        await asyncio.sleep(1)
        self.pumping_quotes_p @ f"empty {start_time}" @ e
        continue
      start_time = start_time + datetime.timedelta(minutes=1)

      if isTestmode(kwargs):
        view_df = pd.DataFrame(mass, columns=StockDataBase.columns)
        check = view_df.loc[:, ['time', 'open']].groupby('time').count()
        check_b = np.any(check['open'] != 1)
        assert not check_b, f"{check[check['open'] != 1]=}"
      mass.clear()

      now_dt: datetime.datetime = now()
      rp_now_dt = minuteselect(now_dt)

      self.pumping_quotes_p @ f'{start_time=} {now_dt=}' @ e
      if start_time == rp_now_dt:
        now_dt: datetime.datetime = now()
        rp_now_dt = minuteselect(now_dt)

        sleep_time: float = min(60.5, max(0.0, (
                rp_now_dt + datetime.timedelta(minutes=1) - now_dt).total_seconds())) + 2

        self.pumping_quotes_p @ f'{sleep_time=}' @ e

        break
    df = pd.DataFrame(candles_mass, columns=StockDataBase.columns)
    df.to_csv(csv_path)

  async def _candles(self,
                     from_: datetime.datetime,
                     to: datetime.datetime,
                     interval: CandleInterval = CandleInterval.CANDLE_INTERVAL_1_MIN) -> AsyncGenerator:
    # from =
    # |        |        |        |
    # #########/////////tttttttttwwwwww

    # to =
    # |        |        |        |
    # #\\\\\\\\\ppppppppplllllllllooooooo
    for local_from_, local_to in get_intervals(interval, from_, to):
      async with self.candle_lp:
        print(f'{self.candle_lp.iter=} {id(self.candle_lp.iter)=}')
        if MESSMODE:
          print(f"{id(Candles)=}")
          print(f"{hasattr(Client, 'client')=}")
        candles_response = await self.client.market_data.get_candles(
          figi=self.figi_info.figi,
          interval=interval,
          from_=local_from_,
          to=local_to,
        )
        # tinkoff.invest.exceptions.AioRequestError
      nothing = True
      for candle in candles_response.candles:
        nothing = False
        yield candle

  # @async_test_settings(test_mode=True and TESTMODE)
  async def upload(self,
                   start_time: datetime.datetime,
                   **kwargs):
    self.pumping_quotes_p = PrintTest(**DEFTRUEKWARGS)
    while True:
      cand_gen = self._candles(start_time, now() + 3 * datetime.timedelta(minutes=1))
      empty = True
      mass = []
      async for candle in cand_gen:
        list_candle = await self.candle_to_list(candle)
        start_time = list_candle[5]

        self.pumping_quotes_p @ f'{list_candle=}' @ e
        mass.append(list_candle)
        yield list_candle
        empty = False

      now_dt: datetime.datetime = now()
      rp_now_dt = minuteselect(now_dt)
      ready_to_check = (start_time + datetime.timedelta(minutes=1))
      self.pumping_quotes_p @ f"empty time {ready_to_check=} {rp_now_dt}" @ e
      if empty and ready_to_check != rp_now_dt:
        await asyncio.sleep(1)
        self.pumping_quotes_p @ f"empty {start_time}" @ e
        continue
      start_time = start_time + datetime.timedelta(minutes=1)

      if isTestmode(kwargs):
        view_df = pd.DataFrame(mass, columns=StockDataBase.columns)
        check = view_df.loc[:, ['time', 'open']].groupby('time').count()
        check_b = np.any(check['open'] != 1)
        assert not check_b, f"{check[check['open'] != 1]=}"
      mass.clear()

      now_dt: datetime.datetime = now()
      rp_now_dt = minuteselect(now_dt)

      self.pumping_quotes_p @ f'{start_time=} {now_dt=}' @ e
      if start_time == rp_now_dt:
        now_dt: datetime.datetime = now()
        rp_now_dt = minuteselect(now_dt)

        sleep_time: float = min(60.5, max(0.0, (
                rp_now_dt + datetime.timedelta(minutes=1) - now_dt).total_seconds())) + 2

        self.pumping_quotes_p @ f'{sleep_time=}' @ e

        await asyncio.sleep(sleep_time)

  @async_test_settings(message_available=True and MESSMODE, test_mode=True and TESTMODE)
  async def pumping_quotes(self, **kwargs):
    input("OLD pumping_quotes")
    kla = self.db.load(params='order by time desc limit 1')
    self.pumping_quotes_p @ kla @ e
    data = pd.DataFrame(kla, columns=self.db.columns)
    if data.empty:
      start_time = self.figi_info.ticker['first_1min_candle_date']
      # start_time = timecast('2024-04-01 01:01:01')
    else:
      if isTestmode(kwargs):
        assert data['time'].iloc[-1] == data['time'].max()

      start_time = (save_timecast(data['time'].max()).replace(tzinfo=datetime.timezone.utc) +
                    datetime.timedelta(minutes=1))
    while True:
      cand_gen = self._candles(start_time, now() + 3 * datetime.timedelta(minutes=1))
      empty = True
      mass = []
      async for candle in cand_gen:
        list_candle = await self.candle_to_list(candle)
        start_time = list_candle[5]
        if isTestmode(kwargs):
          mass.append(list_candle)
        list_candle[5] = timeisoformat(list_candle[5])

        self.pumping_quotes_p @ f'{list_candle=}' @ e
        self.db.dump([list_candle])
        empty = False

      now_dt: datetime.datetime = now()
      rp_now_dt = minuteselect(now_dt)
      ready_to_check = (start_time + datetime.timedelta(minutes=1))
      self.pumping_quotes_p @ f"empty time {ready_to_check=} {rp_now_dt}" @ e
      if empty and ready_to_check != rp_now_dt:
        await asyncio.sleep(1)
        self.pumping_quotes_p @ f"empty {start_time}" @ e
        continue
      start_time = start_time + datetime.timedelta(minutes=1)

      if isTestmode(kwargs):
        view_df = pd.DataFrame(mass, columns=StockDataBase.columns)
        check = view_df.loc[:, ['time', 'open']].groupby('time').count()
        check_b = np.any(check['open'] != 1)
        assert not check_b, f"{check[check['open'] != 1]=}"
      mass.clear()

      now_dt: datetime.datetime = now()
      rp_now_dt = minuteselect(now_dt)

      self.pumping_quotes_p @ f'{start_time=} {now_dt=}' @ e
      if start_time == rp_now_dt:
        await self.send_to_main(rp_now_dt)
        now_dt: datetime.datetime = now()
        rp_now_dt = minuteselect(now_dt)

        sleep_time: float = min(60.5, max(0.0, (
                rp_now_dt + datetime.timedelta(minutes=1) - now_dt).total_seconds())) + 2

        self.pumping_quotes_p @ f'{sleep_time=}' @ e

        await asyncio.sleep(sleep_time)

  @staticmethod
  async def candle_to_list(candle: HistoricCandle) -> list:
    return [
      candle.open.units + float('0.' + str(candle.open.nano)),
      candle.high.units + float('0.' + str(candle.high.nano)),
      candle.low.units + float('0.' + str(candle.low.nano)),
      candle.close.units + float('0.' + str(candle.close.nano)),
      candle.volume,
      candle.time
    ]

async def candles_test():
  await all_init()
  await Candles(Figi(figi=yndx_figi)).candles_to_csv(timecast("2024-05-26 01:01:01"), 'last_csv.csv')


if __name__ == '__main__':
  asyncio.run(candles_test())