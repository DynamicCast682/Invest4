import asyncio

import pandas as pd
from tinkoff.invest import SandboxPayInResponse, MoneyValue

from DataBasesStruct.suitable_stocks_database import SuitableStocksDataBase
from Server.all_init import all_init
from Server.server_channels import ServerFigiDistribution, ServerUploadCandles,ServerLastCandleStatus
from Server.server_side_connection_utils import start_server
from candles import Candles
from figi_info import Figi
from tinkoff_async_client import Client
from tinkoff_trading import FigiTrading
import myenv
from DataBasesStruct.suitable_stocks_database import SuitableStocksDataBase
from tinkoff_async_client import Client
from connection_utils import Channel
from other_vars import async_test_settings, PrintTest, isTestmode, minuteselect, test_settings
pd.set_option('display.max_columns', None)
LOGMODE = True
MESSMODE = True
DEBUGMODE = True
TESTMODE = True

e = PrintTest(MESSMODE)
le = PrintTest(LOGMODE)
logend: PrintTest = PrintTest(log_available=LOGMODE, log_end=True)

DEFTRUEKWARGS = {'log_available': True and LOGMODE, 'message_available': True and MESSMODE}
DEFFALSEKWARGS = {'log_available': False, 'message_available': False}

def change_mode():
  global MESSMODE, LOGMODE
  MESSMODE = not MESSMODE
  LOGMODE = not LOGMODE

class SandBox(Client):
  @classmethod
  def float_to_quotation(cls, val: float):
    ...

  @classmethod
  async def add_sandbox_money(cls,
                              account_id: str,
                              val: float) -> float:
    bal: SandboxPayInResponse = await cls.client.sandbox.sandbox_pay_in(
      account_id=account_id,
      amount=MoneyValue(
        currency='rub',
        units=int(val),
        nano=int(
          ('-' if val < 0 else '')
          +
          str(val).split('.')[1]
        )
      )
    )
    return InvestMath.units_nano_to_float(bal.balance.units, bal.balance.nano)

  @classmethod
  async def get_sandbox_money(cls,
                              account_id: str):
    return cls.money_and_positions(cls.client, account_id)


class InvestMath:
  @staticmethod
  def units_nano_to_float(units, nano) -> float:
    return units + float(f"{'-' if nano < 0 else ''}0.{abs(nano)}")


DEFHOST = '127.0.0.1'
DEFPORT = 3306


class Main:

  # name_mass = ['YNDX', 'SBER', 'VTBR', 'ROSN', 'MOEX', 'MTSS', 'TCSG', 'VKCO', 'GAZP']
  # name_mass = ['ROSN']
  name_mass = ['YNDX']

  @classmethod
  def name_mass_to_figi_mass(cls, name_mass: list):
    rez_mass = []
    for name in name_mass:
      rez_mass.append(Figi(stocks_name=name).figi)
    return rez_mass

  @classmethod
  @async_test_settings(test_mode=True and TESTMODE)
  async def main_machine(cls,
                         figi_mass: list,
                         machine_name: str,
                         **kwargs):
    cls.main_machine_p << "main_machine" << True << logend
    figi_d = await ServerFigiDistribution.get(machine_name)
    cls.main_machine_p @ f'{id(figi_d)=} {type(figi_d)=}' @ e
    figi_d.figi_mass = figi_mass
    figi_d.machine_name = machine_name
    cls.main_machine_p << "ServerFigiDistribution.get(machine_name)" << True << logend
    all_figi = await figi_d.start()
    cls.main_machine_p @ f"{all_figi=}" @ e
    cls.main_machine_p @ f"-----------------------------------------------------------------------" @ e
    for figi in all_figi:
      cls.main_machine_p << f'Start {figi=}' << logend
      figi_info = Figi(figi=figi)
      cls.main_machine_p @ f'{figi_info.figi=}' @ e
      cls.main_machine_p << f'Start ServerUploadCandles.get' << logend
      uc: ServerUploadCandles = await ServerUploadCandles.get(figi_info.figi, machine_name)
      cls.main_machine_p << f'Start ServerUploadCandles.get' << True << logend
      uc.figi_info = figi_info

      cls.main_machine_p << "uc.start()" << logend
      asyncio.create_task(uc.start())
      cls.main_machine_p << "uc.start()" << True << logend
      await asyncio.Event().wait()
      lcs: ServerLastCandleStatus = await ServerLastCandleStatus.get(figi_info.figi, machine_name)
      asyncio.create_task(lcs.start())
      tr = FigiTrading(figi_info, lcs)
      asyncio.create_task(tr.start())
      cls.main_machine_p << f'Start {figi=}' << True << logend


  @classmethod
  @async_test_settings()
  async def main(cls, **kwargs):
    await Client.client_init()
    asyncio.create_task(start_server())
    # change_mode()
    cls.main_p << "main" << "after server init" << True << logend
    figi_mass = cls.name_mass_to_figi_mass(cls.name_mass)
    # figi_mass = ['a', 'b', 'c', 'd', 'e', 'eqw']
    SuitableStocksDataBase().fill_info_table(Client.info)
    register_machine = ['test_machine']
    main_machine_mass = []
    for machine in register_machine:

      asyncio.create_task(cls.main_machine(figi_mass, machine))

    await asyncio.Event().wait()


async def client_test():
  await all_init()

  yndx = Figi("YNDX")
  # NL0009805522
  # print(yndx.ticker)
  # print(Client.info[Client.info["isin"] == "NL0009805522"])
  print(Client.info[Client.info["ticker"] == "SBER"])
  # for i in:
  #   print(i)


if __name__ == "__main__":
  asyncio.run(Main.main())
  # if TESTMODE:
  #   asyncio.run(client_test())
