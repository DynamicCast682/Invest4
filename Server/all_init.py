from Server.tinkoff_async_client import Client


async def all_init():
  print(f'all_init {id(Client)=}')
  await Client.client_init()
