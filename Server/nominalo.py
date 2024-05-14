import asyncio

from tinkoff_async_client import Client


class Nominalo:


  async def start(self):
    ...


async def nominalo_test():
  await Client.client_init()
  Client.info = await Client.get_info()

if __name__ == "__main__":
  asyncio.run(nominalo_test())