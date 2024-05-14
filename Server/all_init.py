from Server.tinkoff_async_client import Client


async def all_init():
  await Client.client_init()
