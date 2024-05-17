import asyncio

import grpc
from grpc import aio

import say_yes_pb2_grpc, say_yes_pb2


async def stream_gen():
  cnt = 0
  while True:
    yield say_yes_pb2.YesRes(yes_string=f'server_yes_{(cnt := cnt + 1)}')
    await asyncio.sleep(5)


class Yes(say_yes_pb2_grpc.SayYesServicesServicer):

  async def SayYes(self, request, context):
    print(type(request))
    return say_yes_pb2.YesRes(yes_string='server_yes')

  async def SayYesStreamRes(self, request, context):
    print('SayYesStreamRes')
    async for item in stream_gen():
      print(f'sending {item}')
      yield item

  async def TimeSend(self,
                     request: say_yes_pb2.TimeReq,
                     context):
    return request


async def serve():
  server = aio.server()
  say_yes_pb2_grpc.add_SayYesServicesServicer_to_server(Yes(), server)
  listen_addr = '[::]:50051'
  server.add_insecure_port(listen_addr)
  print(listen_addr)
  await server.start()
  await server.wait_for_termination()


if __name__ == '__main__':
  asyncio.run(serve())
